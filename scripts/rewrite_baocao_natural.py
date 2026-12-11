# -*- coding: utf-8 -*-
"""
Biên soạn lại toàn diện nội dung báo cáo baocao/baocao-datamining.docx:
  - Giữ nguyên trang bìa PTIT gốc (khung viền, logo, tên học phần, giảng viên hướng dẫn, thành viên nhóm KNH).
  - Không có Header đầu trang và không có đường kẻ ngang (line) dưới đầu mỗi Phần/Chương.
  - Chuyển đổi toàn bộ văn bản sang văn xuôi học thuật tiếng Việt tự nhiên, mạch lạc (hạn chế tối đa gạch đầu dòng,
    đánh số 1-2-3 rời rạc và các cụm từ rập khuôn AI).
  - Rút gọn tối đa các đoạn trích mã nguồn dài dòng, tập trung phân tích sâu vào bản chất bài toán, công thức
    toán học, tiền xử lý, chống rò rỉ dữ liệu và kết quả thực nghiệm của cả 5 mô hình Khai phá dữ liệu.
  - Nhúng trực tiếp 3 sơ đồ kiến trúc Retina, lược đồ Snowflake ERD và bộ 11 ảnh chụp thực tế của
    4 Cụm Dashboard Apache Superset cùng 4 Tab Cổng Tương tác AI (:8501) kèm phân tích trực quan chi tiết.
  - Không có tiểu kết cuối chương (chỉ có Chương 9 Kết luận ở cuối), không có câu tự nhận thiếu sót/hạn chế
    và không viết theo kiểu "báo cáo cập nhật so với phiên bản trước".
"""

import argparse
import os
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

REPO_ROOT = Path(__file__).resolve().parents[1]
DOC_PATH = REPO_ROOT / "baocao" / "baocao-datamining.docx"
DIAGRAMS_DIR = REPO_ROOT / "baocao" / "diagrams"

NAVY = RGBColor(0x1E, 0x3A, 0x8A)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
DARK = RGBColor(0x00, 0x00, 0x00)
SLATE = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x47, 0x55, 0x69)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


# ==============================================================================
# HÀM TIỆN ÍCH ĐỊNH DẠNG CHUẨN BÁO CÁO PTIT (TIMES NEW ROMAN, VĂN XUÔI MẠCH LẠC)
# ==============================================================================
def set_font(run, size_pt=13.0, bold=False, italic=False, color=DARK, name="Times New Roman"):
    run.font.name = name
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), name)


def shade_cell(cell, hex_color: str):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))


def set_cell_margins(cell, top=80, bottom=80, left=105, right=105):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_h1(doc: Document, title: str, page_break: bool = True):
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph(style="Heading 1")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.keep_with_next = True
    # Bảo đảm không có đường kẻ ngang dưới tiêu đề
    pPr = p._p.get_or_add_pPr()
    pBdr = pPr.find(qn("w:pBdr"))
    if pBdr is not None:
        pPr.remove(pBdr)
    r = p.add_run(title)
    set_font(r, size_pt=14.5, bold=True, color=NAVY)
    return p


def add_h2(doc: Document, title: str):
    p = doc.add_paragraph(style="Heading 2")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(11)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title)
    set_font(r, size_pt=13.0, bold=True, color=DARK)
    return p


def add_prose(doc: Document, text: str, first_line_indent_cm: float = 0.85, space_after_pt: float = 6.0):
    """Thêm một đoạn văn xuôi chuẩn học thuật, căn đều hai bên, thụt đầu dòng tự nhiên."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Cm(first_line_indent_cm)
    p.paragraph_format.line_spacing = 1.32
    p.paragraph_format.space_after = Pt(space_after_pt)
    r = p.add_run(text)
    set_font(r, size_pt=12.5, color=DARK)
    return p


def add_formula(doc: Document, expr: str, note: str = ""):
    """Hiển thị công thức toán học căn giữa rõ ràng."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(expr)
    set_font(r, size_pt=12.0, bold=True, italic=True, color=NAVY)
    if note:
        p2 = doc.add_paragraph()
        p2.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p2.paragraph_format.first_line_indent = Cm(0.85)
        p2.paragraph_format.line_spacing = 1.30
        p2.paragraph_format.space_after = Pt(6)
        r2 = p2.add_run(note)
        set_font(r2, size_pt=12.5, color=DARK)


def add_figure(doc: Document, img_path: Path, caption: str, width_cm: float = 15.8):
    if not img_path.exists():
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(9)
    r = p_cap.add_run(caption)
    set_font(r, size_pt=11.0, italic=True, color=MUTED)


def add_table(doc: Document, title: str, headers: list[str], rows: list[list[str]], widths_cm: list[float]):
    pt = doc.add_paragraph()
    pt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pt.paragraph_format.space_before = Pt(6)
    pt.paragraph_format.space_after = Pt(4)
    pt.paragraph_format.keep_with_next = True
    rt = pt.add_run(title)
    set_font(rt, size_pt=11.5, bold=True, italic=True, color=DARK)

    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl._tbl.tblPr.append(
        parse_xml(
            f"""
            <w:tblBorders {nsdecls("w")}>
                <w:top w:val="single" w:sz="6" w:space="0" w:color="1E3A8A"/>
                <w:bottom w:val="single" w:sz="8" w:space="0" w:color="1E3A8A"/>
                <w:left w:val="none"/><w:right w:val="none"/>
                <w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>
                <w:insideV w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>
            </w:tblBorders>
            """
        )
    )
    tbl.rows[0]._tr.get_or_add_trPr().append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for c_idx, h in enumerate(headers):
        cell = tbl.rows[0].cells[c_idx]
        shade_cell(cell, "1E3A8A")
        set_cell_margins(cell, top=85, bottom=85, left=95, right=95)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        cell.width = Cm(widths_cm[c_idx])
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        set_font(r, size_pt=10.5, bold=True, color=WHITE)

    for r_idx, row_vals in enumerate(rows):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        tbl.rows[r_idx + 1]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        for c_idx, val in enumerate(row_vals):
            cell = tbl.rows[r_idx + 1].cells[c_idx]
            shade_cell(cell, bg)
            set_cell_margins(cell, top=70, bottom=70, left=95, right=95)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            cell.width = Cm(widths_cm[c_idx])
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.18
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            set_font(r, size_pt=10.5, bold=(c_idx == 0), color=DARK)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(6)


def add_toc_field(doc: Document):
    """Chèn Mục lục tự động của Word (cập nhật chính xác số trang khi mở trong Word)."""
    doc.add_page_break()
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(4)
    p_title.paragraph_format.space_after = Pt(12)
    r = p_title.add_run("MỤC LỤC")
    set_font(r, size_pt=15.0, bold=True, color=NAVY)

    p = doc.add_paragraph()
    run = p.add_run()
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> TOC \o "1-2" \h \z \u </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.extend([fldChar1, instrText, fldChar2, fldChar3])

    # Bật cờ updateFields trong settings.xml để Word tự cập nhật Mục lục khi mở file
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        settings.append(parse_xml(f'<w:updateFields {nsdecls("w")} w:val="true"/>'))


def clear_headers_and_heading_lines(doc: Document):
    for sec in doc.sections:
        for hdr in (sec.header, sec.first_page_header, sec.even_page_header):
            if hdr is None:
                continue
            hdr.is_linked_to_previous = False
            for p in list(hdr.paragraphs):
                pPr = p._p.find(qn("w:pPr"))
                if pPr is not None:
                    pBdr = pPr.find(qn("w:pBdr"))
                    if pBdr is not None:
                        pPr.remove(pBdr)
                for r in list(p.runs):
                    r._element.getparent().remove(r._element)
                p.text = ""
            for t in list(hdr.tables):
                t._element.getparent().remove(t._element)

    for style in doc.styles.element.findall(qn("w:style")):
        sid = style.attrib.get(qn("w:styleId"), "")
        if sid.startswith("Heading") or sid == "Title":
            pPr = style.find(qn("w:pPr"))
            if pPr is not None:
                pBdr = pPr.find(qn("w:pBdr"))
                if pBdr is not None:
                    bottom = pBdr.find(qn("w:bottom"))
                    if bottom is not None:
                        bottom.set(qn("w:val"), "nil")
                        bottom.set(qn("w:sz"), "0")
                        bottom.set(qn("w:space"), "0")
                        if qn("w:color") in bottom.attrib:
                            del bottom.attrib[qn("w:color")]


def truncate_body_from_toc(doc: Document):
    """Giữ nguyên toàn bộ trang bìa gốc PTIT, chỉ xóa phần thân từ tiêu đề 'MỤC LỤC' trở về sau."""
    body = doc.element.body
    children = list(body)
    cut_idx = None
    for idx, el in enumerate(children):
        if el.tag == qn("w:p"):
            txt = "".join(t.text or "" for t in el.findall(f".//{qn('w:t')}")).strip().upper()
            if txt == "MỤC LỤC":
                cut_idx = idx
                break
    if cut_idx is None:
        raise RuntimeError("Không tìm thấy vị trí 'MỤC LỤC' để giữ trang bìa gốc.")
    for el in children[cut_idx:]:
        if el.tag == qn("w:sectPr"):
            continue
        body.remove(el)


def build_report(doc_path: Path, shots_dir: Path, orig_media_dir: Path):
    doc = Document(str(doc_path))
    clear_headers_and_heading_lines(doc)
    truncate_body_from_toc(doc)

    # MỤC LỤC TỰ ĐỘNG
    add_toc_field(doc)

    # ==========================================================================
    # PHẦN MỞ ĐẦU
    # ==========================================================================
    add_h1(doc, "PHẦN MỞ ĐẦU", page_break=True)

    add_h2(doc, "0.1. Bối cảnh và tính cấp thiết của đề tài")
    add_prose(
        doc,
        "Trong công tác giám sát và phòng chống dịch bệnh truyền nhiễm, đặc biệt qua kinh nghiệm thực tế từ đại dịch COVID-19 giai đoạn 2020–2024, "
        "năng lực tổng hợp dữ liệu nhanh và phát hiện sớm xu hướng bùng phát đóng vai trò quyết định đối với hiệu quả điều phối nguồn lực y tế. "
        "Tuy nhiên, dữ liệu dịch tễ trong thực tiễn lại tồn tại rời rạc ở nhiều nguồn có bản chất khác hẳn nhau: số liệu thống kê theo ngày cấp quốc gia "
        "từ các tổ chức quốc tế như Our World in Data (OWID) và Tổ chức Y tế Thế giới (WHO) được công bố theo lô qua HTTP/CSV, trong khi hồ sơ bệnh nhân "
        "và lịch sử tiêm chủng tại các cơ sở y tế nội bộ lại phát sinh liên tục từng giây trong các cơ sở dữ liệu giao dịch (OLTP).",
    )
    add_prose(
        doc,
        "Khi các nguồn dữ liệu này không được hợp nhất vào một kho dữ liệu thống nhất, nhà quản lý rất khó đối chiếu bức tranh dịch tễ vĩ mô toàn cầu "
        "với diễn biến thực tế tại địa phương, đồng thời thiếu nền tảng dữ liệu chuẩn hóa để huấn luyện các mô hình học máy dự báo sớm hay phát hiện "
        "những tổ hợp yếu tố nguy cơ ở từng nhóm bệnh nhân. Từ nhu cầu đó, đề tài tập trung xây dựng một nền tảng dữ liệu đa nguồn kết hợp xử lý theo lô "
        "(Batch ETL) với đồng bộ thời gian thực dựa trên nhật ký giao dịch (Log-based CDC), làm nền tảng triển khai đồng bộ năm bài toán khai phá dữ liệu "
        "và trực quan hóa tương tác phục vụ ra quyết định y tế công cộng.",
    )

    add_h2(doc, "0.2. Mục tiêu và phạm vi nghiên cứu")
    add_prose(
        doc,
        "Về phương diện kỹ thuật kho dữ liệu, đề tài hướng tới thiết kế và triển khai hoàn chỉnh một nền tảng dữ liệu đóng gói bằng Docker Compose "
        "gồm 11 dịch vụ vận hành ổn định trên môi trường máy tính cá nhân. Hệ thống thu thập dữ liệu vĩ mô từ OWID (393.903 bản ghi ngày của hơn 200 "
        "quốc gia và vùng lãnh thổ từ 01/01/2020 đến 14/08/2024) cùng bộ dữ liệu đối chiếu từ WHO (21.870 bản ghi của 15 quốc gia trọng điểm giai đoạn "
        "2020–2023) vào vùng hạ cánh dữ liệu thô bất biến trên MinIO S3, sau đó làm sạch và nạp vào kho dữ liệu PostgreSQL tổ chức theo lược đồ Bông tuyết "
        "(Snowflake Schema). Song song đó, hệ thống giả lập cơ sở dữ liệu vận hành tiêm chủng nội bộ trên MySQL 8.0 bật nhật ký nhị phân chế độ ROW để "
        "đồng bộ tức thời hồ sơ bệnh nhân đã ẩn danh thông tin cá nhân và lịch sử mũi tiêm sang kho dữ liệu thông qua Debezium và Apache Kafka.",
    )
    add_prose(
        doc,
        "Về phương diện khai phá dữ liệu và trực quan hóa, đề tài triển khai khép kín năm hướng phân tích bổ trợ lẫn nhau trên cùng một kho dữ liệu: "
        "phân cụm không giám sát K-Means kết hợp giảm chiều PCA 2D để phân tầng mức độ dịch; khai phá chuỗi chuyển dịch cụm Markov và thời gian lưu trú "
        "liên tục (Dwell Time); dự báo cảnh báo sớm bùng phát trước hai tuần bằng XGBoost có chống rò rỉ dữ liệu thời gian và giải thích cục bộ TreeSHAP; "
        "khai phá luật kết hợp Apriori trên hồ sơ bệnh nhân ẩn danh; và phát hiện bất thường kép kết hợp Isolation Forest trên dữ liệu lịch sử với bộ dò "
        "ổ dịch trực tuyến trên dòng sự kiện Kafka. Toàn bộ kết quả được phục vụ qua bốn cụm bảng điều khiển Việt hóa trên Apache Superset và cổng web "
        "tương tác mô phỏng kịch bản What-If xây dựng bằng Streamlit.",
    )

    add_h2(doc, "0.3. Phương pháp thực hiện và bố cục báo cáo")
    add_prose(
        doc,
        "Đề tài được triển khai theo phương pháp nghiên cứu ứng dụng kết hợp thực nghiệm định lượng. Từ việc khảo sát đặc thù từng nguồn dữ liệu, nhóm "
        "thiết kế kiến trúc phân tầng, cài đặt toàn bộ đường ống xử lý và các mô hình học máy bằng Python, sau đó kiểm chứng kết quả thông qua các bộ "
        "thước đo toán học chuẩn mực như Silhouette, Davies–Bouldin, ROC-AUC, PR-AUC, F1-Score, Lift, Confidence và bộ 28 kịch bản kiểm thử đơn vị tự động. "
        "Báo cáo được tổ chức thành chín chương đi từ cơ sở lý thuyết (Chương 1), kiến trúc tổng thể và hạ tầng Docker (Chương 2), tích hợp nguồn dữ liệu "
        "(Chương 3), thiết kế kho dữ liệu Snowflake (Chương 4), đường ống Batch ETL và Streaming CDC (Chương 5), phân tích sâu năm mô hình khai phá dữ liệu "
        "(Chương 6), trực quan hóa thực tế trên Superset và Cổng tương tác AI (Chương 7), kiểm thử đánh giá hệ thống (Chương 8) và tổng kết cùng hướng phát "
        "triển ở Chương 9.",
    )

    # ==========================================================================
    # CHƯƠNG 1: CƠ SỞ LÝ THUYẾT VÀ CÔNG NGHỆ NỀN TẢNG
    # ==========================================================================
    add_h1(doc, "CHƯƠNG 1: CƠ SỞ LÝ THUYẾT VÀ CÔNG NGHỆ NỀN TẢNG", page_break=True)

    add_h2(doc, "1.1. Kiến trúc nền tảng dữ liệu lai Batch và Streaming")
    add_prose(
        doc,
        "Trong các hệ thống phân tích dữ liệu hiện đại, dữ liệu đi vào kho phân tích hiếm khi đồng nhất về tốc độ phát sinh. Những tập dữ liệu thống kê "
        "lịch sử quy mô lớn thường được công bố định kỳ theo ngày hoặc tuần, phù hợp với mô hình xử lý theo lô (Batch Processing) nhằm tối ưu thông lượng "
        "và khả năng chạy lại khi quy tắc làm sạch thay đổi. Ngược lại, dữ liệu giao dịch phát sinh từ hệ thống nghiệp vụ đòi hỏi độ trễ thấp để phục vụ "
        "giám sát tức thời, vốn là thế mạnh của xử lý luồng (Stream Processing). Kiến trúc lai (Hybrid Batch + Streaming Architecture) kết hợp cả hai nhánh "
        "này về chung một kho dữ liệu phân tích và tầng ngữ nghĩa thống nhất, giúp người dùng khai thác đồng thời chiều sâu lịch sử lẫn tính thời sự của "
        "dữ liệu vận hành.",
    )
    add_prose(
        doc,
        "Bên cạnh đó, việc tách biệt vùng lưu trữ dữ liệu thô bất biến (Raw Data Lake / Landing Zone) khỏi kho dữ liệu chuẩn hóa (Data Warehouse) mang lại "
        "tính an toàn cao trong vận hành. Dữ liệu tải về từ nguồn ngoài được ghi nguyên vẹn lên hệ thống lưu trữ đối tượng tương thích giao thức S3 (MinIO) "
        "theo phân vùng ngày chạy trước khi qua bước làm sạch và nạp vào lược đồ phân tích. Nhờ đó, khi cần bổ sung thuộc tính mới hoặc điều chỉnh logic "
        "biến đổi, quy trình có thể đọc lại trực tiếp bản gốc đã lưu mà không phụ thuộc kết nối mạng hay sự thay đổi cấu trúc từ máy chủ bên ngoài.",
    )

    add_h2(doc, "1.2. Mô hình hóa kho dữ liệu Snowflake và tầng ngữ nghĩa")
    add_prose(
        doc,
        "Theo phương pháp mô hình hóa chiều của Kimball, kho dữ liệu phân tích (OLAP) được tổ chức quanh các bảng sự kiện (Fact Table) lưu trữ những đại "
        "lượng đo lường định lượng tại một mức chi tiết xác định gọi là độ mịn (grain), liên kết với các bảng chiều (Dimension Table) chứa thuộc tính mô tả "
        "dùng để lọc và gom nhóm. Trong đề tài, lược đồ Bông tuyết (Snowflake Schema) được lựa chọn thay cho lược đồ Hình sao thuần túy nhằm chuẩn hóa "
        "phân cấp địa lý quốc tế từ châu lục và khu vực WHO xuống từng quốc gia. Cách chuẩn hóa này loại bỏ dư thừa chuỗi mô tả lặp lại trên hàng trăm quốc "
        "gia, bảo đảm tính nhất quán khi cập nhật danh mục địa lý, đồng thời kết hợp các chỉ mục B-Tree và tầng ngữ nghĩa gồm các khung nhìn SQL (Semantic "
        "Views) để duy trì tốc độ truy vấn mượt mà cho công cụ BI.",
    )

    add_h2(doc, "1.3. Change Data Capture dựa trên nhật ký và Apache Kafka")
    add_prose(
        doc,
        "So với kỹ thuật truy vấn quét bảng định kỳ (Query-based Polling) vốn tạo tải lên cơ sở dữ liệu giao dịch và không thể phát hiện các thao tác xóa "
        "bản ghi, kỹ thuật Change Data Capture dựa trên nhật ký (Log-based CDC) đọc trực tiếp tệp nhật ký giao dịch nhị phân (MySQL Binlog ở chế độ ROW "
        "với hình ảnh đầy đủ FULL). Công cụ Debezium đóng vai trò một tiến trình giả lập bản sao (replication client), chuyển đổi từng biến động thêm mới "
        "(op = 'c'), cập nhật (op = 'u'), xóa (op = 'd') hoặc chụp khởi tạo (op = 'r') thành thông điệp JSON có cấu trúc gồm ảnh trước (before) và ảnh sau "
        "(after), rồi đẩy vào các chủ đề (topic) tương ứng trên Apache Kafka.",
    )
    add_prose(
        doc,
        "Apache Kafka đóng vai trò bộ đệm sự kiện phân tán bảo vệ kho dữ liệu khỏi các đợt tăng đột biến lưu lượng ghi. Do Kafka mặc định cung cấp ngữ "
        "nghĩa chuyển phát ít nhất một lần (at-least-once delivery) và chỉ bảo đảm thứ tự thông điệp trong cùng một phân vùng của một chủ đề, phía tiến "
        "trình tiêu thụ (consumer) cần thiết kế thao tác ghi lũy đẳng (idempotent UPSERT), quản lý xác nhận vị trí đọc (offset) thủ công gắn liền giao "
        "dịch cơ sở dữ liệu đích, đồng thời có cơ chế xử lý an toàn khi sự kiện giữa hai bảng có quan hệ khóa ngoại đến lệch thứ tự.",
    )

    add_h2(doc, "1.4. Cơ sở lý thuyết các bài toán khai phá dữ liệu ứng dụng")
    add_prose(
        doc,
        "Để khai thác toàn diện kho dữ liệu dịch tễ, đề tài kết hợp năm nhóm kỹ thuật khai phá dữ liệu cốt lõi đại diện cho cả học không giám sát, phân "
        "tích chuỗi trạng thái, học có giám sát, khai phá luật kết hợp và phát hiện dị thường. Thuật toán K-Means phân hoạch tập quan sát thành K cụm sao "
        "cho tổng bình phương khoảng cách Euclidean nội cụm (Inertia) là nhỏ nhất, kết hợp phân tích thành phần chính (PCA) nhằm chiếu dữ liệu chuẩn hóa "
        "xuống không gian trực giao hai chiều phục vụ kiểm chứng trực quan biên phân cụm. Trên chuỗi nhãn cụm liên tiếp theo tuần của từng quốc gia, chuỗi "
        "Markov bậc nhất ước lượng ma trận xác suất chuyển trạng thái P(C_t+1 = j | C_t = i) để định lượng quán tính dịch bệnh và dự phóng phân bố trạng "
        "thái sau k tuần thông qua phép lũy thừa ma trận.",
    )
    add_prose(
        doc,
        "Ở nhánh học có giám sát, thuật toán Gradient Boosted Decision Trees cài đặt trong XGBoost xây dựng tuần tự tập cây quyết định nhằm tối ưu hàm mất "
        "mát phân lớp nhị phân cho bài toán cảnh báo sớm bùng phát dịch, kết hợp thuật toán TreeSHAP tính toán chính xác giá trị Shapley cộng tính theo đơn "
        "vị log-odds cho từng đặc trưng đầu vào nhằm loại bỏ tính hộp đen của mô hình. Đối với dữ liệu bệnh nhân ẩn danh, thuật toán Apriori tìm kiếm các "
        "tập hạng mục phổ biến và rút trích luật kết hợp X ⇒ Y dựa trên bốn thước đo Support, Confidence, Lift và Conviction. Cuối cùng, thuật toán "
        "Isolation Forest cô lập các điểm bất thường đa chiều thông qua độ dài đường đi trung bình trong rừng cây phân hoạch ngẫu nhiên, bổ trợ trực tiếp "
        "cho cơ chế phát hiện cụm ca dương tính bất thường bằng Z-Score trên cửa sổ trượt thời gian thực của Kafka.",
    )

    # ==========================================================================
    # CHƯƠNG 2: THIẾT KẾ KIẾN TRÚC TỔNG THỂ VÀ TRIỂN KHAI HẠ TẦNG
    # ==========================================================================
    add_h1(doc, "CHƯƠNG 2: THIẾT KẾ KIẾN TRÚC TỔNG THỂ VÀ TRIỂN KHAI HẠ TẦNG", page_break=True)

    add_h2(doc, "2.1. Kiến trúc tổng thể năm tầng tích hợp Batch ETL và Streaming CDC")
    add_prose(
        doc,
        "Kiến trúc tổng thể của hệ thống được tổ chức thành năm tầng chức năng tách biệt rõ trách nhiệm, bảo đảm tính kết nối lỏng và khả năng tái lập "
        "toàn phần. Tầng nguồn dữ liệu bao gồm hai nguồn dịch tễ công khai quốc tế (OWID CSV và WHO REST API) cùng cơ sở dữ liệu giao dịch nội bộ MySQL "
        "8.0 mô phỏng hệ thống quản lý bệnh nhân và tiêm chủng. Tầng thu thập và điều phối tách làm hai nhánh song song: nhánh xử lý theo lô do Apache "
        "Airflow 2.9.3 điều phối đưa dữ liệu thô vào vùng hạ cánh MinIO S3 trước khi làm sạch nạp vào kho dữ liệu, trong khi nhánh thời gian thực sử dụng "
        "Debezium Connect 2.5 kết nối trực tiếp vào Binlog MySQL để đẩy biến động qua Apache Kafka tới tiến trình Python CDC Consumer.",
    )
    add_prose(
        doc,
        "Toàn bộ dữ liệu sau chuẩn hóa hội tụ về tầng kho dữ liệu trung tâm PostgreSQL 15 với lược đồ Bông tuyết và 17 khung nhìn ngữ nghĩa đã Việt hóa. "
        "Từ kho dữ liệu này, tầng khai phá dữ liệu vận hành tự động năm mô hình học máy và lưu kết quả dự báo, phân cụm, ma trận chuyển dịch, luật kết hợp "
        "cũng như các điểm dị thường ngược trở lại kho dữ liệu, đồng thời xuất tệp mô hình XGBoost đã huấn luyện (early_warning_model.pkl) ra thư mục chia "
        "sẻ. Ở tầng phục vụ cuối cùng, Apache Superset đảm nhiệm bốn cụm bảng điều khiển BI tổng hợp đa chiều, còn Cổng tương tác AI Streamlit kết hợp "
        "dữ liệu trực tiếp từ PostgreSQL với tệp mô hình học máy để cung cấp khả năng mô phỏng giả định What-If và cảnh báo ổ dịch tức thời.",
    )

    add_figure(
        doc,
        DIAGRAMS_DIR / "01_kien_truc_tong_the_he_thong.png",
        "Hình 2.1. Sơ đồ kiến trúc tổng thể năm tầng của nền tảng dữ liệu và khai phá dịch tễ COVID-19.",
        width_cm=16.2,
    )

    add_h2(doc, "2.2. Hạ tầng triển khai Docker Compose, mạng nội bộ và lưu trữ bền vững")
    add_prose(
        doc,
        "Toàn bộ hệ sinh thái gồm 11 dịch vụ chạy thường trực cùng hai tác vụ khởi tạo tự động một lần (dwh-migrate cập nhật lược đồ SQL và airflow-init "
        "khởi tạo cơ sở dữ liệu điều phối, tài khoản quản trị cũng như bucket MinIO) được đóng gói trong một tệp docker-compose.yml thống nhất, tối ưu hóa "
        "cho môi trường Windows Docker Desktop sử dụng nhân WSL2. Mọi container giao tiếp với nhau qua mạng cầu nối nội bộ health_data_network bằng tên dịch "
        "vụ DNS nội bộ, trong khi các cổng ánh xạ ra máy chủ Windows được quy hoạch tách biệt (MySQL ở cổng 3307, PostgreSQL ở cổng 5433, Airflow ở 8081, "
        "Superset ở 8089, Streamlit AI Portal ở 8501) nhằm loại trừ hoàn toàn xung đột với các phần mềm cài đặt sẵn trên máy cá nhân.",
    )
    add_prose(
        doc,
        "Để bảo đảm khởi động đúng thứ tự phụ thuộc mà không phát sinh lỗi kết nối sớm, tệp điều phối kết hợp chặt chẽ cơ chế depends_on với các lệnh "
        "kiểm tra sức khỏe dịch vụ (healthcheck) cho MySQL, PostgreSQL, MinIO và Airflow Webserver. Dữ liệu bền vững của các hệ quản trị cơ sở dữ liệu, "
        "Kafka, Zookeeper, MinIO và Superset được gắn vào bảy Docker Persistent Volumes độc lập, trong khi thư mục ./data/models/ được ánh xạ chia sẻ giữa "
        "Airflow (quyền ghi mô hình sau huấn luyện) và container ai-portal (quyền chỉ đọc để thực thi suy luận trực tuyến).",
    )

    add_figure(
        doc,
        DIAGRAMS_DIR / "03_ha_tang_docker_11_containers.png",
        "Hình 2.2. Sơ đồ triển khai hạ tầng Docker Compose gồm 11 containers thường trực, 2 init jobs và 7 volumes.",
        width_cm=16.2,
    )

    add_table(
        doc,
        "Bảng 2.1. Quy hoạch 11 container dịch vụ, cổng ánh xạ và vai trò trong hạ tầng Docker",
        ["STT & Dịch vụ", "Image / Nguồn dựng", "Cổng Host → Nội bộ", "Vai trò vận hành chính"],
        [
            ["1. mysql-oltp", "mysql:8.0", "3307 → 3306", "CSDL giao dịch OLTP bệnh nhân & tiêm chủng (bật Binlog ROW)."],
            ["2. minio", "elestio/minio:latest", "9000 / 9001", "Data Lake chuẩn S3 lưu trữ dữ liệu thô bất biến (Landing Zone)."],
            ["3. postgres-dwh", "postgres:15-alpine", "5433 → 5432", "Kho dữ liệu Snowflake (health_dwh) và metadata của Airflow."],
            ["4. zookeeper", "debezium/zookeeper:2.5", "2181", "Điều phối trạng thái cụm hàng đợi sự kiện Kafka."],
            ["5. kafka", "debezium/kafka:2.5", "9092 → 9092", "Message Broker phân tán lưu trữ 3 topics CDC từ MySQL."],
            ["6. debezium", "debezium/connect:2.5", "8083 → 8083", "Đọc Binlog MySQL qua connector v2 và phát bản tin JSON vào Kafka."],
            ["7. cdc-consumer", "./cdc/Dockerfile", "Nội bộ", "Ẩn danh PII, UPSERT sang DWH và dò ổ dịch trực tuyến 300 giây."],
            ["8–9. airflow-web/sched", "apache/airflow:2.9.3", "8081 → 8080", "Điều phối DAG Batch ETL và huấn luyện tự động 5 mô hình ML."],
            ["10. superset", "apache/superset:3.1.1", "8089 → 8088", "Phục vụ 4 cụm Dashboard BI gồm 17 Datasets và 28 biểu đồ."],
            ["11. ai-portal", "./portal/Dockerfile", "8501 → 8501", "Cổng tương tác AI Streamlit gồm 4 Tab suy luận What-If & cảnh báo."],
        ],
        [3.3, 3.4, 2.8, 6.8],
    )

    # ==========================================================================
    # CHƯƠNG 3: THU THẬP, LÀM SẠCH VÀ TÍCH HỢP DỮ LIỆU ĐA NGUỒN
    # ==========================================================================
    add_h1(doc, "CHƯƠNG 3: THU THẬP, LÀM SẠCH VÀ TÍCH HỢP DỮ LIỆU ĐA NGUỒN", page_break=True)

    add_h2(doc, "3.1. Đặc tả ba nguồn dữ liệu đa dạng")
    add_prose(
        doc,
        "Hệ thống giải quyết bài toán tích hợp dữ liệu đa nguồn thông qua việc kết hợp ba nguồn dữ liệu khác biệt cả về cấu trúc lưu trữ, chu kỳ cập nhật "
        "lẫn độ mịn thông tin. Nguồn thứ nhất là tập dữ liệu dịch tễ chuỗi thời gian toàn cầu của Our World in Data (OWID) định dạng CSV theo mã quốc gia "
        "ISO-3, cung cấp 393.903 bản ghi ngày của hơn 200 quốc gia và vùng lãnh thổ từ 01/01/2020 đến 14/08/2024 (thời điểm OWID chốt chuỗi COVID-19 toàn "
        "cầu). Nguồn này chứa đầy đủ ca mắc mới, tử vong mới, tổng ca lũy kế, tiến độ tiêm chủng đủ liều, quy mô dân số và các chỉ tiêu hạ tầng y tế nền.",
    )
    add_prose(
        doc,
        "Nguồn thứ hai là dữ liệu đối chiếu từ Tổ chức Y tế Thế giới (WHO) gồm 21.870 bản ghi ngày giai đoạn 2020–2023 cho 15 quốc gia trọng điểm theo mã "
        "ISO-2 và phân vùng dịch tễ WHO Region, kết hợp chỉ tiêu giường bệnh trên 1.000 dân từ WHO Global Health Observatory. Dữ liệu WHO được lưu ở bảng "
        "riêng dwh.fact_who_covid_daily nhằm đối chiếu chéo đa nguồn mà không gây nhân đôi số liệu với nguồn OWID. Nguồn thứ ba là cơ sở dữ liệu quan hệ "
        "MySQL 8.0 (vaccination_oltp) mô phỏng hệ thống quản lý tiêm chủng và khai báo y tế nội bộ tại Việt Nam gồm ba bảng chuẩn hóa: danh mục cơ sở tiêm "
        "chủng (vaccination_centers), hồ sơ bệnh nhân (patients) và giao dịch từng mũi tiêm (vaccination_records) với hơn 1.520 hồ sơ bệnh nhân và 2.910 "
        "mũi tiêm phân bố trên các tỉnh, thành phố.",
    )

    add_table(
        doc,
        "Bảng 3.1. Tổng hợp đặc điểm kỹ thuật của ba nguồn dữ liệu đầu vào",
        ["Nguồn dữ liệu", "Định dạng & Giao thức", "Độ mịn & Quy mô", "Cơ chế thu thập & Vai trò"],
        [
            ["1. Our World in Data\n(OWID Global)", "CSV qua HTTP GET\n(Chuẩn mã ISO-3)", "Quốc gia – Ngày\n393.903 dòng (2020–08/2024)", "Airflow Batch → MinIO → fact_cases.\nĐầu vào cho K-Means, Markov, XGBoost, IF."],
            ["2. Tổ chức Y tế Thế giới\n(WHO Daily & GHO)", "CSV / OData REST API\n(Chuẩn mã ISO-2)", "Quốc gia – Ngày\n21.870 dòng (15 QG trọng điểm)", "Airflow Batch → MinIO → fact_who_covid_daily.\nĐối chiếu chéo đa nguồn & hạ tầng giường bệnh."],
            ["3. MySQL 8.0 OLTP\n(vaccination_oltp)", "CSDL quan hệ + Binlog ROW\n(3 bảng giao dịch)", "Cá thể BN & Mũi tiêm\n1.520 BN, 2.910 mũi tiêm", "Debezium CDC → Kafka → DWH (< 2 giây).\nPhục vụ giám sát, Apriori & dò ổ dịch 300s."],
        ],
        [3.3, 3.4, 3.6, 6.0],
    )

    add_h2(doc, "3.2. Quy tắc làm sạch dữ liệu và kiểm soát chất lượng")
    add_prose(
        doc,
        "Dữ liệu dịch tễ công khai trong thực tế tồn tại nhiều dạng nhiễu nghiêm trọng như bản ghi tổng hợp theo châu lục hoặc nhóm thu nhập xen lẫn với "
        "quốc gia (có tiền tố mã OWID_), giá trị khuyết thiếu ở các ngày cuối tuần, và giá trị âm phát sinh khi cơ quan y tế địa phương hiệu chỉnh hồi tố "
        "số liệu cũ. Trong giai đoạn biến đổi của đường ống Airflow, mọi dòng mang mã tổng hợp không phải quốc gia đều được lọc bỏ; các trường số đo ca "
        "mắc và tử vong âm được đưa về ngưỡng 0 trước khi tính toán chỉ số dẫn xuất; đồng thời chỉ tiêu độ phủ vắc-xin được xử lý đơn điệu không giảm theo "
        "từng quốc gia (cummax chia cho dân số và giới hạn trong đoạn [0, 1]) để không bị gián đoạn vào các ngày thiếu báo cáo tiêm chủng.",
    )
    add_prose(
        doc,
        "Bên cạnh đó, để khắc phục tính chu kỳ báo cáo theo ngày trong tuần (thường sụt giảm vào thứ Bảy, Chủ nhật và dồn số liệu vào đầu tuần), toàn bộ "
        "bài toán khai phá dịch tễ vĩ mô đều gộp dữ liệu theo chu kỳ bảy ngày (đơn vị quan sát quốc gia – tuần) và chuẩn hóa trên quy mô 100.000 dân. "
        "Trong khâu thu thập qua mạng, các tác vụ trích xuất đều cấu hình thời gian chờ hợp lý, đọc dữ liệu theo phân đoạn để tiết kiệm bộ nhớ và luôn lưu "
        "bản sao gốc lên MinIO S3 trước khi biến đổi, giúp dễ dàng chạy lại khi cần mà không phải tải lại từ máy chủ quốc tế.",
    )

    add_h2(doc, "3.3. Cơ chế bảo mật dữ liệu cá nhân ngay từ thiết kế (Privacy-by-Design)")
    add_prose(
        doc,
        "Do bảng bệnh nhân trong MySQL OLTP lưu trữ thông tin nhạy cảm cấp cá thể gồm họ tên (full_name) và mã định danh công dân đã băm (citizen_hash), "
        "hệ thống áp dụng nguyên tắc tối thiểu hóa dữ liệu (Data Minimization) kết hợp giả danh hóa (Pseudonymization) ở cả hai cửa ngõ rời khỏi cơ sở dữ "
        "liệu nguồn. Trên luồng đồng bộ thời gian thực, hàm xử lý sự kiện bệnh nhân trong cdc/consumer.py hoàn toàn không đọc và không lưu hai trường định "
        "danh này sang bảng dwh.dim_patient, chỉ giữ lại khóa thay thế số nguyên patient_id cùng các thuộc tính dịch tễ phi định danh gồm năm sinh, giới "
        "tính, tỉnh/thành phố, tình trạng sức khỏe và bệnh nền. Tương tự, trên nhánh sao lưu kiểm toán sang MinIO của Airflow, truy vấn trích xuất chủ động "
        "loại bỏ cột họ tên trước khi ghi tệp CSV. Cách thiết kế này bảo đảm kho dữ liệu phân tích tuyệt đối không thể truy ngược danh tính công dân, nhưng "
        "vẫn nối chính xác lịch sử mũi tiêm của từng cá thể qua khóa patient_id để phục vụ khai phá luật kết hợp.",
    )

    # ==========================================================================
    # CHƯƠNG 4: MÔ HÌNH HÓA KHO DỮ LIỆU SNOWFLAKE VÀ TẦNG NGỮ NGHĨA
    # ==========================================================================
    add_h1(doc, "CHƯƠNG 4: MÔ HÌNH HÓA KHO DỮ LIỆU SNOWFLAKE VÀ TẦNG NGỮ NGHĨA", page_break=True)

    add_h2(doc, "4.1. Thiết kế lược đồ Bông tuyết và độ mịn dữ liệu")
    add_prose(
        doc,
        "Kho dữ liệu trung tâm health_dwh triển khai trên PostgreSQL 15 được tổ chức trong lược đồ dwh theo mô hình Bông tuyết nhằm tách bạch rõ ràng "
        "các chiều phân tích với các bảng sự kiện có độ mịn khác nhau. Phân cấp địa lý được chuẩn hóa thành hai bảng dim_region (châu lục và khu vực WHO) "
        "và dim_country (mã ISO-3, tên quốc gia, dân số, GDP, số giường bệnh trên 1.000 dân, tuổi thọ trung bình). Chiều thời gian dim_date được sinh sẵn "
        "liên tục cho giai đoạn 2020–2025 sử dụng khóa tự nhiên tất định dạng số nguyên YYYYMMDD, vừa tăng tốc phép nối số nguyên so với kiểu ngày tháng, "
        "vừa cho phép nhiều tiến trình cùng tham chiếu lịch mà không phát sinh xung đột khóa tự tăng.",
    )

    add_figure(
        doc,
        orig_media_dir / "image3.png",
        "Hình 4.1. Lược đồ quan hệ Bông tuyết (Snowflake Schema) của các bảng chiều và sự kiện cốt lõi trong PostgreSQL DWH.",
        width_cm=15.8,
    )

    add_h2(doc, "4.2. Tổ chức bảng sự kiện cốt lõi và bảng lưu kết quả khai phá dữ liệu")
    add_prose(
        doc,
        "Hệ thống phân tách rạch ròi ba nhóm bảng vật lý theo đúng phạm vi nghiệp vụ và chủ quyền ghi dữ liệu. Nhóm thứ nhất phục vụ dịch tễ vĩ mô theo "
        "lô gồm dim_region, dim_country, dim_indicator, fact_cases (độ mịn một quốc gia – một ngày với ràng buộc duy nhất UNIQUE trên cặp country_id và "
        "date_id) cùng bảng đối chiếu fact_who_covid_daily. Nhóm thứ hai phục vụ luồng vận hành CDC thời gian thực gồm dim_patient (đã ẩn danh PII), "
        "dim_vaccination_center, fact_vaccination (độ mịn từng mũi tiêm liên kết khóa ngoại sang điểm tiêm, bệnh nhân và ngày tiêm) và bảng lưu cảnh báo "
        "ổ dịch trực tuyến fact_realtime_anomalies.",
    )
    add_prose(
        doc,
        "Nhóm thứ ba là hệ thống các bảng chuyên biệt lưu toàn bộ đầu ra định lượng của năm mô hình khai phá dữ liệu kèm mã phiên bản mô hình "
        "(model_version) để hỗ trợ đối sánh và tái chạy an toàn. Các bảng này bao gồm bảng gán cụm tuần fact_weekly_covid_clusters, bảng kiểm định số cụm "
        "fact_kmeans_evaluation, bảng hồ sơ cụm tự sinh fact_kmeans_cluster_profile, hai bảng chuỗi Markov fact_cluster_transition và fact_cluster_dwell_time, "
        "bộ ba bảng cảnh báo sớm fact_early_warning (tích hợp cột giải thích TreeSHAP top_reasons_vi), fact_early_warning_evaluation, "
        "fact_early_warning_feature_importance, bảng luật kết hợp fact_patient_association_rules và bảng dị thường lịch sử fact_covid_anomalies.",
    )

    add_h2(doc, "4.3. Tầng ngữ nghĩa 17 khung nhìn phân tích Việt hóa")
    add_prose(
        doc,
        "Thay vì để công cụ trực quan hóa truy vấn trực tiếp bảng vật lý thô, toàn bộ tầng phân tích được che chắn bởi 17 khung nhìn SQL (dwh.vw_*) định "
        "nghĩa trong scripts/sql/init-dwh.sql và tự động đồng bộ qua tác vụ dwh-migrate (scripts/sql/upgrade-dwh.sql). Tầng ngữ nghĩa này thực hiện ba "
        "nhiệm vụ thiết yếu: đóng gói sẵn toàn bộ phép nối nhiều bảng của lược đồ Snowflake, lọc bỏ tự động các bản ghi giữ chỗ tạm (is_placeholder = FALSE) "
        "của luồng CDC trước khi tính toán thống kê, và ánh xạ sẵn toàn bộ giá trị phân loại kỹ thuật sang các cột tiếng Việt hoàn chỉnh (*_vi) giúp cả "
        "Apache Superset lẫn Cổng tương tác AI luôn hiển thị đồng nhất một nguồn chân lý duy nhất.",
    )

    # ==========================================================================
    # CHƯƠNG 5: PIPELINE BATCH ETL, STREAMING CDC VÀ CƠ CHẾ CHỐNG XUNG ĐỘT
    # ==========================================================================
    add_h1(doc, "CHƯƠNG 5: PIPELINE BATCH ETL, STREAMING CDC VÀ CƠ CHẾ CHỐNG XUNG ĐỘT", page_break=True)

    add_h2(doc, "5.1. Điều phối luồng xử lý theo lô trên Apache Airflow")
    add_prose(
        doc,
        "Luồng xử lý mẻ được điều phối bởi Apache Airflow 2.9.3 (LocalExecutor) thông qua DAG health_data_pipeline với tham số max_active_runs = 1 nhằm "
        "ngăn chặn hiện tượng hai phiên chạy chồng chéo cùng ghi dữ liệu. Quy trình vận hành theo bốn nhịp liên tiếp: trước hết ba tác vụ trích xuất "
        "extract_owid_api, extract_who_csv và extract_mysql_oltp thực thi song song để tận dụng tối đa băng thông và đẩy tệp tạm theo ngày logic; tiếp theo "
        "tác vụ load_to_minio tải toàn bộ dữ liệu gốc lên bucket covid19-landing-zone trên MinIO S3; sau đó transform_and_load_to_dwh đọc lại từ Data Lake, "
        "làm sạch và nạp lô tốc độ cao vào PostgreSQL bằng lệnh UPSERT trong một giao dịch ACID duy nhất; cuối cùng chuỗi năm tác vụ khai phá dữ liệu "
        "(K-Means/PCA, Markov, XGBoost + TreeSHAP, Apriori và Isolation Forest) lần lượt thực thi và cập nhật đồng bộ kết quả phân tích.",
    )

    add_h2(doc, "5.2. Đường ống đồng bộ thời gian thực CDC và xử lý lệch thứ tự Kafka")
    add_prose(
        doc,
        "Trên nhánh dữ liệu vận hành nội bộ, MySQL 8.0 được cấu hình ghi nhật ký nhị phân ở định dạng ROW đầy đủ. Khi khởi động, dịch vụ cdc-consumer tự "
        "động đăng ký connector Debezium vaccination-oltp-connector-v2 theo dõi trọn vẹn ba bảng vaccination_centers, patients và vaccination_records, phát "
        "sự kiện vào ba chủ đề Kafka độc lập dưới tiền tố health_cdc.vaccination_oltp. Nhờ ghi nhận trực tiếp từ nhật ký hệ quản trị, mọi thao tác thêm "
        "mới, cập nhật và xóa cứng đều được đồng bộ sang kho dữ liệu với độ trễ đo thực tế dưới 1 giây.",
    )
    add_prose(
        doc,
        "Một thách thức kỹ thuật điển hình của kiến trúc CDC đa bảng trên Kafka là các chủ đề độc lập không bảo đảm thứ tự thời gian chéo nhau: một sự "
        "kiện ghi nhận mũi tiêm (vaccination_records) hoàn toàn có thể đến bộ tiêu thụ trước sự kiện tạo hồ sơ bệnh nhân (patients) hoặc điểm tiêm "
        "(vaccination_centers), gây lỗi vi phạm ràng buộc khóa ngoại nếu chèn trực tiếp. Hệ thống xử lý triệt để vấn đề này bằng kỹ thuật bản ghi chiều "
        "giữ chỗ (Placeholder Dimension): khi bản ghi mũi tiêm đến trước, consumer tự động chèn một dòng tạm vào dim_patient hoặc dim_vaccination_center "
        "với cờ is_placeholder = TRUE để thỏa mãn khóa ngoại; ngay khi bản tin hồ sơ thật đến sau, câu lệnh UPSERT sẽ tự động điền đầy đủ thuộc tính và "
        "chuyển cờ is_placeholder về FALSE. Đồng thời, consumer tắt chế độ tự động xác nhận offset (enable_auto_commit = False) và chỉ gọi lệnh commit "
        "lên Kafka sau khi giao dịch ghi xuống PostgreSQL đã hoàn tất thành công, kết hợp UPSERT lũy đẳng để không bao giờ mất dữ liệu hay sinh bản ghi "
        "trùng khi container khởi động lại.",
    )

    add_h2(doc, "5.3. Cơ chế phân tách chủ quyền ghi Single-Writer và đọc–ghi đồng thời MVCC")
    add_prose(
        doc,
        "Do cả luồng Batch Airflow và luồng Streaming CDC cùng ghi vào chung một cơ sở dữ liệu PostgreSQL, hệ thống áp dụng năm lớp bảo vệ đồng thời để "
        "triệt tiêu hoàn toàn xung đột ghi đè và khóa chết (deadlock). Quan trọng nhất là nguyên tắc phân tách chủ quyền ghi theo bảng (Single-Writer "
        "Ownership): tập bảng mà Airflow ghi (dịch tễ vĩ mô và kết quả ML) hoàn toàn tách rời với tập bảng mà CDC độc quyền ghi (dim_patient, "
        "dim_vaccination_center, fact_vaccination và fact_realtime_anomalies). Tác vụ extract_mysql_oltp trên Airflow chỉ sao lưu CSV lên MinIO phục vụ "
        "kiểm toán mà không ghi ngược bảng OLTP vào kho dữ liệu.",
    )
    add_prose(
        doc,
        "Bên cạnh đó, cột country_code trên các bảng của nhánh CDC được lưu dạng mã văn bản độc lập thay vì khóa ngoại cứng sang dim_country nhằm tránh "
        "khóa bảng chéo miền khi Airflow làm mới danh mục quốc gia. Bảng duy nhất cả hai nhánh cùng tham chiếu là bảng lịch dim_date dùng khóa tự nhiên "
        "tất định YYYYMMDD với thao tác duy nhất INSERT ... ON CONFLICT (date_id) DO NOTHING và tuyệt đối không xóa hay cắt bảng. Cuối cùng, cơ chế kiểm "
        "soát đồng thời đa phiên bản (MVCC — mức cô lập READ COMMITTED) của PostgreSQL cho phép Superset, Cổng AI và tác vụ khai phá Apriori đọc bản chụp "
        "nhất quán song song với luồng ghi CDC và Batch mà không chặn khóa lẫn nhau, bảo đảm người dùng giao diện không bao giờ gặp tình trạng bảng trống "
        "trong lúc hệ thống đang nạp lô.",
    )

    add_figure(
        doc,
        DIAGRAMS_DIR / "02_luong_du_lieu_va_chong_xung_dot.png",
        "Hình 5.1. Cơ chế phân tách chủ quyền ghi Single-Writer, bảng lịch dim_date tất định và đọc–ghi đồng thời MVCC.",
        width_cm=16.2,
    )

    # ==========================================================================
    # CHƯƠNG 6: KHAI PHÁ DỮ LIỆU DỊCH TỄ ĐA MÔ HÌNH (TRỌNG TÂM CHUYÊN SÂU)
    # ==========================================================================
    add_h1(doc, "CHƯƠNG 6: KHAI PHÁ DỮ LIỆU DỊCH TỄ ĐA MÔ HÌNH", page_break=True)

    add_h2(doc, "6.1. Phân cụm K-Means, kiểm định số cụm K = 2..8 và giảm chiều PCA 2D")
    add_prose(
        doc,
        "Bài toán phân cụm đặt mục tiêu gom 56.477 quan sát tuần – quốc gia từ dữ liệu OWID (giai đoạn 30/12/2019 đến 12/08/2024) thành các vùng mức độ "
        "dịch đặc trưng để hỗ trợ phân tầng phản ứng y tế. Vì thuật toán K-Means tối ưu khoảng cách Euclidean vốn rất nhạy cảm với quy mô dân số, độ lệch "
        "phân phối và đơn vị đo, dữ liệu đầu vào trải qua quy trình tiền xử lý ba bước chặt chẽ trước khi phân cụm. Trước hết, tổng ca mắc tuần và tổng "
        "tử vong tuần được chuẩn hóa trên 100.000 dân nhằm loại bỏ sai lệch giữa quốc gia hàng tỷ dân với quốc gia nhỏ. Tiếp đó, phép biến đổi logarit "
        "tự nhiên log1p(x) = ln(1 + x) được áp dụng để nén đuôi phân phối lệch phải cực đoan của các đợt bùng phát hàm mũ (đồng thời xử lý an toàn các "
        "tuần có 0 ca mà không sinh lỗi toán học), đi kèm biến tốc độ biến động log giữa tuần hiện tại và tuần liền trước. Cuối cùng, phép chuẩn hóa "
        "Z-score (StandardScaler) đưa cả ba chiều đặc trưng về trung bình 0 và độ lệch chuẩn 1 để đóng góp công bằng vào khoảng cách Euclidean.",
    )
    add_formula(
        doc,
        "J = Σ(k=1..K) Σ(x ∈ C_k) || x − μ_k ||²     với     s(i) = (b(i) − a(i)) / max{a(i), b(i)}",
        "Trong đó J là tổng bình phương khoảng cách nội cụm (Inertia / WCSS) cần tối thiểu hóa, còn s(i) là hệ số Silhouette đo độ tách biệt của từng quan sát.",
    )
    add_prose(
        doc,
        "Để lựa chọn số cụm K có căn cứ định lượng thay vì áp đặt chủ quan, mô-đun weekly_covid_kmeans.py thực nghiệm toàn bộ dải K từ 2 đến 8 bằng bốn "
        "thước đo độc lập: Inertia (phương pháp khuỷu tay), hệ số Silhouette, chỉ số Davies–Bouldin và chỉ số Calinski–Harabasz. Riêng với hệ số "
        "Silhouette có độ phức tạp không gian O(N²), nếu tính ma trận khoảng cách đầy đủ trên 56.477 điểm sẽ tiêu tốn khoảng 25,5 GB bộ nhớ cho mỗi giá "
        "trị K; do đó hệ thống áp dụng kỹ thuật lấy mẫu ngẫu nhiên cố định hạt giống (sample_size = 10.000, random_state = 42) riêng cho phép tính "
        "Silhouette trong khi vẫn huấn luyện K-Means và tính Inertia cùng Davies–Bouldin trên toàn bộ 100% tập dữ liệu.",
    )
    add_prose(
        doc,
        "Kết quả kiểm định cho thấy Inertia giảm nhanh từ 100.175 (K = 2) xuống 75.258 (K = 3), 57.580 (K = 4) và 40.018 (K = 5) trước khi thoải dần. "
        "Về độ tách cụm, K = 5 đạt đỉnh Silhouette 0,582 (Davies–Bouldin 0,672), trong khi K = 4 đạt Silhouette 0,548 (Davies–Bouldin 0,737). Hệ thống "
        "lựa chọn K = 4 làm cấu hình vận hành mặc định vì bốn cụm ánh xạ trực tiếp vào bốn cấp độ nguy cơ dịch tễ quen thuộc của ngành y tế (Xanh – Vàng "
        "– Cam – Đỏ) và giữ ma trận chuyển dịch Markov gọn ở kích thước 4×4, tránh chia vụn nhóm trung bình không sinh thêm khuyến nghị chính sách mới. "
        "Để khắc phục hiện tượng đổi mã cụm ngẫu nhiên của K-Means (label switching), các tâm cụm sau huấn luyện được sắp xếp lại theo thứ tự tăng dần "
        "tỷ lệ ca mắc trung bình rồi biến đổi ngược về không gian gốc (scaler.inverse_transform) để tự động sinh nhãn tiếng Việt theo ngưỡng độ lớn và "
        "hướng biến động tuần (±0,15 trên thang log). Song song đó, phép chiếu PCA 2 chiều nén ba đặc trưng xuống hai trục trực giao (PCA 1 phản ánh mức "
        "độ nghiêm trọng của ca mắc/tử vong và PCA 2 phản ánh tốc độ tăng đột biến) giúp quan sát rành mạch biên phân tách của cả bốn nhóm.",
    )

    add_table(
        doc,
        "Bảng 6.1. Hồ sơ thống kê định lượng và nhãn dịch tễ tự sinh của 4 cụm K-Means (56.477 tuần – quốc gia)",
        ["Mã & Nhãn cụm tự sinh", "Số tuần – QG", "Tỷ trọng", "Ca mắc TB / 100k", "Tử vong TB / 100k", "Đặc trưng dịch tễ học nổi bật"],
        [
            ["Cụm 0: Thấp – ổn định", "35.222", "62,4%", "0,9", "0,02", "Vùng an toàn kiểm soát tốt, độ gắn kết nội cụm cao (Silhouette 0,671)."],
            ["Cụm 1: Trung bình – ổn định", "14.915", "26,4%", "136,4", "0,36", "Lây nhiễm cộng đồng mức vừa, hệ thống y tế vẫn duy trì ổn định."],
            ["Cụm 2: Cao – đang tăng", "770", "1,4%", "332,1", "0,39", "Pha chớm bùng phát tăng vọt đột biến (+705%/tuần), tử vong chưa kịp tăng."],
            ["Cụm 3: Rất cao – ổn định", "5.570", "9,9%", "442,4", "4,14", "Đỉnh dịch kéo dài, gánh nặng tử vong tăng gấp hơn 10 lần Cụm 2."],
        ],
        [3.6, 2.0, 1.6, 2.3, 2.3, 4.5],
    )

    add_h2(doc, "6.2. Khai phá động học chuyển dịch cụm bằng Chuỗi Markov và thời gian lưu trú")
    add_prose(
        doc,
        "K-Means phân loại trạng thái dịch của từng tuần độc lập nhưng chưa cho biết quy luật dịch chuyển của một quốc gia giữa các vùng dịch theo thời "
        "gian. Để khai phá tri thức tuần tự này, mô-đun covid_cluster_transitions.py sắp xếp chuỗi nhãn cụm theo trục thời gian của từng quốc gia và đếm "
        "toàn bộ các cặp chuyển trạng thái liền kề (c_t = i → c_t+1 = j) nhằm ước lượng ma trận xác suất chuyển trạng thái Markov bậc nhất P kích thước "
        "4×4 theo công thức P_ij = N_ij / Σ_k N_ik. Đồng thời, thuật toán nén dải tuần liên tiếp (Run-length Encoding) tính toán phân phối thời gian lưu "
        "trú liên tục (Dwell Time) của các đợt dịch trong từng cụm trước khi quốc gia thoát sang trạng thái khác.",
    )
    add_formula(
        doc,
        "P_ij = P(C_(t+1) = j | C_t = i) = N_ij / Σ_k N_ik     và     π_k = π_0 · P^k",
        "Trong đó π_0 là vector phân phối trạng thái cụm tại tuần xuất phát và π_k là phân phối xác suất rơi vào 4 vùng dịch sau k tuần tới.",
    )
    add_prose(
        doc,
        "Kết quả khai phá Markov mang lại nhận định có giá trị thực tiễn cao cho công tác điều phối nguồn lực y tế. Cụm 2 (Cao – đang tăng) có xác suất "
        "tự duy trì ở tuần kế tiếp chỉ 1,95% với thời gian lưu trú trung bình đúng 1,02 tuần/đợt (đợt dài nhất cũng chỉ 2 tuần trên 755 đợt ghi nhận), "
        "xác nhận đây là pha quá độ bùng phát cực nhanh trước khi dịch chuyển sang vùng cao kéo dài hoặc chững lại. Ngược lại, một khi quốc gia đã rơi "
        "vào Cụm 3 (Rất cao – ổn định), xác suất tiếp tục duy trì trạng thái đỏ ở tuần sau lên tới 82,30% và thời gian lưu trú trung bình đạt 5,65 tuần "
        "liên tiếp (đợt kỷ lục kéo dài 75 tuần). Con số 5,65 tuần là căn cứ định lượng trực tiếp giúp cơ quan y tế dự trù cơ số giường hồi sức tích cực, "
        "oxy y tế và nhân lực tối thiểu cho chu kỳ năm đến sáu tuần ngay khi phát hiện dấu hiệu bước vào đỉnh dịch. Trong khi đó, Cụm 0 (Thấp – ổn định) "
        "thể hiện độ bền vững rất cao với xác suất giữ cụm 94,77% và thời gian lưu trú trung bình 17,15 tuần mỗi đợt.",
    )

    add_table(
        doc,
        "Bảng 6.2. Thống kê thời gian lưu trú liên tục (Dwell Time) và xác suất duy trì cụm của chuỗi Markov",
        ["Nhãn cụm dịch tễ", "Số đợt lưu trú", "Lưu trú TB (tuần/đợt)", "Trung vị (tuần)", "Đợt dài nhất (tuần)", "Xác suất giữ cụm (%)"],
        [
            ["Cụm 0: Thấp – ổn định", "2.054", "17,15", "4,0", "240", "94,77%"],
            ["Cụm 1: Trung bình – ổn định", "2.338", "6,38", "3,0", "109", "84,40%"],
            ["Cụm 2: Cao – đang tăng", "755", "1,02", "1,0", "2", "1,95%"],
            ["Cụm 3: Rất cao – ổn định", "986", "5,65", "2,0", "75", "82,30%"],
        ],
        [4.2, 2.2, 2.8, 2.1, 2.5, 2.5],
    )

    add_h2(doc, "6.3. Dự báo cảnh báo sớm trước hai tuần bằng XGBoost và giải thích TreeSHAP")
    add_prose(
        doc,
        "Để chuyển từ mô tả hiện trạng sang cảnh báo chủ động, mô-đun covid_early_warning.py xây dựng bài toán phân lớp nhị phân dự báo nguy cơ bùng phát "
        "dịch trước chân trời H = 2 tuần. Một quan sát (quốc gia, tuần t) được gán nhãn dương tính (surge = 1) khi tỷ lệ ca mắc tại tuần t + 2 tăng tối "
        "thiểu 1,5 lần so với tuần t đồng thời đạt ngưỡng tuyệt đối từ 10 ca trên 100.000 dân trở lên. Điều kiện kép này có ý nghĩa thực tiễn quan trọng "
        "vì nó lọc bỏ hiện tượng nhiễu số nhỏ (chẳng hạn tăng từ 0,2 lên 0,4 ca/100.000 dân tuy gấp đôi nhưng không tạo áp lực dịch tễ thật). Mô hình sử "
        "dụng 18 đặc trưng nhân quả chỉ tính từ thông tin có mặt tại thời điểm t trở về trước, bao gồm mức ca mắc log hiện tại và ba độ trễ 1–3 tuần, "
        "trung bình và độ lệch chuẩn trượt 4 tuần, tốc độ tăng 1–2 tuần, gia tốc lây nhiễm, mức tử vong và tỷ lệ CFR trượt 4 tuần, tỷ lệ phủ vắc-xin "
        "(≥ 1 mũi và đủ liều), thành phần chu kỳ mùa vụ sin/cos theo tuần trong năm, xu hướng tăng trung bình toàn cầu cùng tuần và mã cụm K-Means hiện tại.",
    )
    add_prose(
        doc,
        "Điểm then chốt bảo đảm tính trung thực khoa học của bài toán chuỗi thời gian là cơ chế chống rò rỉ dữ liệu tương lai (Data Leakage). Thay vì "
        "chia tập ngẫu nhiên, dữ liệu được sắp xếp nghiêm ngặt theo thời gian và áp dụng kỹ thuật Purged Time Split: tách 80% giai đoạn đầu làm tập huấn "
        "luyện (44.520 mẫu) và 20% giai đoạn sau (từ 27/03/2023 đến 05/08/2024, gồm 11.006 mẫu) làm tập kiểm thử độc lập, đồng thời loại bỏ hoàn toàn "
        "khoảng trống hai tuần (purge gap = H) sát biên chia tập để nhãn tương lai t + 2 của tập huấn luyện không chồng lấn vào tập kiểm thử. Bên cạnh "
        "đó, vì sự kiện bùng phát là lớp hiếm mất cân bằng mạnh, mô hình cân trọng số lớp dương bằng scale_pos_weight và tối ưu ngưỡng quyết định theo "
        "F1-Score trên tập thẩm định nội bộ (đạt ngưỡng báo động tối ưu 0,64). Để chứng minh biến cluster_id không gây rò rỉ thông tin từ tương lai, nhóm "
        "thực hiện thêm thí nghiệm kiểm định loại trừ (Ablation Study) bỏ hoàn toàn cluster_id khỏi tập đặc trưng và ghi nhận ROC-AUC đạt 0,926 (PR-AUC "
        "0,264), tương đương mô hình đầy đủ.",
    )

    add_table(
        doc,
        "Bảng 6.3. Đối sánh hiệu năng 3 mô hình cảnh báo sớm trên 11.006 mẫu kiểm thử Purged Time Split",
        ["Mô hình dự báo", "ROC-AUC", "PR-AUC (Lớp hiếm)", "F1-Score", "Recall", "Precision"],
        [
            ["XGBoost (Cây tăng cường — Chính)", "0,925", "0,270", "0,356", "0,663", "0,244"],
            ["Hồi quy Logistic (Logistic Regression)", "0,876", "0,165", "0,282", "0,750", "0,173"],
            ["Luật ngưỡng cơ sở (Tăng ≥ 25%/tuần)", "0,728", "0,070", "0,161", "0,347", "0,104"],
        ],
        [5.5, 2.0, 2.8, 2.0, 2.0, 2.0],
    )

    add_prose(
        doc,
        "Trên bài toán lớp hiếm, chỉ số PR-AUC phản ánh chính xác hơn khả năng bắt trúng ổ dịch mà ít báo động nhầm: XGBoost đạt PR-AUC = 0,270 (gấp gần "
        "bốn lần luật cơ sở 0,070 và vượt trội so với Hồi quy Logistic 0,165) với ROC-AUC đạt 0,925. Ba nhóm đặc trưng đóng góp lớn nhất vào quyết định "
        "của cây tăng cường là mức ca mắc hiện tại (17,98%), trung bình trượt 4 tuần (12,64%) và tốc độ tăng trưởng ca mắc 1–2 tuần (20,44%). Đặc biệt, "
        "nhằm giải quyết nhược điểm hộp đen của mô hình cây tổ hợp, hệ thống sử dụng cơ chế tính đóng góp TreeSHAP chính xác (pred_contribs=True) phân rã "
        "giá trị log-odds của từng dự báo thành đóng góp cộng tính của từng đặc trưng. Nhờ đó, mỗi quốc gia trên bảng xếp hạng cảnh báo sớm đều đi kèm "
        "ba nguyên nhân cục bộ rõ ràng bằng tiếng Việt (chẳng hạn trường hợp Romania có xác suất bùng phát 85,8% do tốc độ tăng 2 tuần đẩy rủi ro +0,58, "
        "tốc độ tăng 1 tuần +0,54 và mức ca mắc hiện tại +0,44).",
    )

    add_h2(doc, "6.4. Khai phá luật kết hợp trên hồ sơ bệnh nhân và tiêm chủng CDC (Apriori)")
    add_prose(
        doc,
        "Trên dữ liệu vận hành nội bộ đã được luồng CDC đồng bộ ẩn danh về kho dữ liệu, mô-đun patient_association_rules.py nối bảng dim_patient với "
        "fact_vaccination qua khóa giả danh patient_id để chuyển đổi mỗi bệnh nhân thành một giỏ giao dịch năm chiều rời rạc gồm nhóm tuổi, giới tính, "
        "bệnh nền mạn tính, số mũi vắc-xin đã tiêm (0 mũi, 1 mũi, đủ 2 mũi hoặc nhắc lại ≥ 3 mũi) và loại vắc-xin chính, hướng tới vế phải là kết cục sức "
        "khỏe của bệnh nhân. Thuật toán Apriori tìm kiếm các tập hạng mục phổ biến và rút trích 40 quy luật mạnh nhất thỏa mãn đồng thời các ngưỡng độ "
        "phổ biến tối thiểu Support ≥ 1,5%, độ tin cậy Confidence ≥ 45% và độ nâng Lift ≥ 1,25.",
    )
    add_prose(
        doc,
        "Trong bốn độ đo đánh giá luật kết hợp, chỉ số Độ nâng Lift = P(X ∩ Y) / [P(X)·P(Y)] đóng vai trò bộ lọc then chốt chống lại các tương quan giả "
        "tạo: một luật chỉ có ý nghĩa dịch tễ thực sự khi Lift lớn hơn 1 rõ rệt, cho thấy sự xuất hiện của tổ hợp yếu tố nguy cơ ở vế trái làm tăng xác "
        "suất nhiễm bệnh gấp nhiều lần so với tỷ lệ nền trung bình của quần thể. Song song đó, chỉ số Conviction đo mức độ thường xuyên mà luật sẽ bị sai "
        "nếu vế trái và vế phải độc lập nhau. Kết quả thực nghiệm trên 1.520 hồ sơ bệnh nhân ẩn danh làm nổi bật sự cộng hưởng nguy hiểm giữa bệnh nền "
        "mạn tính và việc chưa tiêm đủ liều cơ bản.",
    )

    add_table(
        doc,
        "Bảng 6.4. Một số luật kết hợp dịch tễ tiêu biểu có Độ nâng (Lift) cao nhất trên dữ liệu CDC",
        ["Hạng", "Tổ hợp điều kiện (Vế trái) ⇒ Kết cục sức khỏe", "Support (%)", "Confidence (%)", "Lift", "Conviction"],
        [
            ["1", "Bệnh nền: Tiểu đường + Chưa tiêm (0 mũi) ⇒ Dương tính COVID-19", "1,58%", "82,8%", "2,96x", "4,18"],
            ["2", "Giới tính: Nam + Chưa tiêm (0 mũi) + Tuổi ≥ 60 ⇒ Dương tính COVID-19", "1,64%", "78,1%", "2,79x", "3,20"],
            ["3", "Bệnh nền: Tăng huyết áp + Mới tiêm 1 mũi ⇒ Dương tính COVID-19", "2,04%", "73,8%", "2,64x", "2,75"],
            ["4", "Chưa tiêm (0 mũi) + Tuổi ≥ 60 ⇒ Dương tính COVID-19", "2,50%", "70,4%", "2,52x", "2,43"],
            ["5", "Bệnh nền: Tiểu đường + Tuổi 40–59 ⇒ Dương tính COVID-19", "1,64%", "65,8%", "2,35x", "2,11"],
        ],
        [1.1, 7.6, 2.0, 2.2, 1.5, 1.9],
    )

    add_h2(doc, "6.5. Phát hiện bất thường kép: Isolation Forest lịch sử và bộ dò ổ dịch Kafka")
    add_prose(
        doc,
        "Bài toán phát hiện bất thường được triển khai đồng thời ở hai tầng thời gian nhằm giải quyết hai mục đích khác nhau. Ở tầng dữ liệu lịch sử toàn "
        "cầu, mô-đun covid_anomaly_detection.py sử dụng thuật toán Isolation Forest (200 cây cô lập, tỷ lệ dị thường contamination = 2%) quét không giám "
        "sát 56.477 tuần – quốc gia trên không gian năm đặc trưng gồm mức ca mắc log, mức tử vong log, Z-score ca mắc nội quốc gia, Z-score tử vong nội "
        "quốc gia và tỷ lệ CFR tuần. Nguyên lý của Isolation Forest dựa trên nhận xét rằng các điểm dị thường ít xuất hiện và nằm xa khối dữ liệu bình "
        "thường nên cần ít phép chia ngẫu nhiên hơn để bị cô lập hoàn toàn trong cây; điểm bất thường được chuẩn hóa theo độ dài đường đi trung bình "
        "s(x, n) = 2^(−E(h(x))/c(n)). Trong tổng số 1.130 tuần bất thường được phát hiện, bộ phân loại hậu nghiệm tách bạch chính xác 570 tuần nhiễu dồn "
        "hoặc hiệu chỉnh báo cáo (do cộng dồn số liệu sau kỳ nghỉ), 532 tuần tử vong tăng dị thường và 28 tuần đột biến ca mắc cục bộ thực sự, giúp bảo vệ "
        "nhà phân tích không nhầm lẫn đỉnh nhiễu thống kê với ổ dịch thật.",
    )
    add_prose(
        doc,
        "Ở tầng dữ liệu trực tuyến, lớp StreamingOutbreakDetector cài đặt trực tiếp trong cdc/consumer.py giám sát dòng sự kiện bệnh nhân dương tính "
        "(CONFIRMED_COVID) với độ phức tạp O(1) cho mỗi bản tin bằng cấu trúc hàng đợi hai đầu deque duy trì cửa sổ trượt 300 giây theo từng tỉnh, thành "
        "phố. Thuật toán chủ động loại trừ các sự kiện chụp khởi tạo (op = 'r') để tránh báo động giả lúc khởi động hệ thống. Khi số ca dương tính tại một "
        "địa phương đạt từ 8 ca trở lên trong 300 giây, bộ dò tính nền trung bình các tỉnh còn lại (baseline_avg), ước lượng độ lệch chuẩn Poisson "
        "baseline_std = max(1, √(baseline_avg + 1)) và tính chỉ số lệch chuẩn không gian Z = (count − baseline_avg) / baseline_std. Kịch bản kiểm thử "
        "bùng phát 8 ca dương tính tại Hà Nội cho Z-Score = 4,95 (mức CẢNH BÁO CAO), kèm cơ chế nghỉ 30 giây (cooldown) chống gửi trùng, ghi thẳng vào "
        "dwh.fact_realtime_anomalies với tổng độ trễ đầu – cuối dưới 3 giây.",
    )

    # ==========================================================================
    # CHƯƠNG 7: TRỰC QUAN HÓA BI TRÊN APACHE SUPERSET VÀ CỔNG TƯƠNG TÁC AI
    # ==========================================================================
    add_h1(doc, "CHƯƠNG 7: TRỰC QUAN HÓA BI TRÊN APACHE SUPERSET VÀ CỔNG TƯƠNG TÁC AI", page_break=True)

    add_h2(doc, "7.1. Tự động hóa khởi tạo tầng BI qua REST API và quy ước màu sắc ngữ nghĩa")
    add_prose(
        doc,
        "Toàn bộ tầng trực quan hóa trên Apache Superset (cổng 8089) được quản trị dưới dạng mã nguồn thông qua kịch bản scripts/init_superset_dashboards.py "
        "sử dụng thư viện chuẩn Python gọi trực tiếp vào Superset REST API. Kịch bản tự động kết nối kho dữ liệu Health DWH, đăng ký và đồng bộ từ điển "
        "hơn 160 nhãn hiển thị tiếng Việt cho toàn bộ 17 Dataset Views, khởi tạo 28 biểu đồ và dàn trang trên hệ lưới 12 cột cho bốn cụm bảng điều khiển. "
        "Xuyên suốt cả bốn bảng điều khiển Superset lẫn Cổng AI Streamlit, hệ thống thống nhất một bảng màu ngữ nghĩa dịch tễ duy nhất: màu xanh ngọc biểu "
        "thị trạng thái an toàn và ổn định, màu vàng hổ phách biểu thị mức trung bình hoặc cần theo dõi, màu cam biểu thị pha tăng tốc cảnh báo và màu đỏ "
        "biểu thị mức nguy cơ cao, ổ dịch hoặc ca dương tính.",
    )

    add_h2(doc, "7.2. Cụm Dashboard 1: Tổng quan phân cụm dịch tễ COVID-19 toàn cầu")
    add_prose(
        doc,
        "Cụm Dashboard 1 (đường dẫn /superset/dashboard/covid19-kmeans-clusters/) gồm bốn biểu đồ đóng vai trò trang tổng quan điều hành, cô đọng bức "
        "tranh phân nhóm 56.477 quan sát tuần – quốc gia theo bốn trạng thái dịch tễ. Ở hàng trên, biểu đồ bong bóng đặt tỷ lệ ca mắc trung bình trên "
        "100.000 dân ở trục hoành, tỷ lệ tử vong ở trục tung và bán kính tỷ lệ với quy mô dân số, đi kèm biểu đồ vòng thể hiện tỷ trọng thời gian của "
        "từng nhóm trên toàn cầu (nhóm Thấp – ổn định chiếm 62,4%, Trung bình – ổn định 26,4%, Rất cao – ổn định 9,9% và Cao – đang tăng 1,4%). Ở hàng "
        "dưới, biểu đồ cột ghép nhân hệ số 50 cho tỷ lệ tử vong nhằm đặt hai đại lượng trên cùng thang quan sát, làm rõ sự chênh lệch lớn về áp lực tử "
        "vong giữa pha chớm bùng phát (Cụm 2: 0,39 tử vong/100k dân) với pha đỉnh dịch kéo dài (Cụm 3: 4,14 tử vong/100k dân), song hành cùng bảng tổng "
        "hợp định lượng có thanh nền so sánh trực tiếp từng cụm.",
    )
    add_figure(
        doc,
        shots_dir / "d1_full.png",
        "Hình 7.1. Ảnh chụp thực tế Cụm Dashboard 1 — Tổng quan phân cụm dịch tễ COVID-19 toàn cầu (4 biểu đồ).",
        width_cm=16.0,
    )

    add_h2(doc, "7.3. Cụm Dashboard 2: Đánh giá số cụm K, không gian PCA 2D và chuỗi Markov")
    add_prose(
        doc,
        "Cụm Dashboard 2 (đường dẫn /superset/dashboard/covid19-kmeans-mining/) gồm tám biểu đồ chia thành ba phân khu nhằm minh bạch hóa toàn bộ cơ sở "
        "toán học của mô hình phân cụm và động học chuyển trạng thái. Phân khu đầu tiên trình bày đồ thị độ phân tán nội cụm Inertia theo phương pháp "
        "khuỷu tay cùng biểu đồ cột ghép hệ số Silhouette và chỉ số Davies–Bouldin trên dải K = 2..8, trực quan hóa căn cứ lựa chọn K = 4. Phân khu thứ "
        "hai chiếu bốn cụm xuống mặt phẳng PCA hai chiều, cho thấy đám mây màu cam (Cao – đang tăng) tách rõ lên vùng trục tung cao do tốc độ nhân bội "
        "ca mắc đột biến, kết hợp biểu đồ tỷ trọng cụm, bảng hồ sơ thống kê tự sinh và đường diễn biến ca mắc trung bình theo năm tái hiện rõ các làn "
        "sóng Delta năm 2021 và đỉnh Omicron đầu năm 2022.",
    )
    add_figure(
        doc,
        shots_dir / "d2_part12.png",
        "Hình 7.2. Ảnh chụp thực tế Cụm Dashboard 2 (Phần 1 và Phần 2) — Kiểm định K = 2..8, bản đồ PCA 2D, hồ sơ cụm và chuỗi thời gian.",
        width_cm=16.0,
    )
    add_prose(
        doc,
        "Phân khu thứ ba của Cụm Dashboard 2 trực quan hóa động học chuỗi chuyển dịch cụm Markov thông qua biểu đồ cột chồng 100% biểu diễn xác suất "
        "chuyển sang tuần kế tiếp từ từng cụm nguồn và bảng thời gian lưu trú liên tục (Dwell Time). Bố cục đặt song song hai biểu đồ giúp người xem đối "
        "chiếu ngay lập tức mối liên hệ giữa xác suất tự duy trì cụm thấp của Cụm 2 (1,95% tương ứng 1,02 tuần) với độ bám trụ cao của Cụm 3 (82,30% "
        "tương ứng 5,65 tuần liên tiếp).",
    )
    add_figure(
        doc,
        shots_dir / "d2_part3.png",
        "Hình 7.3. Ảnh chụp thực tế Cụm Dashboard 2 (Phần 3) — Ma trận xác suất chuyển dịch Markov (%) và bảng Dwell Time.",
        width_cm=16.0,
    )

    add_h2(doc, "7.4. Cụm Dashboard 3: Cảnh báo sớm XGBoost + TreeSHAP và bất thường Isolation Forest")
    add_prose(
        doc,
        "Cụm Dashboard 3 (đường dẫn /superset/dashboard/covid19-early-warning/) gồm bảy biểu đồ chia làm ba phân khu phục vụ giám sát cảnh báo sớm trước "
        "hai tuần và phát hiện dị thường lịch sử. Ở phân khu đầu tiên, bản đồ thế giới ánh xạ theo mã quốc gia ISO-3 tô màu cường độ theo xác suất bùng "
        "phát hai tuần tới kết hợp vòng tròn biểu thị quy mô ca mắc hiện tại, đặt cạnh biểu đồ vòng phân tầng các quốc gia theo ba mức Nguy cơ cao, Cần "
        "theo dõi và Nguy cơ thấp. Phân khu thứ hai trình bày biểu đồ đối sánh năm chỉ số đánh giá giữa XGBoost, Hồi quy Logistic và luật cơ sở trên tập "
        "kiểm thử Purged Time Split cùng biểu đồ xếp hạng mười đặc trưng dịch tễ có trọng số đóng góp lớn nhất.",
    )
    add_figure(
        doc,
        shots_dir / "d3_part12.png",
        "Hình 7.4. Ảnh chụp thực tế Cụm Dashboard 3 (Phần 1 và Phần 2) — Bản đồ cảnh báo sớm 2 tuần tới, đối sánh 3 mô hình và Top 10 đặc trưng.",
        width_cm=16.0,
    )
    add_prose(
        doc,
        "Ngay bên dưới là bảng xếp hạng chi tiết các quốc gia theo xác suất bùng phát giảm dần tại kỳ dự báo mới nhất (tuần đầu tháng 08/2024 theo mốc "
        "chốt dữ liệu OWID), nổi bật với cột giải thích cục bộ TreeSHAP liệt kê trực tiếp ba yếu tố đẩy tăng rủi ro cho từng quốc gia. Phân khu thứ ba "
        "tổng hợp 1.130 tuần dị thường do Isolation Forest phát hiện bằng biểu đồ vòng phân loại ba nhóm nguyên nhân và bảng chi tiết kèm điểm bất thường "
        "cùng câu diễn giải tiếng Việt tự động.",
    )
    add_figure(
        doc,
        shots_dir / "d3_part3.png",
        "Hình 7.5. Ảnh chụp thực tế Cụm Dashboard 3 (Bảng xếp hạng quốc gia kèm TreeSHAP và Phần 3 Isolation Forest).",
        width_cm=16.0,
    )

    add_h2(doc, "7.5. Cụm Dashboard 4: Giám sát CDC ẩn danh, luật Apriori và cảnh báo ổ dịch Kafka")
    add_prose(
        doc,
        "Cụm Dashboard 4 (đường dẫn /superset/dashboard/covid19-cdc-patients-vaccination/) gồm chín biểu đồ kết nối trực tiếp vào các bảng vận hành nội "
        "bộ do luồng Streaming CDC cập nhật theo thời gian thực. Phân khu đầu tiên mở đầu bằng hai thẻ số liệu lớn (Big Number KPI) hiển thị tổng số hồ "
        "sơ bệnh nhân đã đồng bộ ẩn danh (1.520 hồ sơ) và tổng số mũi tiêm ghi nhận tức thời (2.910 mũi), theo sau là biểu đồ cột chồng tình trạng sức "
        "khỏe theo bốn nhóm tuổi, biểu đồ vòng cơ cấu bệnh nền mạn tính, biểu đồ số lượt tiêm phân theo bốn loại vắc-xin chủ lực và bảng thống kê ca dương "
        "tính cùng bệnh nền tại từng tỉnh, thành phố Việt Nam.",
    )
    add_figure(
        doc,
        shots_dir / "d4_part1.png",
        "Hình 7.6. Ảnh chụp thực tế Cụm Dashboard 4 (Phần 1) — KPI thời gian thực CDC, phân bố tuổi, bệnh nền, vắc-xin và tỉnh/thành phố.",
        width_cm=16.0,
    )
    add_prose(
        doc,
        "Phân khu thứ hai trình bày trực quan kết quả khai phá luật kết hợp Apriori gồm biểu đồ cột kép so sánh Độ nâng Lift và Độ tin cậy Confidence của "
        "mười tổ hợp nguy cơ cao nhất đặt cạnh bảng tra cứu đầy đủ 40 luật kèm số bệnh nhân khớp và độ thuyết phục Conviction. Phân khu thứ ba dành toàn "
        "bộ chiều ngang cho bảng cảnh báo ổ dịch bất thường thời gian thực từ luồng Kafka CDC, ghi nhận tức thì các cụm ca dương tính vượt ngưỡng Z-Score "
        "trong cửa sổ trượt 300 giây như kịch bản tại Hà Nội (8 ca dương tính, Z-Score = 4,95, mức CẢNH BÁO CAO).",
    )
    add_figure(
        doc,
        shots_dir / "d4_part23.png",
        "Hình 7.7. Ảnh chụp thực tế Cụm Dashboard 4 (Phần 2 và Phần 3) — Top 10 & bảng luật kết hợp Apriori cùng bảng cảnh báo ổ dịch Kafka CDC.",
        width_cm=16.0,
    )

    add_h2(doc, "7.6. Cổng Tương tác AI và Giám sát Dịch tễ COVID-19 (Streamlit Portal)")
    add_prose(
        doc,
        "Bổ trợ cho bốn cụm bảng điều khiển BI tĩnh của Apache Superset, Cổng Tương tác AI chạy tại địa chỉ http://localhost:8501 (mã nguồn portal/app.py) "
        "hoạt động ở chế độ chỉ đọc đối với cơ sở dữ liệu nhưng thực thi suy luận trực tiếp trên mô hình học máy trong bộ nhớ RAM. Ngay đầu trang là biểu "
        "ngữ cảnh báo ổ dịch màu đỏ đồng bộ trực tiếp từ bảng cảnh báo thời gian thực Kafka theo múi giờ Việt Nam. Trong Tab 1, người dùng điều chỉnh bảy "
        "tham số giả định dịch tễ ở cột trái để hệ thống tái tạo vector 18 đặc trưng, gọi trực tiếp mô hình XGBoost từ tệp early_warning_model.pkl và cập "
        "nhật ngay thẻ xác suất bùng phát sau hai tuần cùng biểu đồ phân rã TreeSHAP tám đặc trưng tác động mạnh nhất mà không làm thay đổi dữ liệu gốc "
        "trong kho dữ liệu.",
    )
    add_figure(
        doc,
        shots_dir / "ai_tab1.png",
        "Hình 7.8. Cổng Tương tác AI (:8501) — Biểu ngữ báo động đỏ Kafka CDC và Tab 1 mô phỏng What-If trên XGBoost + TreeSHAP.",
        width_cm=15.8,
    )
    add_prose(
        doc,
        "Ba phân hệ tiếp theo mở rộng khả năng tương tác cho bác sĩ lâm sàng và chuyên gia dịch tễ. Tab 2 cho phép nhập hồ sơ bệnh nhân năm chiều (nhóm "
        "tuổi, giới tính, bệnh nền, số mũi tiêm và loại vắc-xin) để thuật toán khớp tập con tiền đề đối chiếu trực tiếp với tập luật Apriori và bật cảnh "
        "báo nguy cơ cá nhân kèm khuyến nghị tiêm nhắc lại. Tab 3 trực quan hóa quỹ đạo chuyển cụm lịch sử của từng quốc gia (mặc định Việt Nam) có đánh "
        "dấu trực tiếp chữ X tại các tuần bất thường do Isolation Forest phát hiện, đi kèm thanh trượt dự phóng phân phối trạng thái chuỗi Markov P^k cho "
        "từ 1 đến 16 tuần tiếp theo. Cuối cùng, Tab 4 đóng vai trò trung tâm giám sát bất thường kép, hiển thị song song danh sách cảnh báo ổ dịch nội địa "
        "từ luồng Kafka và bộ lọc tương tác khảo sát 200 tuần dị thường nghiêm trọng nhất toàn cầu.",
    )
    add_figure(
        doc,
        shots_dir / "ai_tab2.png",
        "Hình 7.9. Cổng Tương tác AI (:8501) — Tab 2 tra cứu nguy cơ cá nhân đối chiếu trực tiếp tập luật kết hợp Apriori.",
        width_cm=15.8,
    )
    add_figure(
        doc,
        shots_dir / "ai_tab3.png",
        "Hình 7.10. Cổng Tương tác AI (:8501) — Tab 3 quỹ đạo phân cụm lịch sử Việt Nam tích hợp Isolation Forest và dự phóng Markov P^k.",
        width_cm=15.8,
    )
    add_figure(
        doc,
        shots_dir / "ai_tab4.png",
        "Hình 7.11. Cổng Tương tác AI (:8501) — Tab 4 trung tâm giám sát bất thường kép kết hợp Kafka CDC và Isolation Forest.",
        width_cm=15.8,
    )

    # ==========================================================================
    # CHƯƠNG 8: KIỂM THỬ VÀ ĐÁNH GIÁ HỆ THỐNG
    # ==========================================================================
    add_h1(doc, "CHƯƠNG 8: KIỂM THỬ VÀ ĐÁNH GIÁ HỆ THỐNG", page_break=True)

    add_h2(doc, "8.1. Kiểm thử tích hợp End-to-End và kết quả đo đạc thực nghiệm")
    add_prose(
        doc,
        "Hệ thống được kiểm thử theo ba cấp độ từ kiểm tra trạng thái hoạt động từng container, kiểm tra luồng dữ liệu tích hợp liên tầng (Batch ETL từ "
        "nguồn vào MinIO sang PostgreSQL; Streaming CDC từ MySQL qua Debezium và Kafka sang PostgreSQL) cho tới đối soát số liệu hiển thị giữa 28 biểu "
        "đồ trên Apache Superset, bốn phân hệ Cổng AI với các truy vấn gốc trong kho dữ liệu. Thực nghiệm trên môi trường Windows WSL2 ghi nhận toàn bộ "
        "11 container vận hành ổn định trong ngưỡng 5–7 GB bộ nhớ RAM, thời gian hoàn tất một lượt chạy đầy đủ đường ống Batch và năm mô hình khai phá "
        "dữ liệu đạt khoảng 2–3 phút, độ trễ đồng bộ một bản ghi tiêm chủng hoặc bệnh nhân mới qua CDC đạt 0,78 giây và tổng thời gian từ lúc phát sinh "
        "cụm 8 ca dương tính trên MySQL đến khi cảnh báo ổ dịch nổ lên giao diện đạt dưới 3 giây.",
    )

    add_table(
        doc,
        "Bảng 8.1. Tổng hợp kịch bản kiểm thử tích hợp và chỉ số đo đạc thực nghiệm",
        ["Hạng mục kiểm thử", "Kịch bản thực hiện", "Kết quả đo đạc & Xác nhận"],
        [
            ["Khởi tạo hạ tầng & Migration", "Chạy docker compose up --build -d trên môi trường sạch.", "11/11 containers khỏe mạnh, 17 Views DWH tự động khởi tạo."],
            ["Luồng Batch & Tính lũy đẳng", "Chạy lặp lại DAG health_data_pipeline hai lần liên tiếp.", "Nạp đủ 393.903 dòng OWID, 21.870 dòng WHO, không nhân đôi bản ghi."],
            ["Đồng bộ CDC & Ẩn danh PII", "Chèn, sửa và xóa hồ sơ bệnh nhân kèm full_name/citizen_hash.", "Đồng bộ trong 0,78 giây; dwh.dim_patient không lưu trường PII."],
            ["Cảnh báo ổ dịch trực tuyến", "Chạy demo_realtime_outbreak.ps1 bơm 8 ca dương tính Hà Nội.", "Phát hiện Z-Score = 4,95 sau < 3 giây; bật Banner đỏ trên :8501."],
            ["Trực quan hóa & Suy luận AI", "Khởi tạo Superset REST API và thử kéo thanh trượt What-If.", "28/28 biểu đồ render không lỗi; TreeSHAP & Markov P^k cập nhật tức thì."],
        ],
        [3.6, 5.7, 7.0],
    )

    add_h2(doc, "8.2. Kiểm thử đơn vị tự động (28/28 Unit Tests) và kiểm chứng chống rò rỉ")
    add_prose(
        doc,
        "Song song với kiểm thử tích hợp trên Docker, mã nguồn lõi của luồng CDC và năm mô-đun khai phá dữ liệu được bao phủ bởi bộ 28 kịch bản kiểm thử "
        "đơn vị tự động (11 bài kiểm thử cho cdc/test_consumer.py và 17 bài kiểm thử cho các mô-đun học máy trong airflow/tests/). Các ca kiểm thử xác "
        "minh chặt chẽ tính đúng đắn của quy trình cắt bỏ PII, xử lý sự kiện mũi tiêm đến trước hồ sơ bệnh nhân bằng Placeholder Dimension, logic cửa sổ "
        "trượt 300 giây và cơ chế cooldown của StreamingOutbreakDetector, tính nhất quán gán nhãn chống tráo cụm của K-Means, tính tổng hàng bằng 1 của "
        "ma trận chuyển trạng thái Markov, khoảng trống purge 2 tuần chống rò rỉ dữ liệu thời gian của XGBoost, độ nâng Lift của Apriori và khả năng phân "
        "loại dị thường của Isolation Forest. Toàn bộ 28/28 kiểm thử đều đạt trạng thái thành công (PASS 100%).",
    )

    # ==========================================================================
    # CHƯƠNG 9: KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN (DUY NHẤT KẾT LUẬN CUỐI CÙNG)
    # ==========================================================================
    add_h1(doc, "CHƯƠNG 9: KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN", page_break=True)

    add_h2(doc, "9.1. Kết quả đạt được")
    add_prose(
        doc,
        "Đề tài đã hoàn thiện trọn vẹn mục tiêu xây dựng một nền tảng dữ liệu đa nguồn kết hợp khai phá dữ liệu dịch tễ COVID-19 vận hành tự động từ "
        "khâu thu thập đến tầng phục vụ ra quyết định. Trên khía cạnh kỹ thuật dữ liệu, hệ thống đóng gói thành công 11 dịch vụ trên Docker Compose, kết "
        "hợp nhịp nhàng luồng Batch ETL (Apache Airflow và MinIO Data Lake S3) với luồng Streaming Log-based CDC (MySQL Binlog, Debezium và Apache Kafka) "
        "đổ chung về kho dữ liệu Snowflake trên PostgreSQL 15 mà vẫn bảo đảm tuyệt đối an toàn đồng thời nhờ nguyên tắc Single-Writer, cơ chế Placeholder "
        "Dimension và PostgreSQL MVCC, đồng thời thực thi nghiêm ngặt bảo vệ thông tin định danh cá nhân ngay từ tầng thu thập.",
    )
    add_prose(
        doc,
        "Trên khía cạnh khai phá dữ liệu và trực quan hóa, hệ thống tích hợp đồng bộ năm trụ cột phân tích định lượng gồm phân cụm K-Means kết hợp kiểm "
        "định K = 2..8 và PCA 2D, chuỗi chuyển dịch cụm Markov và thời gian lưu trú Dwell Time, cảnh báo sớm bùng phát trước hai tuần bằng XGBoost "
        "(ROC-AUC = 0,925, PR-AUC = 0,270 trên tập kiểm thử Purged Time Split) kèm giải thích cục bộ TreeSHAP, khai phá 40 luật kết hợp Apriori trên dữ "
        "liệu bệnh nhân ẩn danh (Lift cao nhất đạt 2,96x) và phát hiện bất thường kép kết hợp Isolation Forest (1.130 tuần dị thường) với bộ dò ổ dịch "
        "trực tuyến trên Kafka (< 3 giây). Toàn bộ kết quả được trình diễn trực quan trên 4 cụm Dashboard Việt hóa của Apache Superset (17 Datasets, 28 "
        "biểu đồ khởi tạo tự động qua REST API) cùng Cổng Tương tác AI Streamlit cho phép mô phỏng kịch bản What-If trực tiếp trên mô hình thật.",
    )

    add_h2(doc, "9.2. Ý nghĩa thực tiễn")
    add_prose(
        doc,
        "Mô hình kiến trúc và quy trình khai phá của đề tài có tính tổng quát cao, không chỉ dừng lại ở dữ liệu COVID-19 mà có thể áp dụng trực tiếp cho "
        "công tác giám sát nhiều bệnh truyền nhiễm theo mùa khác như cúm mùa, sốt xuất huyết hay tay chân miệng. Việc kết hợp giữa kho dữ liệu chuẩn hóa, "
        "các mô hình dự báo giải thích được bằng TreeSHAP và khả năng mô phỏng kịch bản tương tác giúp thu hẹp khoảng cách giữa kết quả học máy với nhu "
        "cầu ra quyết định hàng ngày của cán bộ dịch tễ và quản lý bệnh viện.",
    )

    add_h2(doc, "9.3. Hướng nghiên cứu và mở rộng")
    add_prose(
        doc,
        "Trong giai đoạn phát triển tiếp theo, nền tảng có thể mở rộng theo ba hướng trọng tâm. Thứ nhất, tận dụng chuẩn giao tiếp S3 và hàng đợi phân "
        "tán Kafka sẵn có, tầng tính toán có thể chuyển dịch sang Apache Spark hoặc Apache Flink kết hợp định dạng bảng mở Apache Iceberg để xây dựng "
        "kiến trúc Lakehouse xử lý dữ liệu quy mô hàng trăm triệu bản ghi. Thứ hai, bài toán dự báo có thể bổ sung các mô hình chuỗi thời gian đa biến "
        "hoặc mạng học sâu theo không gian – thời gian (Spatio-Temporal Graph Neural Networks) nhằm dự báo định lượng chính xác số ca nhập viện và nhu cầu "
        "giường hồi sức tại từng địa phương. Thứ ba, luồng CDC có thể mở rộng kết nối đồng thời nhiều cơ sở dữ liệu bệnh viện tuyến tỉnh qua cụm Debezium "
        "đa connector và tích hợp kênh gửi cảnh báo tự động qua email hoặc tin nhắn tức thời cho trung tâm điều hành y tế.",
    )

    # ==========================================================================
    # TÀI LIỆU THAM KHẢO
    # ==========================================================================
    add_h1(doc, "TÀI LIỆU THAM KHẢO", page_break=True)
    refs = [
        "[1] Kimball, R., & Ross, M. (2013). The Data Warehouse Toolkit: The Definitive Guide to Dimensional Modeling (3rd ed.). Wiley.",
        "[2] Han, J., Kamber, M., & Pei, J. (2011). Data Mining: Concepts and Techniques (3rd ed.). Morgan Kaufmann.",
        "[3] Kleppmann, M. (2017). Designing Data-Intensive Applications. O'Reilly Media.",
        "[4] Chen, T., & Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, 785–794.",
        "[5] Lundberg, S. M., et al. (2020). From local explanations to global understanding with explainable AI for trees. Nature Machine Intelligence, 2(1), 56–67.",
        "[6] Liu, F. T., Ting, K. M., & Zhou, Z. H. (2008). Isolation Forest. Eighth IEEE International Conference on Data Mining (ICDM), 413–422.",
        "[7] Agrawal, R., & Srikant, R. (1994). Fast Algorithms for Mining Association Rules. Proceedings of the 20th VLDB Conference, 487–499.",
        "[8] Rousseeuw, P. J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. Journal of Computational and Applied Mathematics, 20, 53–65.",
        "[9] Mathieu, E., et al. (2021). A global database of COVID-19 vaccinations. Nature Human Behaviour, 5, 947–953. (Our World in Data: https://ourworldindata.org/coronavirus).",
        "[10] World Health Organization. Global Health Observatory & COVID-19 Dashboard. https://www.who.int/data/gho.",
        "[11] Apache Airflow, Apache Kafka, Debezium, Apache Superset, PostgreSQL 15 & Streamlit Official Documentation.",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(0.8)
        p.paragraph_format.first_line_indent = Cm(-0.8)
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_after = Pt(4.5)
        r = p.add_run(ref)
        set_font(r, size_pt=11.5, color=DARK)

    # ==========================================================================
    # PHỤ LỤC: HƯỚNG DẪN CÀI ĐẶT VÀ VẬN HÀNH DEMO
    # ==========================================================================
    add_h1(doc, "PHỤ LỤC: HƯỚNG DẪN TRIỂN KHAI VÀ VẬN HÀNH DEMO", page_break=True)
    add_prose(
        doc,
        "Để khởi chạy toàn bộ hệ thống trên máy tính cài đặt Docker Desktop (Windows WSL2 hoặc Linux/macOS), người vận hành thực thi lệnh "
        "docker compose up --build -d tại thư mục gốc của dự án và chờ các dịch vụ hoàn tất kiểm tra sức khỏe. Tiếp theo, truy cập giao diện quản trị "
        "Apache Airflow tại http://localhost:8081 (tài khoản admin / admin) để kích hoạt DAG health_data_pipeline nhằm tải dữ liệu vào MinIO, nạp kho dữ "
        "liệu PostgreSQL và huấn luyện đồng bộ cả năm mô hình khai phá dữ liệu. Sau khi DAG hoàn tất, chạy kịch bản python scripts/init_superset_dashboards.py "
        "để tự động khởi tạo 17 Datasets và 28 biểu đồ Việt hóa cho bốn cụm bảng điều khiển trên Apache Superset tại http://localhost:8089.",
    )
    add_prose(
        doc,
        "Để trình diễn trực tiếp năng lực đồng bộ thời gian thực và phát hiện ổ dịch dưới 3 giây, người trình bày mở song song Cụm Dashboard 4 trên "
        "Superset và Cổng Tương tác AI tại http://localhost:8501, sau đó chạy kịch bản PowerShell scripts/demo_realtime_outbreak.ps1 để chèn cụm ca dương "
        "tính mới vào cơ sở dữ liệu MySQL OLTP. Ngay lập tức, hai thẻ KPI bệnh nhân và mũi tiêm cập nhật số liệu mới, bảng cảnh báo ổ dịch Kafka ghi nhận "
        "chỉ số Z-Score tương ứng và biểu ngữ cảnh báo đỏ bật sáng trên đầu Cổng AI. Từ đây, người trình bày có thể kéo trực tiếp các thanh trượt mô phỏng "
        "What-If tại Tab 1, tra cứu luật Apriori tại Tab 2 và chạy dự phóng chuỗi Markov P^k tại Tab 3.",
    )

    doc.save(str(doc_path))
    print(f"[+] ĐÃ BIÊN SOẠN LẠI HOÀN CHỈNH: {doc_path} ({doc_path.stat().st_size:,} bytes)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--doc", type=Path, default=DOC_PATH)
    parser.add_argument("--shots-dir", type=Path, default=Path("/shots"))
    parser.add_argument("--orig-media-dir", type=Path, default=Path("/orig_media"))
    args = parser.parse_args()
    build_report(args.doc, args.shots_dir, args.orig_media_dir)


if __name__ == "__main__":
    main()
