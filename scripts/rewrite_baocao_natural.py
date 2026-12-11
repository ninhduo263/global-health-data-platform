# -*- coding: utf-8 -*-
"""
Biên soạn hoàn chỉnh báo cáo baocao/baocao-datamining.docx chuẩn học thuật PTIT:
  - Giữ nguyên trang bìa gốc PTIT (khung viền, logo, học phần, GVHD, 3 thành viên nhóm KNH).
  - Không có Header đầu trang và không có đường kẻ ngang dưới tiêu đề Phần / Chương.
  - Bổ sung đầy đủ 4 danh mục đầu báo cáo:
      1. MỤC LỤC (Native Word TOC field tự động cập nhật số trang + danh mục dự phòng rõ ràng)
      2. DANH MỤC BẢNG BIỂU (Native Word TOC \\c "Bảng" + SEQ Bảng trên mọi tiêu đề bảng)
      3. DANH MỤC HÌNH ẢNH (Native Word TOC \\c "Hình" + SEQ Hình trên mọi chú thích hình)
      4. DANH MỤC TỪ VIẾT TẮT
  - Chuẩn hóa 100% công thức toán học bằng Office Math Markup Language (OMML <m:oMath>)
    hiển thị chuẩn Cambria Math với phân số, tổng sigma, căn bậc hai, chỉ số trên/dưới
    và đánh số phương trình căn phải (6.1) .. (6.10).
  - Mở rộng nội dung chuyên sâu, viết hoàn toàn theo văn xuôi học thuật tự nhiên, ít code,
    đi sâu bản chất bài toán, thuật toán và kết quả thực nghiệm kèm 15 hình vẽ & ảnh chụp
    thực tế độ phân giải cao (Retina) của 4 Cụm Dashboard Superset & 4 Tab Cổng AI.
"""

import argparse
from pathlib import Path
from xml.sax.saxutils import escape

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
MUTED = RGBColor(0x47, 0x55, 0x69)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

MATH_NS = 'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


# ==============================================================================
# BỘ DỰNG CÔNG THỨC TOÁN HỌC NATIVE WORD (OMML — CAMBRIA MATH)
# ==============================================================================
def m_r(text: str, italic: bool = True, bold: bool = False) -> str:
    """Math run chuẩn Cambria Math."""
    nor = "" if italic else "<m:nor/>"
    sty = "<m:sty m:val='b'/>" if bold else ("<m:sty m:val='p'/>" if not italic else "")
    rpr = f"<m:rPr>{nor}{sty}</m:rPr>" if (nor or sty) else ""
    wrpr = '<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/><w:sz w:val="24"/></w:rPr>'
    return f"<m:r>{rpr}{wrpr}<m:t xml:space=\"preserve\">{escape(text)}</m:t></m:r>"


def m_op(text: str) -> str:
    return m_r(text, italic=False)


def m_f(num: str, den: str) -> str:
    return f"<m:f><m:num>{num}</m:num><m:den>{den}</m:den></m:f>"


def m_sub(base: str, sub: str) -> str:
    return f"<m:sSub><m:e>{base}</m:e><m:sub>{sub}</m:sub></m:sSub>"


def m_sup(base: str, sup: str) -> str:
    return f"<m:sSup><m:e>{base}</m:e><m:sup>{sup}</m:sup></m:sSup>"


def m_rad(expr: str) -> str:
    return f'<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>{expr}</m:e></m:rad>'


def m_sum(sub: str, sup: str, expr: str) -> str:
    return (
        '<m:nary><m:naryPr><m:chr m:val="∑"/><m:limLoc m:val="undOvr"/></m:naryPr>'
        f"<m:sub>{sub}</m:sub><m:sup>{sup}</m:sup><m:e>{expr}</m:e></m:nary>"
    )


def m_d(expr: str, beg: str = "(", end: str = ")") -> str:
    return f'<m:d><m:dPr><m:begChr m:val="{escape(beg)}"/><m:endChr m:val="{escape(end)}"/></m:dPr><m:e>{expr}</m:e></m:d>'


def add_omml_equation(doc: Document, omath_inner: str, eq_number: str, note: str = "") -> None:
    """Chèn phương trình toán học OMML căn giữa kèm số phương trình căn phải trong bảng không viền."""
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl._tbl.tblPr.append(
        parse_xml(
            f"""
            <w:tblBorders {nsdecls("w")}>
                <w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>
                <w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>
            </w:tblBorders>
            """
        )
    )
    c_eq = tbl.cell(0, 0)
    c_num = tbl.cell(0, 1)
    c_eq.width = Cm(14.3)
    c_num.width = Cm(2.0)
    c_eq.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c_num.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    set_cell_margins(c_eq, top=60, bottom=60, left=40, right=40)
    set_cell_margins(c_num, top=60, bottom=60, left=20, right=20)

    p_eq = c_eq.paragraphs[0]
    p_eq.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_eq.paragraph_format.space_before = Pt(2)
    p_eq.paragraph_format.space_after = Pt(2)
    omath_el = parse_xml(f"<m:oMath {MATH_NS}>{omath_inner}</m:oMath>")
    p_eq._p.append(omath_el)

    p_num = c_num.paragraphs[0]
    p_num.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_num.paragraph_format.space_after = Pt(0)
    rn = p_num.add_run(f"({eq_number})")
    set_font(rn, size_pt=11.5, color=DARK)

    if note:
        add_prose(doc, note, first_line_indent_cm=0.0, space_after_pt=6.0)
    else:
        sp = doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(3)


# ==============================================================================
# HÀM TIỆN ÍCH ĐỊNH DẠNG CHUẨN BÁO CÁO PTIT
# ==============================================================================
def set_font(run, size_pt=12.5, bold=False, italic=False, color=DARK, name="Times New Roman"):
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


def add_seq_field(paragraph, label: str, fallback_num: str, size_pt=11.0, bold=True, italic=True, color=DARK):
    """Chèn trường SEQ chuẩn Word (SEQ Bảng / SEQ Hình) để Word tự tạo Danh mục Bảng biểu & Hình ảnh."""
    r1 = paragraph.add_run(f"{label} ")
    set_font(r1, size_pt=size_pt, bold=bold, italic=italic, color=color)
    r_fld = paragraph.add_run()
    set_font(r_fld, size_pt=size_pt, bold=bold, italic=italic, color=color)
    r_fld._r.extend(
        [
            parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w")),
            parse_xml(r'<w:instrText %s xml:space="preserve"> SEQ %s \* ARABIC </w:instrText>' % (nsdecls("w"), label)),
            parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w")),
        ]
    )
    r_val = paragraph.add_run(fallback_num)
    set_font(r_val, size_pt=size_pt, bold=bold, italic=italic, color=color)
    r_end = paragraph.add_run()
    r_end._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w")))


def add_toc_like_field(doc: Document, title: str, field_instr: str, placeholder_hint: str, page_break_before: bool = True):
    pt = doc.add_paragraph()
    pt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pt.paragraph_format.page_break_before = page_break_before
    pt.paragraph_format.space_before = Pt(4)
    pt.paragraph_format.space_after = Pt(10)
    r = pt.add_run(title)
    set_font(r, size_pt=14.5, bold=True, color=NAVY)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run()
    run._r.extend(
        [
            parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w")),
            parse_xml(r'<w:instrText %s xml:space="preserve"> %s </w:instrText>' % (nsdecls("w"), field_instr)),
            parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w")),
        ]
    )
    rh = p.add_run(placeholder_hint)
    set_font(rh, size_pt=11.0, italic=True, color=MUTED)
    re_ = p.add_run()
    re_._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w")))


def shade_cell(cell, hex_color: str):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))


def set_cell_margins(cell, top=75, bottom=75, left=95, right=95):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_h1(doc: Document, title: str, page_break: bool = True):
    p = doc.add_paragraph(style="Heading 1")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.page_break_before = page_break
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.keep_with_next = True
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
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Cm(first_line_indent_cm)
    p.paragraph_format.line_spacing = 1.32
    p.paragraph_format.space_after = Pt(space_after_pt)
    r = p.add_run(text)
    set_font(r, size_pt=12.5, color=DARK)
    return p


FIG_COUNTER = 0
TBL_COUNTER = 0


def add_figure(doc: Document, img_path: Path, caption_body: str, width_cm: float = 15.8):
    global FIG_COUNTER
    if not img_path.exists():
        return
    FIG_COUNTER += 1
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(9)
    add_seq_field(p_cap, "Hình", str(FIG_COUNTER), size_pt=11.0, bold=True, italic=True, color=MUTED)
    rc = p_cap.add_run(f". {caption_body}")
    set_font(rc, size_pt=11.0, italic=True, color=MUTED)


def add_table(doc: Document, caption_body: str, headers: list[str], rows: list[list[str]], widths_cm: list[float]):
    global TBL_COUNTER
    TBL_COUNTER += 1
    pt = doc.add_paragraph()
    pt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pt.paragraph_format.space_before = Pt(7)
    pt.paragraph_format.space_after = Pt(4)
    pt.paragraph_format.keep_with_next = True
    add_seq_field(pt, "Bảng", str(TBL_COUNTER), size_pt=11.5, bold=True, italic=True, color=DARK)
    rt = pt.add_run(f". {caption_body}")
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
        set_cell_margins(cell, top=82, bottom=82, left=90, right=90)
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
            set_cell_margins(cell, top=68, bottom=68, left=90, right=90)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            cell.width = Cm(widths_cm[c_idx])
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.18
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            set_font(r, size_pt=10.2, bold=(c_idx == 0), color=DARK)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(2)
    r_sp = sp.add_run("")
    set_font(r_sp, size_pt=2.0)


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
    """Giữ nguyên trang bìa PTIT kết thúc đúng tại đoạn có sectPr ('HÀ NỘI, THÁNG 10/2026'),
    xóa sạch mọi đoạn page-break thừa phía sau để không bao giờ phát sinh trang trắng."""
    body = doc.element.body
    children = list(body)
    cut_idx = None
    for idx, el in enumerate(children):
        if el.tag == qn("w:p") and el.find(f".//{qn('w:sectPr')}") is not None:
            cut_idx = idx + 1
            break
    if cut_idx is None:
        for idx, el in enumerate(children):
            if el.tag == qn("w:p"):
                txt = "".join(t.text or "" for t in el.findall(f".//{qn('w:t')}")).strip().upper()
                if txt == "MỤC LỤC":
                    cut_idx = idx
                    break
    if cut_idx is None:
        raise RuntimeError("Không tìm thấy điểm kết thúc trang bìa gốc PTIT.")
    for el in children[cut_idx:]:
        if el.tag == qn("w:sectPr"):
            continue
        body.remove(el)


def build_report(doc_path: Path, shots_dir: Path, orig_media_dir: Path):
    global FIG_COUNTER, TBL_COUNTER
    FIG_COUNTER = 0
    TBL_COUNTER = 0

    doc = Document(str(doc_path))
    clear_headers_and_heading_lines(doc)
    truncate_body_from_toc(doc)

    # Bật tự động cập nhật toàn bộ trường TOC / Bảng / Hình khi mở bằng Word
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        settings.append(parse_xml(f'<w:updateFields {nsdecls("w")} w:val="true"/>'))

    # ==========================================================================
    # CÁC DANH MỤC ĐẦU BÁO CÁO (MỤC LỤC, BẢNG BIỂU, HÌNH ẢNH, TỪ VIẾT TẮT)
    # ==========================================================================
    # MỤC LỤC nằm ngay sau section break của trang bìa nên KHÔNG chèn page_break_before
    add_toc_like_field(
        doc,
        "MỤC LỤC",
        'TOC \\o "1-2" \\h \\z \\u',
        "(Nhấn chuột phải → Update Field hoặc chọn Yes khi mở trong Microsoft Word để tự động cập nhật số trang Mục lục.)",
        page_break_before=False,
    )
    add_toc_like_field(
        doc,
        "DANH MỤC BẢNG BIỂU",
        'TOC \\h \\z \\c "Bảng"',
        "(Nhấn chuột phải → Update Field hoặc chọn Yes khi mở trong Microsoft Word để tự động cập nhật số trang Danh mục Bảng biểu.)",
        page_break_before=True,
    )
    add_toc_like_field(
        doc,
        "DANH MỤC HÌNH ẢNH",
        'TOC \\h \\z \\c "Hình"',
        "(Nhấn chuột phải → Update Field hoặc chọn Yes khi mở trong Microsoft Word để tự động cập nhật số trang Danh mục Hình ảnh.)",
        page_break_before=True,
    )

    p_abbr = doc.add_paragraph()
    p_abbr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_abbr.paragraph_format.page_break_before = True
    p_abbr.paragraph_format.space_before = Pt(4)
    p_abbr.paragraph_format.space_after = Pt(8)
    ra = p_abbr.add_run("DANH MỤC CÁC TỪ VIẾT TẮT")
    set_font(ra, size_pt=14.5, bold=True, color=NAVY)

    # Bảng từ viết tắt (không đánh số SEQ Bảng vì thuộc phần danh mục đầu bài)
    abbr_rows = [
        ["API", "Application Programming Interface", "Giao diện lập trình ứng dụng"],
        ["BI", "Business Intelligence", "Hệ thống thông tin thông minh và trực quan hóa"],
        ["CDC", "Change Data Capture", "Cơ chế bắt biến động dữ liệu theo thời gian thực"],
        ["CFR", "Case Fatality Rate", "Tỷ lệ tử vong trên tổng số ca mắc"],
        ["DAG", "Directed Acyclic Graph", "Đồ thị có hướng không chu trình (luồng tác vụ Airflow)"],
        ["DWH", "Data Warehouse", "Kho dữ liệu phân tích tập trung"],
        ["ETL / ELT", "Extract – Transform – Load", "Quy trình trích xuất, biến đổi và nạp dữ liệu"],
        ["IF", "Isolation Forest", "Thuật toán rừng cô lập phát hiện bất thường đa chiều"],
        ["MVCC", "Multi-Version Concurrency Control", "Cơ chế kiểm soát đồng thời đa phiên bản của PostgreSQL"],
        ["OLAP / OLTP", "Online Analytical / Transactional Processing", "Xử lý phân tích trực tuyến / Xử lý giao dịch trực tuyến"],
        ["OWID", "Our World in Data", "Kho dữ liệu mở dịch tễ toàn cầu"],
        ["PCA", "Principal Component Analysis", "Phân tích thành phần chính giảm chiều dữ liệu"],
        ["PII / PHI", "Personally Identifiable / Protected Health Info", "Thông tin định danh cá nhân / Thông tin sức khỏe nhạy cảm"],
        ["PR-AUC / ROC-AUC", "Area Under PR / ROC Curve", "Diện tích dưới đường cong Precision–Recall / ROC"],
        ["SHAP", "SHapley Additive exPlanations", "Phương pháp giải thích đóng góp đặc trưng cục bộ theo lý thuyết trò chơi"],
        ["WHO", "World Health Organization", "Tổ chức Y tế Thế giới"],
        ["XGBoost", "eXtreme Gradient Boosting", "Thuật toán cây quyết định tăng cường độ dốc"],
    ]
    tbl_ab = doc.add_table(rows=len(abbr_rows) + 1, cols=3)
    tbl_ab.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_ab._tbl.tblPr.append(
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
    tbl_ab.rows[0]._tr.get_or_add_trPr().append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for idx_h, (htxt, wcm) in enumerate(zip(["Ký hiệu", "Thuật ngữ tiếng Anh", "Diễn giải tiếng Việt"], [2.8, 6.5, 7.0])):
        c = tbl_ab.rows[0].cells[idx_h]
        shade_cell(c, "1E3A8A")
        set_cell_margins(c, top=75, bottom=75, left=90, right=90)
        c.width = Cm(wcm)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(htxt)
        set_font(r, size_pt=10.5, bold=True, color=WHITE)
    for r_i, rv in enumerate(abbr_rows):
        bg = "F8FAFC" if r_i % 2 == 1 else "FFFFFF"
        tbl_ab.rows[r_i + 1]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        for c_i, (val, wcm) in enumerate(zip(rv, [2.8, 6.5, 7.0])):
            c = tbl_ab.rows[r_i + 1].cells[c_i]
            shade_cell(c, bg)
            set_cell_margins(c, top=60, bottom=60, left=90, right=90)
            c.width = Cm(wcm)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            set_font(r, size_pt=10.0, bold=(c_i == 0), color=DARK)

    # ==========================================================================
    # PHẦN MỞ ĐẦU
    # ==========================================================================
    add_h1(doc, "PHẦN MỞ ĐẦU", page_break=True)

    add_h2(doc, "0.1. Bối cảnh và tính cấp thiết của đề tài")
    add_prose(
        doc,
        "Trong công tác giám sát và phòng chống dịch bệnh truyền nhiễm, đặc biệt qua những bài học thực tiễn từ đại dịch COVID-19 giai đoạn 2020–2024, "
        "khả năng thu thập dữ liệu kịp thời, hợp nhất đa nguồn và phát hiện sớm nguy cơ bùng phát có ý nghĩa sống còn đối với việc điều phối nguồn lực y "
        "tế. Thực tế vận hành cho thấy dữ liệu dịch tễ luôn tồn tại phân mảnh trên nhiều hệ thống có bản chất hoàn toàn khác biệt. Một mặt, số liệu thống "
        "kê cấp quốc gia về ca mắc mới, tử vong, xét nghiệm và tiến độ tiêm chủng từ các tổ chức quốc tế như Our World in Data (OWID) hay Tổ chức Y tế "
        "Thế giới (WHO) được phát hành theo lô định kỳ dưới dạng tệp CSV hoặc giao diện REST API. Mặt khác, hồ sơ khai báo y tế, tiền sử bệnh nền và lịch "
        "sử tiêm chủng của từng cá thể tại các cơ sở y tế nội bộ lại phát sinh liên tục từng giây trong các cơ sở dữ liệu giao dịch quan hệ (OLTP).",
    )
    add_prose(
        doc,
        "Sự tách rời giữa các nguồn dữ liệu vĩ mô toàn cầu và dữ liệu vận hành nội địa tạo thành những ốc đảo thông tin khiến nhà quản lý khó nắm bắt bức "
        "tranh tổng thể lẫn diễn biến đột biến tại địa phương. Hơn nữa, nếu chỉ dừng lại ở các bảng đếm số liệu thô, hệ thống không thể tự động phân tầng "
        "mức độ nguy hiểm giữa các quốc gia có quy mô dân số chênh lệch lớn, không dự báo được nguy cơ bùng phát trước vài tuần và cũng không chỉ ra được "
        "những tổ hợp bệnh nền – trạng thái tiêm chủng dễ tổn thương nhất. Chính vì vậy, việc thiết kế và triển khai một nền tảng dữ liệu đa nguồn kết hợp "
        "xử lý theo lô (Batch ETL) với đồng bộ thời gian thực dựa trên nhật ký giao dịch (Log-based CDC), tích hợp đồng bộ nhiều mô hình khai phá dữ liệu "
        "và công cụ trực quan hóa tương tác là bài toán mang tính cấp thiết cao cả về học thuật lẫn ứng dụng thực tiễn.",
    )

    add_h2(doc, "0.2. Mục tiêu và phạm vi nghiên cứu")
    add_prose(
        doc,
        "Về khía cạnh kỹ thuật kho dữ liệu, đề tài đặt mục tiêu xây dựng hoàn chỉnh một nền tảng dữ liệu đa nguồn đóng gói gọn nhẹ bằng Docker Compose "
        "gồm 11 dịch vụ vận hành ổn định trên môi trường máy tính cá nhân. Hệ thống thu thập dữ liệu lịch sử toàn cầu từ OWID với 393.903 bản ghi ngày "
        "của hơn 200 quốc gia và vùng lãnh thổ (từ 01/01/2020 đến 14/08/2024) cùng bộ dữ liệu đối chiếu từ WHO với 21.870 bản ghi của 15 quốc gia trọng "
        "điểm (giai đoạn 2020–2023) vào vùng hạ cánh dữ liệu thô bất biến trên MinIO S3, trước khi làm sạch và nạp vào kho dữ liệu PostgreSQL 15 tổ chức "
        "theo lược đồ Bông tuyết (Snowflake Schema). Song song với nhánh xử lý theo lô, hệ thống triển khai cơ sở dữ liệu giao dịch MySQL 8.0 bật nhật ký "
        "nhị phân chế độ ROW để mô phỏng hoạt động tiếp nhận bệnh nhân và tiêm chủng nội bộ tại Việt Nam (1.520 hồ sơ bệnh nhân và 2.910 mũi tiêm), đồng "
        "bộ tức thời sang kho dữ liệu qua Debezium và Apache Kafka kèm cơ chế ẩn danh hóa hoàn toàn thông tin định danh cá nhân ngay trên đường truyền.",
    )
    add_prose(
        doc,
        "Về khía cạnh khai phá dữ liệu và hỗ trợ ra quyết định, đề tài triển khai khép kín năm nhóm bài toán bổ trợ lẫn nhau trên cùng một kho dữ liệu "
        "chuẩn hóa. Thứ nhất là phân cụm không giám sát K-Means kết hợp kiểm định định lượng dải số cụm K = 2..8, tự động sinh nhãn tiếng Việt chống tráo "
        "cụm và chiếu giảm chiều PCA hai chiều. Thứ hai là khai phá chuỗi chuyển dịch cụm bằng mô hình Markov bậc nhất và thống kê thời gian lưu trú liên "
        "tục (Dwell Time). Thứ ba là bài toán phân lớp có giám sát dự báo sớm nguy cơ bùng phát dịch trước hai tuần bằng thuật toán XGBoost có khoảng trống "
        "chống rò rỉ dữ liệu thời gian (Purged Time Split) và giải thích cục bộ TreeSHAP cho từng quốc gia. Thứ tư là khai phá luật kết hợp Apriori trên "
        "hồ sơ bệnh nhân ẩn danh và lịch sử mũi tiêm nhằm nhận diện các tổ hợp bệnh nền nhạy cảm. Thứ năm là cơ chế phát hiện bất thường kép kết hợp rừng "
        "cô lập Isolation Forest trên dữ liệu lịch sử toàn cầu với bộ dò ổ dịch trực tuyến trên dòng sự kiện Kafka có độ trễ dưới ba giây. Toàn bộ tri thức "
        "khai phá được trình diễn qua bốn cụm bảng điều khiển Việt hóa trên Apache Superset và cổng web tương tác mô phỏng kịch bản What-If xây dựng trên "
        "Streamlit.",
    )

    add_h2(doc, "0.3. Phương pháp nghiên cứu và bố cục báo cáo")
    add_prose(
        doc,
        "Đề tài được thực hiện theo quy trình kỹ nghệ dữ liệu gắn liền với thực nghiệm định lượng. Sau khi khảo sát bản chất từng nguồn dữ liệu và đặc thù "
        "dịch tễ học, nhóm thiết kế kiến trúc phân tầng, xây dựng toàn bộ hạ tầng container, lập trình các tác vụ điều phối Airflow, tiến trình tiêu thụ "
        "CDC và năm mô-đun học máy bằng Python. Mọi kết quả đều được kiểm chứng bằng hệ thống thước đo khách quan như Silhouette, Davies–Bouldin, ROC-AUC, "
        "PR-AUC, F1-Score, Lift, Conviction, độ trễ đồng bộ thực tế cùng bộ 28 kịch bản kiểm thử đơn vị tự động. Báo cáo được bố cục thành chín chương nối "
        "tiếp nhau từ cơ sở lý thuyết (Chương 1), thiết kế kiến trúc tổng thể và hạ tầng Docker (Chương 2), thu thập và bảo mật dữ liệu đa nguồn (Chương 3), "
        "mô hình hóa kho dữ liệu Snowflake (Chương 4), đường ống Batch ETL và Streaming CDC cùng cơ chế chống xung đột (Chương 5), phân tích chuyên sâu năm "
        "mô hình khai phá dữ liệu (Chương 6), trực quan hóa thực tế trên Apache Superset và Cổng tương tác AI (Chương 7), kiểm thử đánh giá hiệu năng "
        "(Chương 8) và tổng kết cùng định hướng phát triển ở Chương 9.",
    )

    # ==========================================================================
    # CHƯƠNG 1: CƠ SỞ LÝ THUYẾT VÀ CÔNG NGHỆ NỀN TẢNG
    # ==========================================================================
    add_h1(doc, "CHƯƠNG 1: CƠ SỞ LÝ THUYẾT VÀ CÔNG NGHỆ NỀN TẢNG", page_break=True)

    add_h2(doc, "1.1. Kiến trúc nền tảng dữ liệu lai Batch và Streaming")
    add_prose(
        doc,
        "Một nền tảng dữ liệu hiện đại không vận hành như một cơ sở dữ liệu đơn khối mà được tổ chức thành nhiều tầng tách biệt về trách nhiệm, bao gồm "
        "tầng thu thập, tầng lưu trữ dữ liệu thô (Data Lake), tầng kho dữ liệu phân tích (Data Warehouse), tầng xử lý khai phá và tầng phục vụ người dùng "
        "cuối. Khi bài toán thực tế đòi hỏi vừa phân tích chuỗi lịch sử dài nhiều năm vừa phản ứng tức thời trước các sự kiện mới phát sinh, kiến trúc lai "
        "(Hybrid Batch + Streaming Architecture) trở thành lựa chọn tối ưu. Trong mô hình này, nhánh xử lý theo lô (Batch) khai thác hiệu năng cao của các "
        "phép gom nhóm và huấn luyện mô hình học máy trên toàn bộ dữ liệu lịch sử, trong khi nhánh luồng (Streaming) bảo đảm độ trễ tính bằng giây cho dữ "
        "liệu nghiệp vụ đang biến động.",
    )
    add_prose(
        doc,
        "Giữa hai phương pháp tích hợp truyền thống là ETL (Extract – Transform – Load) và ELT (Extract – Load – Transform), hệ thống kết hợp ưu điểm của "
        "cả hai hướng tiếp cận. Dữ liệu từ nguồn ngoài trước hết được nạp nguyên trạng và bất biến vào vùng hạ cánh Data Lake (Landing Zone) theo tinh thần "
        "schema-on-read của ELT, phân vùng theo từng ngày chạy. Nhờ có lớp dữ liệu thô bất biến này, mọi thay đổi về quy tắc làm sạch hay bổ sung đặc trưng "
        "mới đều có thể chạy lại trực tiếp từ MinIO S3 trong mạng nội bộ mà không cần tải lại từ Internet và không lo mất mát lịch sử khi nguồn công khai "
        "thay đổi định dạng. Tiếp đó, bước làm sạch và chuẩn hóa vào kho dữ liệu quan hệ diễn ra theo cơ chế ETL được điều phối bởi Apache Airflow.",
    )

    add_h2(doc, "1.2. Kho dữ liệu mô hình hóa chiều Snowflake và tầng ngữ nghĩa")
    add_prose(
        doc,
        "Theo phương pháp mô hình hóa chiều của Ralph Kimball, kho dữ liệu phân tích OLAP được tổ chức xung quanh các bảng sự kiện (Fact Table) lưu trữ "
        "các đại lượng định lượng đo lường được tại một mức chi tiết thống nhất gọi là độ mịn (grain), bao quanh bởi các bảng chiều (Dimension Table) chứa "
        "các thuộc tính ngữ cảnh dùng để lọc, phân nhóm và gắn nhãn. Việc xác định chính xác độ mịn là quyết định quan trọng nhất trong thiết kế kho dữ "
        "liệu vì nó quy định mọi câu hỏi phân tích có thể trả lời mà không gây sai lệch tổng hợp. Trong đề tài, hai bảng sự kiện chính có hai mức độ mịn "
        "rõ ràng: một quốc gia – một ngày đối với bảng dịch tễ toàn cầu và từng mũi tiêm cụ thể đối với bảng tiêm chủng nội bộ.",
    )
    add_prose(
        doc,
        "So với lược đồ Hình sao (Star Schema) để toàn bộ thuộc tính địa lý phi chuẩn hóa trong một bảng duy nhất, lược đồ Bông tuyết (Snowflake Schema) "
        "tách phân cấp địa lý thành hai bảng chuẩn hóa là khu vực/châu lục và quốc gia. Cách tổ chức này loại bỏ tình trạng lặp lại hàng trăm lần chuỗi "
        "tên châu lục hay mã vùng WHO, ngăn ngừa dị thường cập nhật khi danh mục khu vực thay đổi. Nhằm khắc phục nhược điểm phải viết nhiều phép nối bảng "
        "của lược đồ Bông tuyết, kho dữ liệu bổ sung tầng ngữ nghĩa (Semantic Layer) thông qua các khung nhìn SQL định nghĩa sẵn phép nối và nhãn phân loại "
        "tiếng Việt, kết hợp đánh chỉ mục B-Tree trên toàn bộ khóa ngoại để bảo đảm thời gian phản hồi nhanh cho các truy vấn BI.",
    )

    add_h2(doc, "1.3. Cơ chế Log-based CDC và nền tảng truyền sự kiện Apache Kafka")
    add_prose(
        doc,
        "Change Data Capture (CDC) là tập hợp các kỹ thuật phát hiện và truyền tải mọi biến động dữ liệu phát sinh trên cơ sở dữ liệu giao dịch sang hệ "
        "thống đích. So với phương pháp truy vấn quét bảng định kỳ (Polling dựa trên cột thời gian cập nhật) vốn làm tăng tải cho máy chủ OLTP và hoàn "
        "toàn bỏ sót các thao tác xóa bản ghi, cũng như phương pháp dùng Trigger làm chậm giao dịch gốc, kỹ thuật Log-based CDC đọc trực tiếp tệp nhật ký "
        "nhị phân (MySQL Binlog ở chế độ ROW và ảnh đầy đủ FULL). Debezium hoạt động như một bản sao đọc log độc lập, đóng gói từng thay đổi ở mức từng "
        "dòng thành thông điệp JSON chứa ảnh trước, ảnh sau và mã thao tác rồi gửi lên các chủ đề của Apache Kafka.",
    )
    add_prose(
        doc,
        "Apache Kafka cung cấp hạ tầng hàng đợi sự kiện phân tán có khả năng chịu tải cao, tách rời hoàn toàn tốc độ ghi của hệ thống bệnh viện khỏi tốc "
        "độ xử lý của kho dữ liệu. Trong Kafka, thứ tự thông điệp chỉ được bảo đảm bên trong từng phân vùng của cùng một chủ đề, đồng thời mặc định cung "
        "cấp ngữ nghĩa chuyển phát ít nhất một lần (at-least-once). Vì lý do đó, thiết kế tiến trình tiêu thụ cần đồng thời bảo đảm ba thuộc tính: tắt tự "
        "động lưu vị trí đọc để chỉ xác nhận offset sau khi giao dịch PostgreSQL thành công, sử dụng câu lệnh ghi đè lũy đẳng (UPSERT) để xử lý trùng lặp "
        "an toàn, và cơ chế giữ chỗ chiều (Placeholder) khi sự kiện từ hai chủ đề khác nhau đến lệch thứ tự.",
    )

    add_h2(doc, "1.4. Nền tảng toán học các kỹ thuật khai phá dữ liệu ứng dụng")
    add_prose(
        doc,
        "Để khai phá trọn vẹn cả dữ liệu dịch tễ vĩ mô lẫn dữ liệu cá thể bệnh nhân, đề tài vận dụng năm họ thuật toán kinh điển. Với bài toán phân cụm "
        "không giám sát, thuật toán K-Means (cài đặt Lloyd với khởi tạo tâm thông minh k-means++) phân hoạch tập dữ liệu thành K cụm bằng cách lặp lại hai "
        "bước gán điểm về tâm gần nhất theo khoảng cách Euclidean và cập nhật tâm bằng trung bình cộng nội cụm cho đến khi hàm mục tiêu tổng phương sai nội "
        "cụm hội tụ. Kết hợp với K-Means là phép phân tích thành phần chính (PCA) xác định các vector riêng ứng với giá trị riêng lớn nhất của ma trận hiệp "
        "phương sai nhằm chiếu không gian đặc trưng chuẩn hóa xuống mặt phẳng hai chiều giữ lại lượng thông tin phương sai cao nhất.",
    )
    add_prose(
        doc,
        "Trên chuỗi trạng thái rời rạc thu được từ K-Means, lý thuyết chuỗi Markov bậc nhất giả định xác suất trạng thái ở tuần kế tiếp chỉ phụ thuộc vào "
        "trạng thái tại tuần hiện tại. Theo phương trình Chapman–Kolmogorov, phân phối xác suất trạng thái sau k bước thời gian được xác định trực tiếp "
        "bằng phép nhân vector phân phối ban đầu với lũy thừa bậc k của ma trận chuyển trạng thái P. Ở nhánh học có giám sát, thuật toán XGBoost xây dựng "
        "mô hình cộng tính gồm nhiều cây quyết định hồi quy sao cho mỗi cây mới tối thiểu hóa khai triển Taylor bậc hai của hàm mất mát có điều chuẩn L1/L2, "
        "vượt trội trên dữ liệu dạng bảng phi tuyến. Để giải thích minh bạch từng dự báo riêng lẻ, thuật toán TreeSHAP tính chính xác giá trị Shapley cộng "
        "tính trong thời gian đa thức dựa trên cấu trúc cây, phân rã tổng điểm log-odds thành đóng góp dương hoặc âm của từng đặc trưng.",
    )
    add_prose(
        doc,
        "Đối với dữ liệu giao dịch bệnh nhân rời rạc, thuật toán Apriori dựa trên tính chất đóng hướng xuống (mọi tập con của một tập phổ biến đều phải là "
        "tập phổ biến) để cắt tỉa hiệu quả không gian tìm kiếm trước khi sinh luật kết hợp và sàng lọc bằng độ nâng Lift cùng độ thuyết phục Conviction. "
        "Cuối cùng, thuật toán phát hiện dị thường không giám sát Isolation Forest khai thác tính chất hình học rằng các điểm bất thường vừa hiếm gặp vừa "
        "nằm cách biệt nên chỉ cần số bước phân hoạch ngẫu nhiên rất ít để tách cô lập khỏi phần còn lại của tập dữ liệu, tránh được nhược điểm bùng nổ "
        "tính khoảng cách của các phương pháp dựa trên mật độ truyền thống.",
    )

    # ==========================================================================
    # CHƯƠNG 2: THIẾT KẾ KIẾN TRÚC TỔNG THỂ VÀ TRIỂN KHAI HẠ TẦNG
    # ==========================================================================
    add_h1(doc, "CHƯƠNG 2: THIẾT KẾ KIẾN TRÚC TỔNG THỂ VÀ TRIỂN KHAI HẠ TẦNG", page_break=True)

    add_h2(doc, "2.1. Kiến trúc tổng thể năm tầng tích hợp Batch ETL và Streaming CDC")
    add_prose(
        doc,
        "Kiến trúc tổng thể của hệ thống được phân chia thành năm tầng chức năng rõ ràng, kết nối với nhau qua các giao thức tiêu chuẩn như HTTP, S3 API, "
        "Kafka Binary Protocol và PostgreSQL Wire Protocol. Ở tầng đầu tiên, hệ thống tiếp nhận ba nguồn dữ liệu khác bản chất: dữ liệu dịch tễ toàn cầu "
        "OWID dạng CSV, dữ liệu đối chiếu từ WHO và cơ sở dữ liệu giao dịch nội bộ MySQL 8.0 lưu trữ bệnh nhân cùng lịch sử tiêm chủng. Tầng thu thập và "
        "điều phối thứ hai tách làm hai đường ống chạy song song: đường ống Batch do Apache Airflow 2.9.3 điều phối đưa dữ liệu thô vào MinIO S3 trước khi "
        "làm sạch nạp vào kho dữ liệu, còn đường ống Streaming CDC sử dụng Debezium Connect 2.5 đọc trực tiếp Binlog MySQL, đẩy sự kiện qua Apache Kafka "
        "tới bộ tiêu thụ Python CDC Consumer để vừa ẩn danh thông tin cá nhân vừa dò ổ dịch thời gian thực.",
    )
    add_prose(
        doc,
        "Ở tầng thứ ba, toàn bộ dữ liệu đã chuẩn hóa được hợp nhất tại PostgreSQL 15 với lược đồ Bông tuyết gồm các bảng chiều, bảng sự kiện cốt lõi, "
        "bảng lưu kết quả học máy và tầng ngữ nghĩa 17 khung nhìn phân tích Việt hóa. Tầng thứ tư là động cơ khai phá dữ liệu tích hợp năm mô hình học "
        "máy chạy tự động trong chuỗi phụ thuộc của Airflow, đồng thời xuất tệp mô hình cảnh báo sớm XGBoost (early_warning_model.pkl) ra vùng lưu trữ "
        "dùng chung. Tầng phục vụ thứ năm kết hợp hai giao diện bổ trợ lẫn nhau: Apache Superset đảm nhiệm phân tích mô tả và chẩn đoán đa chiều qua bốn "
        "cụm bảng điều khiển gồm 28 biểu đồ, còn Cổng tương tác AI Streamlit nạp trực tiếp mô hình học máy đã huấn luyện để hỗ trợ thử nghiệm kịch bản "
        "What-If và hiển thị cảnh báo ổ dịch tức thời.",
    )

    add_figure(
        doc,
        DIAGRAMS_DIR / "01_kien_truc_tong_the_he_thong.png",
        "Sơ đồ kiến trúc tổng thể năm tầng của nền tảng dữ liệu và khai phá dịch tễ COVID-19.",
        width_cm=16.2,
    )

    add_h2(doc, "2.2. Quy hoạch hạ tầng Docker Compose, mạng nội bộ và lưu trữ bền vững")
    add_prose(
        doc,
        "Toàn bộ nền tảng gồm 11 container dịch vụ chạy thường trực cùng hai tác vụ khởi tạo tự động một lần (dwh-migrate thực thi kịch bản nâng cấp lược "
        "đồ SQL lũy đẳng và airflow-init khởi tạo cơ sở dữ liệu điều phối, tài khoản quản trị cũng như bucket lưu trữ trên MinIO) được mô tả tập trung "
        "trong tệp docker-compose.yml. Việc sử dụng chung một mạng cầu nối nội bộ health_data_network cho phép mọi dịch vụ phân giải tên nhau ổn định "
        "theo tên container mà không phụ thuộc địa chỉ IP động. Trên phía máy chủ Windows, các cổng công khai được ánh xạ lệch khỏi cổng mặc định của "
        "các dịch vụ phổ biến nhằm tránh đụng độ phần mềm cài sẵn: MySQL mở tại cổng 3307, PostgreSQL tại cổng 5433, Airflow tại cổng 8081, Superset tại "
        "cổng 8089, MinIO tại cổng 9000–9001, Debezium tại cổng 8083 và Cổng AI Streamlit tại cổng 8501.",
    )
    add_prose(
        doc,
        "Để bảo đảm hệ thống tự động vận hành trơn tru sau một lệnh khởi chạy duy nhất mà không gặp lỗi điều kiện tranh đua lúc khởi động, các dịch vụ "
        "lõi như MySQL, PostgreSQL, MinIO và Airflow Webserver đều được gắn lệnh kiểm tra sức khỏe định kỳ (healthcheck) kết hợp điều kiện phụ thuộc "
        "depends_on. Trạng thái dữ liệu bền vững được bảo toàn qua bảy Docker Volumes độc lập (mysql_oltp_data, postgres_dwh_data, minio_data, "
        "kafka_data, zookeeper_data, zookeeper_txns và superset_home). Riêng thư mục ./data/models/ trên máy chủ được gắn kết đồng thời vào container "
        "Airflow với quyền ghi và vào container ai-portal với quyền chỉ đọc nhằm chuyển giao trực tiếp tệp mô hình XGBoost sau mỗi chu kỳ huấn luyện.",
    )

    add_figure(
        doc,
        DIAGRAMS_DIR / "03_ha_tang_docker_11_containers.png",
        "Sơ đồ triển khai hạ tầng Docker Compose gồm 11 containers thường trực, 2 init jobs và 7 persistent volumes.",
        width_cm=16.2,
    )

    add_table(
        doc,
        "Quy hoạch 11 container dịch vụ, cổng ánh xạ và vai trò vận hành trong hạ tầng Docker",
        ["STT & Dịch vụ", "Image / Nguồn dựng", "Cổng Host → Nội bộ", "Vai trò vận hành chính"],
        [
            ["1. mysql-oltp", "mysql:8.0", "3307 → 3306", "CSDL OLTP bệnh nhân & tiêm chủng nội bộ (bật Binlog ROW, FULL)."],
            ["2. minio", "elestio/minio:latest", "9000 / 9001", "Data Lake chuẩn S3 lưu trữ dữ liệu thô bất biến (Landing Zone)."],
            ["3. postgres-dwh", "postgres:15-alpine", "5433 → 5432", "Kho dữ liệu Snowflake (health_dwh) và cơ sở dữ liệu metadata Airflow."],
            ["4. zookeeper", "debezium/zookeeper:2.5", "2181", "Điều phối trạng thái cụm hàng đợi sự kiện Apache Kafka."],
            ["5. kafka", "debezium/kafka:2.5", "9092 → 9092", "Message Broker phân tán lưu trữ 3 topics CDC từ MySQL OLTP."],
            ["6. debezium", "debezium/connect:2.5", "8083 → 8083", "Đọc Binlog MySQL qua connector v2 và đẩy sự kiện JSON vào Kafka."],
            ["7. cdc-consumer", "./cdc/Dockerfile", "Nội bộ", "Ẩn danh PII, UPSERT lũy đẳng sang DWH và dò ổ dịch 300 giây."],
            ["8–9. airflow-web/sched", "apache/airflow:2.9.3", "8081 → 8080", "Điều phối DAG Batch ETL và huấn luyện tự động 5 mô hình ML."],
            ["10. superset", "apache/superset:3.1.1", "8089 → 8088", "Phục vụ 4 cụm Dashboard BI gồm 17 Datasets và 28 biểu đồ Việt hóa."],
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
        "Tính đa dạng của nguồn dữ liệu là nền tảng tạo nên giá trị thực tiễn cho toàn bộ hệ thống. Nguồn dữ liệu thứ nhất là kho dữ liệu chuỗi thời gian "
        "COVID-19 toàn cầu của Our World in Data (OWID) ở định dạng CSV theo chuẩn mã quốc gia ISO-3, cung cấp 393.903 bản ghi theo ngày của hơn 200 quốc "
        "gia và vùng lãnh thổ kéo dài từ ngày 01/01/2020 đến ngày 14/08/2024 (thời điểm OWID chính thức chốt chuỗi theo dõi COVID-19 toàn cầu). Đây là "
        "nguồn dữ liệu đầy đủ nhất về ca mắc mới, ca tử vong mới, ca lũy kế, số người tiêm từ một mũi trở lên, số người tiêm đủ liều, quy mô dân số và "
        "các chỉ số kinh tế – y tế nền, đóng vai trò đầu vào xuyên suốt cho bốn mô hình khai phá dịch tễ vĩ mô.",
    )
    add_prose(
        doc,
        "Nguồn dữ liệu thứ hai đến từ Tổ chức Y tế Thế giới (WHO), gồm 21.870 bản ghi ngày giai đoạn 2020–2023 cho 15 quốc gia trọng điểm theo chuẩn mã "
        "ISO-2 kèm phân vùng dịch tễ WHO Region, kết hợp chỉ tiêu năng lực giường bệnh trên 1.000 dân từ WHO Global Health Observatory. Do hai tổ chức "
        "khác nhau về chuẩn mã quốc gia và khung giờ chốt báo cáo ngày, dữ liệu WHO được lưu độc lập tại bảng dwh.fact_who_covid_daily nhằm phục vụ đối "
        "chiếu chéo đa nguồn mà tuyệt đối không gây hiện tượng nhân đôi số ca khi tổng hợp cùng nguồn OWID. Nguồn dữ liệu thứ ba là cơ sở dữ liệu quan hệ "
        "MySQL 8.0 (vaccination_oltp) mô phỏng hệ thống quản lý bệnh nhân và tiêm chủng nội bộ tại Việt Nam, gồm ba bảng liên kết khóa ngoại là danh mục "
        "điểm tiêm (vaccination_centers), hồ sơ bệnh nhân (patients) và giao dịch mũi tiêm (vaccination_records) với 1.520 bệnh nhân và 2.910 mũi tiêm "
        "trải đều trên các tỉnh, thành phố lớn.",
    )

    add_table(
        doc,
        "Tổng hợp đặc điểm kỹ thuật và vai trò của ba nguồn dữ liệu đầu vào",
        ["Nguồn dữ liệu", "Định dạng & Chuẩn mã", "Độ mịn & Phạm vi", "Đường ống thu thập & Ứng dụng"],
        [
            ["1. Our World in Data\n(OWID Global)", "CSV qua HTTP GET\n(Chuẩn mã ISO-3)", "Quốc gia – Ngày\n393.903 dòng (2020–08/2024)", "Airflow Batch → MinIO → fact_cases.\nĐầu vào K-Means, Markov, XGBoost, IF."],
            ["2. Tổ chức Y tế Thế giới\n(WHO Daily & GHO)", "CSV / OData REST API\n(Chuẩn mã ISO-2)", "Quốc gia – Ngày\n21.870 dòng (15 QG trọng điểm)", "Airflow Batch → MinIO → fact_who_covid_daily.\nĐối chiếu chéo & chuẩn hóa hạ tầng giường bệnh."],
            ["3. MySQL 8.0 OLTP\n(vaccination_oltp)", "CSDL quan hệ + Binlog ROW\n(3 bảng giao dịch)", "Cá thể BN & Mũi tiêm\n1.520 BN, 2.910 mũi tiêm", "Debezium CDC → Kafka → DWH (< 2 giây).\nGiám sát, Apriori & dò ổ dịch Kafka 300s."],
        ],
        [3.3, 3.4, 3.6, 6.0],
    )

    add_h2(doc, "3.2. Quy tắc làm sạch dữ liệu và kiểm soát chất lượng")
    add_prose(
        doc,
        "Dữ liệu dịch tễ công khai thực tế chứa nhiều bất thường thống kê như các dòng tổng hợp cấp châu lục xen lẫn quốc gia, số liệu khuyết thiếu vào "
        "ngày nghỉ cuối tuần hoặc các giá trị âm phát sinh khi cơ quan y tế điều chỉnh hồi tố số liệu báo cáo cũ. Để bảo đảm chất lượng đầu vào cho kho "
        "dữ liệu và các thuật toán học máy, giai đoạn biến đổi thực thi nghiêm ngặt một bộ quy tắc làm sạch nhất quán. Trước hết, mọi bản ghi mang tiền "
        "tố mã tổng hợp OWID_ đều bị loại khỏi tập quốc gia. Các số đo ca mắc và tử vong âm được cắt về ngưỡng 0 trước khi tính toán chỉ số dẫn xuất, "
        "đồng thời số liệu tiêm chủng lũy kế được làm mượt đơn điệu không giảm theo từng quốc gia rồi chia cho dân số và giới hạn trong đoạn [0, 1] để "
        "không bị đứt gãy tỷ lệ phủ vắc-xin vào các ngày thiếu cập nhật.",
    )
    add_prose(
        doc,
        "Nhằm triệt tiêu tính chu kỳ báo cáo theo ngày trong tuần vốn gây nhiễu mạnh cho các phép tính tốc độ tăng trưởng ngắn hạn, toàn bộ dữ liệu vĩ mô "
        "được tổng hợp theo chu kỳ bảy ngày (tuần bắt đầu từ thứ Hai) để tạo nên 56.477 quan sát quốc gia – tuần, sau đó chuẩn hóa trên quy mô 100.000 dân. "
        "Đối với rủi ro mạng khi trích xuất từ nguồn ngoài, đường ống Airflow cấu hình cơ chế thử lại tự động, đọc tệp lớn theo từng phân đoạn nhằm kiểm "
        "soát bộ nhớ và luôn lưu trữ bản gốc bất biến trên MinIO S3 trước khi xử lý.",
    )

    add_table(
        doc,
        "Bộ quy tắc làm sạch và chuẩn hóa chất lượng dữ liệu trước khi nạp kho dữ liệu",
        ["Vấn đề chất lượng dữ liệu", "Biểu hiện thực tế ở dữ liệu nguồn", "Quy tắc xử lý và chuẩn hóa áp dụng"],
        [
            ["Bản ghi tổng hợp phi quốc gia", "Các dòng có mã OWID_WRL, OWID_ASI, OWID_HIC lẫn trong CSV.", "Lọc bỏ mọi mã bắt đầu bằng OWID_ để giữ đúng thực thể quốc gia."],
            ["Giá trị âm do hiệu chỉnh hồi tố", "new_cases hoặc new_deaths âm khi địa phương trừ lùi ca trùng.", "Ép ngưỡng tối thiểu bằng 0 cho các phép đo ngày trước khi gom tuần."],
            ["Thiếu báo cáo tiêm chủng rời rạc", "Các cột people_fully_vaccinated bị NULL xen kẽ giữa các ngày.", "Tính cực đại tích lũy (cummax) theo từng quốc gia và chia dân số ∈ [0, 1]."],
            ["Nhiễu chu kỳ báo cáo cuối tuần", "Thứ Bảy – Chủ nhật ít báo cáo, dồn mạnh vào thứ Hai – thứ Ba.", "Gộp dữ liệu theo tuần 7 ngày (date_trunc('week')) tạo 56.477 tuần–QG."],
            ["Khác biệt quy mô dân số", "Nước hàng tỷ dân có số ca tuyệt đối cao gấp nhiều lần nước nhỏ.", "Chuẩn hóa toàn bộ về tỷ lệ trên 100.000 dân (cases_per_100k, deaths_per_100k)."],
        ],
        [3.6, 5.7, 7.0],
    )

    add_h2(doc, "3.3. Cơ chế bảo mật dữ liệu cá nhân ngay từ thiết kế (Privacy-by-Design)")
    add_prose(
        doc,
        "Trong hệ thống, chỉ nguồn MySQL OLTP lưu trữ hồ sơ ở mức từng cá thể bệnh nhân nên chứa hai trường thông tin định danh cá nhân nhạy cảm là họ "
        "tên (full_name) và mã định danh công dân đã băm (citizen_hash); ngược lại, nguồn OWID và WHO là thống kê tổng hợp cấp quốc gia nên không chứa "
        "thông tin định danh. Nhằm bảo vệ tuyệt đối quyền riêng tư theo nguyên tắc Privacy-by-Design, hệ thống thực thi đồng thời cắt bỏ định danh trực "
        "tiếp (Data Minimization) và giả danh hóa bằng khóa thay thế nội bộ (Pseudonymization) ngay tại hai cửa ngõ rời khỏi MySQL OLTP. Trên luồng "
        "Streaming CDC, bộ tiêu thụ cdc/consumer.py không đọc và không lưu hai cột full_name và citizen_hash sang bảng dwh.dim_patient, chỉ giữ lại khóa "
        "số nguyên patient_id cùng các thuộc tính dịch tễ phi định danh gồm năm sinh, giới tính, tỉnh/thành phố, bệnh nền và tình trạng sức khỏe. Trên "
        "nhánh sao lưu kiểm toán lên MinIO của Airflow, câu lệnh trích xuất cũng tự động lọc bỏ cột họ tên trước khi xuất tệp CSV. Nhờ đó, kho dữ liệu "
        "phân tích không thể truy ngược danh tính công dân nhưng vẫn liên kết chính xác lịch sử mũi tiêm của từng bệnh nhân qua patient_id để khai phá "
        "luật kết hợp.",
    )

    # ==========================================================================
    # CHƯƠNG 4: MÔ HÌNH HÓA KHO DỮ LIỆU SNOWFLAKE VÀ TẦNG NGỮ NGHĨA
    # ==========================================================================
    add_h1(doc, "CHƯƠNG 4: MÔ HÌNH HÓA KHO DỮ LIỆU SNOWFLAKE VÀ TẦNG NGỮ NGHĨA", page_break=True)

    add_h2(doc, "4.1. Thiết kế lược đồ Bông tuyết và độ mịn dữ liệu")
    add_prose(
        doc,
        "Kho dữ liệu trung tâm health_dwh vận hành trên PostgreSQL 15 được tổ chức trong lược đồ dwh theo mô hình Bông tuyết. Chiều địa lý được chuẩn hóa "
        "hai cấp gồm bảng khu vực dim_region (châu lục và mã vùng WHO) nối sang bảng quốc gia dim_country (mã ISO-3, tên quốc gia, dân số, GDP, số giường "
        "bệnh trên 1.000 dân và tuổi thọ trung bình). Chiều thời gian dim_date được sinh sẵn cho giai đoạn 2020–2025 sử dụng khóa chính tự nhiên tất định "
        "dạng số nguyên YYYYMMDD, vừa tăng tốc độ thực thi phép nối số nguyên so với kiểu ngày tháng truyền thống, vừa triệt tiêu nguy cơ lệch khóa giữa "
        "nhánh Batch và nhánh Streaming khi cùng tham chiếu lịch.",
    )

    add_figure(
        doc,
        orig_media_dir / "image3.png",
        "Lược đồ quan hệ Bông tuyết (Snowflake Schema) của các bảng chiều và sự kiện cốt lõi trong PostgreSQL DWH.",
        width_cm=15.8,
    )

    add_h2(doc, "4.2. Tổ chức bảng sự kiện cốt lõi và bảng lưu kết quả học máy")
    add_prose(
        doc,
        "Hệ thống phân tách rạch ròi ba nhóm bảng vật lý theo đúng phạm vi nghiệp vụ và chủ quyền ghi dữ liệu. Nhóm bảng dịch tễ vĩ mô theo lô gồm các "
        "bảng chiều địa lý, danh mục chỉ báo dim_indicator, bảng sự kiện chính fact_cases với ràng buộc duy nhất UNIQUE(country_id, date_id) bảo đảm tính "
        "lũy đẳng và bảng đối chiếu fact_who_covid_daily. Nhóm bảng vận hành thời gian thực CDC gồm dim_patient (đã cắt bỏ PII và hỗ trợ cờ is_placeholder), "
        "dim_vaccination_center, bảng sự kiện mũi tiêm fact_vaccination liên kết đầy đủ khóa ngoại sang điểm tiêm, bệnh nhân và ngày tiêm, cùng bảng lưu "
        "cảnh báo ổ dịch trực tuyến fact_realtime_anomalies.",
    )
    add_prose(
        doc,
        "Nhóm bảng thứ ba lưu trữ toàn bộ đầu ra định lượng của năm mô hình khai phá dữ liệu kèm cột định danh phiên bản mô hình (model_version) để hỗ "
        "trợ quản lý lịch sử thực nghiệm và chạy lại an toàn không trùng lặp. Toàn bộ các khóa ngoại trên bảng sự kiện và khóa tra cứu thời gian đều "
        "được đánh chỉ mục B-Tree phù hợp, giúp các truy vấn tổng hợp trên gần 400.000 dòng dữ liệu hoàn tất trong vài chục mili-giây.",
    )

    add_table(
        doc,
        "Phân loại các nhóm bảng vật lý, khóa ràng buộc và chủ quyền ghi trong schema dwh",
        ["Nhóm bảng vật lý", "Danh sách bảng trong PostgreSQL DWH", "Khóa ràng buộc lũy đẳng", "Chủ quyền ghi"],
        [
            ["Dịch tễ vĩ mô\n(Batch ETL)", "dim_region, dim_country, dim_indicator,\nfact_cases, fact_who_covid_daily", "UNIQUE(country_id, date_id);\nUNIQUE(country_code, date_id)", "Độc quyền\nAirflow Batch"],
            ["Chiều thời gian\ndùng chung", "dim_date", "PK tất định date_id = YYYYMMDD\n(ON CONFLICT DO NOTHING)", "Chung (Chỉ chèn,\nkhông xóa/sửa)"],
            ["Vận hành nội bộ\n(Realtime CDC)", "dim_patient (ẩn danh), dim_vaccination_center,\nfact_vaccination, fact_realtime_anomalies", "PK: patient_id, center_id,\nrecord_id, alert_id", "Độc quyền\nCDC Consumer"],
            ["Kết quả 5 mô hình\nData Mining", "fact_weekly_covid_clusters, fact_kmeans_evaluation,\nfact_kmeans_cluster_profile, fact_cluster_transition,\nfact_cluster_dwell_time, fact_early_warning,\nfact_early_warning_evaluation, _feature_importance,\nfact_patient_association_rules, fact_covid_anomalies", "Khóa tổ hợp gắn model_version\n(VD: week_start, country_code,\nmodel_version)", "Độc quyền\nAirflow ML Tasks"],
        ],
        [3.0, 5.8, 4.6, 2.9],
    )

    add_h2(doc, "4.3. Tầng ngữ nghĩa 17 khung nhìn phân tích Việt hóa")
    add_prose(
        doc,
        "Nhằm tách biệt cấu trúc lưu trữ vật lý khỏi tầng biểu đồ và bảo đảm mọi bảng điều khiển luôn đọc chung một định nghĩa chỉ số nhất quán, hệ thống "
        "xây dựng 17 khung nhìn phân tích (dwh.vw_*) khởi tạo tự động bởi scripts/sql/init-dwh.sql và đồng bộ qua job dwh-migrate. Các khung nhìn này đóng "
        "gói sẵn toàn bộ phép nối nhiều bảng của lược đồ Snowflake, tự động loại trừ bản ghi giữ chỗ tạm (is_placeholder = FALSE) trước khi tính toán thống "
        "kê bệnh nhân, đồng thời chuẩn hóa sẵn toàn bộ nhãn phân loại sang tiếng Việt (*_vi) phục vụ trực tiếp cho 28 biểu đồ Apache Superset và bốn phân "
        "hệ của Cổng tương tác AI.",
    )

    add_table(
        doc,
        "Danh mục 17 khung nhìn ngữ nghĩa (Semantic Views) trong schema dwh phục vụ tầng BI và AI",
        ["Nhóm nghiệp vụ", "Tên các Semantic Views (dwh.vw_*)", "Phân hệ giao diện sử dụng"],
        [
            ["Dịch tễ vĩ mô gốc", "vw_dashboard_cases, vw_who_covid_daily", "Dataset đối chiếu gốc & kiểm chứng đa nguồn."],
            ["Phân cụm K-Means & PCA", "vw_weekly_covid_clusters, vw_kmeans_evaluation, vw_kmeans_cluster_profile", "Cụm Dashboard 1, Phần 1–2 Dashboard 2 & Tab 3 AI."],
            ["Chuỗi Markov & Dwell Time", "vw_cluster_transition, vw_cluster_dwell_time", "Phần 3 Dashboard 2 & Dự phóng P^k ở Tab 3 AI."],
            ["Cảnh báo sớm & TreeSHAP", "vw_early_warning, vw_early_warning_latest, vw_early_warning_evaluation, vw_early_warning_feature_importance", "Phần 1–2 Dashboard 3 & Bảng xếp hạng Tab 1 AI."],
            ["CDC ẩn danh & Apriori", "vw_dashboard_patients, vw_dashboard_vaccinations, vw_vaccination_by_patient, vw_patient_association_rules", "Phần 1–2 Dashboard 4 & Tra cứu bệnh nhân Tab 2 AI."],
            ["Phát hiện bất thường kép", "vw_covid_anomalies, vw_realtime_anomalies", "Phần 3 Dashboard 3, Phần 3 Dashboard 4, Banner đỏ & Tab 4 AI."],
        ],
        [3.4, 7.1, 5.8],
    )

    # ==========================================================================
    # CHƯƠNG 5: PIPELINE BATCH ETL, STREAMING CDC VÀ CƠ CHẾ CHỐNG XUNG ĐỘT
    # ==========================================================================
    add_h1(doc, "CHƯƠNG 5: PIPELINE BATCH ETL, STREAMING CDC VÀ CƠ CHẾ CHỐNG XUNG ĐỘT", page_break=True)

    add_h2(doc, "5.1. Điều phối luồng xử lý theo lô trên Apache Airflow")
    add_prose(
        doc,
        "Luồng xử lý mẻ được điều phối bởi Apache Airflow 2.9.3 (LocalExecutor) thông qua đồ thị tác vụ health_data_pipeline với cấu hình "
        "max_active_runs = 1 nhằm bảo đảm tại mỗi thời điểm chỉ có duy nhất một phiên chạy ghi dữ liệu. Đường ống vận hành theo bốn nhịp liên tiếp: "
        "ba tác vụ trích xuất extract_owid_api, extract_who_csv và extract_mysql_oltp thực thi song song để tận dụng tối đa băng thông mạng; tiếp theo "
        "load_to_minio đẩy toàn bộ tệp gốc lên vùng hạ cánh bất biến trên MinIO S3 theo đường dẫn ngày logic; bước thứ ba transform_and_load_to_dwh đọc "
        "dữ liệu từ MinIO, áp dụng bộ quy tắc làm sạch và nạp lô tốc độ cao vào PostgreSQL bằng kỹ thuật UPSERT gói trọn trong một giao dịch ACID duy "
        "nhất; cuối cùng chuỗi năm tác vụ khai phá dữ liệu tự động kích hoạt tuần tự theo quan hệ phụ thuộc (K-Means/PCA trước, sau đó đến Markov, XGBoost "
        "+ TreeSHAP, Apriori và Isolation Forest) để làm mới toàn bộ bảng phân tích và tệp mô hình học máy.",
    )

    add_h2(doc, "5.2. Đường ống đồng bộ thời gian thực CDC và cơ chế Placeholder Dimension")
    add_prose(
        doc,
        "Trên nhánh dữ liệu vận hành nội bộ, MySQL 8.0 ghi nhật ký nhị phân ở chế độ ROW đầy đủ. Khi container cdc-consumer khởi động, tiến trình tự động "
        "kiểm tra và đăng ký connector Debezium vaccination-oltp-connector-v2 thông qua REST API tại cổng 8083 để theo dõi trọn vẹn ba bảng "
        "vaccination_centers, patients và vaccination_records, phát sự kiện sang ba chủ đề Kafka độc lập dưới tiền tố health_cdc.vaccination_oltp. Nhờ "
        "đọc trực tiếp nhật ký giao dịch ở tầng máy chủ cơ sở dữ liệu, mọi thao tác thêm mới, cập nhật hay xóa bản ghi — bất kể xuất phát từ phần mềm "
        "nhập liệu, API bệnh viện hay truy vấn quản trị — đều được bắt trọn và phản ánh sang PostgreSQL DWH trong vòng chưa đầy 1 giây.",
    )
    add_prose(
        doc,
        "Do Kafka chỉ bảo đảm thứ tự thông điệp trong phạm vi cùng một chủ đề, khi dữ liệu ba bảng đi qua ba chủ đề độc lập, bản ghi mũi tiêm hoàn toàn "
        "có thể đến tiến trình tiêu thụ trước bản ghi hồ sơ bệnh nhân hoặc điểm tiêm tương ứng. Để loại trừ lỗi vi phạm khóa ngoại, consumer áp dụng cơ "
        "chế bản ghi chiều giữ chỗ (Placeholder Dimension): nếu sự kiện mũi tiêm đến trước, tiến trình tự động tạo trước một bản ghi tạm trong "
        "dim_patient hoặc dim_vaccination_center với cờ is_placeholder = TRUE; ngay khi sự kiện hồ sơ thật đến sau, câu lệnh UPSERT sẽ cập nhật đầy đủ "
        "thuộc tính và hạ cờ is_placeholder về FALSE. Song song đó, tiến trình tắt chế độ tự động xác nhận offset (enable_auto_commit = False), chỉ lưu "
        "vị trí đọc lên Kafka sau khi lệnh commit xuống PostgreSQL hoàn tất thành công, kết hợp UPSERT lũy đẳng theo khóa chính nhằm bảo đảm ngữ nghĩa "
        "xử lý chính xác một lần (effectively-once) ngay cả khi container gặp sự cố ngắt điện đột ngột.",
    )

    add_h2(doc, "5.3. Phân tách chủ quyền ghi Single-Writer và đọc–ghi đồng thời MVCC")
    add_prose(
        doc,
        "Khi cả đường ống Batch Airflow và đường ống Streaming CDC cùng ghi vào chung một kho dữ liệu PostgreSQL, hệ thống thiết lập năm lớp phòng vệ "
        "đồng bộ để ngăn chặn tuyệt đối xung đột ghi đè và khóa chết (deadlock). Nguyên tắc cốt lõi nhất là phân tách chủ quyền ghi theo bảng "
        "(Single-Writer Ownership): tập bảng mà Airflow ghi hoàn toàn rời rạc với tập bảng mà CDC độc quyền ghi. Nhánh extract_mysql_oltp của Airflow chỉ "
        "sao lưu tệp CSV lên MinIO Data Lake phục vụ kiểm toán mà tuyệt đối không ghi bảng OLTP vào PostgreSQL, còn tác vụ khai phá Apriori chỉ thực thi "
        "lệnh đọc SELECT trên dim_patient và fact_vaccination rồi ghi luật kết hợp sang bảng đích riêng fact_patient_association_rules.",
    )
    add_prose(
        doc,
        "Bên cạnh đó, cột country_code trên các bảng của nhánh CDC lưu dạng mã chuỗi độc lập thay vì khóa ngoại cứng sang dim_country để tránh khóa bảng "
        "chéo miền mỗi khi Airflow cập nhật danh mục quốc gia. Bảng duy nhất cả hai luồng cùng chạm tới là bảng lịch dim_date dùng khóa tự nhiên tất "
        "định YYYYMMDD kèm mệnh đề INSERT ... ON CONFLICT (date_id) DO NOTHING và không bao giờ thực hiện xóa hay cắt bảng. Cuối cùng, cơ chế kiểm soát "
        "đồng thời đa phiên bản (MVCC — mức cô lập READ COMMITTED) của PostgreSQL bảo đảm các luồng đọc từ Superset, Cổng AI và Apriori luôn lấy được "
        "bản chụp nhất quán song song với luồng ghi CDC và Batch mà không chặn khóa nhau, nhờ đó giao diện không bao giờ hiển thị bảng trống giữa chừng "
        "trong lúc đường ống đang nạp dữ liệu mới.",
    )

    add_figure(
        doc,
        DIAGRAMS_DIR / "02_luong_du_lieu_va_chong_xung_dot.png",
        "Cơ chế phân tách chủ quyền ghi Single-Writer, bảng lịch dim_date tất định và đọc–ghi đồng thời MVCC.",
        width_cm=16.2,
    )

    add_table(
        doc,
        "Tổng hợp các tình huống sự cố vận hành và cơ chế phục hồi an toàn của hai đường ống",
        ["Tình huống sự cố", "Tác động tiềm ẩn", "Cơ chế xử lý và bảo đảm toàn vẹn"],
        [
            ["Mất mạng khi tải OWID / WHO", "Tác vụ trích xuất gián đoạn giữa chừng.", "Airflow tự động thử lại theo lịch retries; đọc lại từ MinIO nếu chỉ lỗi bước nạp."],
            ["Mũi tiêm Kafka đến trước bệnh nhân", "Vi phạm ràng buộc khóa ngoại trên fact_vaccination.", "Tự tạo dòng giữ chỗ is_placeholder = TRUE rồi UPSERT điền đủ khi hồ sơ thật đến."],
            ["Container cdc-consumer sập đột ngột", "Nguy cơ mất bản tin hoặc nhân đôi mũi tiêm.", "Tắt auto-commit Kafka; commit PostgreSQL trước, commit offset sau + UPSERT lũy đẳng."],
            ["Chạy lại DAG Airflow nhiều lần", "Nhân bản dữ liệu dịch tễ hoặc kết quả mô hình.", "Ràng buộc UNIQUE + ON CONFLICT DO UPDATE gói trọn trong 1 giao dịch ACID duy nhất."],
            ["Superset đọc đúng lúc Batch đang ghi", "Hiển thị dữ liệu khuyết hoặc bảng rỗng 0 dòng.", "PostgreSQL MVCC giữ nguyên bản chụp nhất quán cho đến đúng mili-giây commit hoàn tất."],
        ],
        [4.0, 4.8, 7.5],
    )

    # ==========================================================================
    # CHƯƠNG 6: KHAI PHÁ DỮ LIỆU DỊCH TỄ ĐA MÔ HÌNH (TRỌNG TÂM + CÔNG THỨC OMML)
    # ==========================================================================
    add_h1(doc, "CHƯƠNG 6: KHAI PHÁ DỮ LIỆU DỊCH TỄ ĐA MÔ HÌNH", page_break=True)

    add_h2(doc, "6.1. Phân cụm K-Means, kiểm định số cụm K = 2..8 và giảm chiều PCA 2D")
    add_prose(
        doc,
        "Bài toán phân cụm không giám sát hướng tới việc phân nhóm 56.477 quan sát tuần – quốc gia (giai đoạn 30/12/2019 đến 12/08/2024 từ nguồn OWID) "
        "thành các vùng mức độ dịch đặc trưng để hỗ trợ phân tầng phản ứng y tế. Do thuật toán K-Means tối ưu khoảng cách Euclidean vốn rất nhạy cảm với "
        "quy mô dân số, độ lệch phân phối và thang đo giữa các biến, mỗi quan sát đều trải qua quy trình tiền xử lý ba bước chặt chẽ. Trước hết, tổng ca "
        "mắc tuần và tổng tử vong tuần được chuẩn hóa trên 100.000 dân nhằm đặt mọi quốc gia trên cùng một mặt bằng so sánh. Tiếp đó, phép biến đổi log "
        "tự nhiên ln(1 + x) được áp dụng để nén đuôi phân phối lệch phải cực đoan của các làn sóng dịch hàm mũ và xử lý an toàn các tuần có 0 ca mắc, kết "
        "hợp tính biến động log giữa tuần hiện tại và tuần liền trước. Cuối cùng, chuẩn hóa Z-score đưa cả ba đặc trưng về trung bình 0 và độ lệch chuẩn 1.",
    )

    # Phương trình (6.1): Tiền xử lý log1p & chuẩn hóa Z-score
    add_omml_equation(
        doc,
        m_sub(m_r("z"), m_r("ij"))
        + m_op(" = ")
        + m_f(m_sub(m_r("u"), m_r("ij")) + m_op(" − ") + m_sub(m_r("μ"), m_r("j")), m_sub(m_r("σ"), m_r("j")))
        + m_op(" ,     với   ")
        + m_sub(m_r("u"), m_r("ij"))
        + m_op(" = ")
        + m_op("ln")
        + m_d(m_op("1 + ") + m_sub(m_r("x"), m_r("ij"))),
        "6.1",
        "Trong đó xᵢⱼ là tỷ lệ ca mắc hoặc tử vong trên 100.000 dân của quan sát i ở chiều đặc trưng j, μⱼ và σⱼ lần lượt là trung bình và độ lệch chuẩn sau phép nén logarit.",
    )

    # Phương trình (6.2): Hàm mục tiêu K-Means (Inertia / WCSS)
    add_omml_equation(
        doc,
        m_r("J")
        + m_op(" = ")
        + m_sum(m_r("k") + m_op(" = 1"), m_r("K"), m_sum(m_r("x") + m_op(" ∈ ") + m_sub(m_r("C"), m_r("k")), "", m_sup(m_d(m_r("x") + m_op(" − ") + m_sub(m_r("μ"), m_r("k")), "‖", "‖"), m_op("2")))),
        "6.2",
        "Thuật toán Lloyd lặp luân phiên bước gán mỗi quan sát vào tâm cụm μₖ gần nhất theo khoảng cách Euclidean và bước cập nhật lại tọa độ tâm cụm cho đến khi hàm mục tiêu tổng phương sai nội cụm J hội tụ.",
    )

    # Phương trình (6.3): Hệ số Silhouette
    add_omml_equation(
        doc,
        m_r("s")
        + m_d(m_r("i"))
        + m_op(" = ")
        + m_f(m_r("b") + m_d(m_r("i")) + m_op(" − ") + m_r("a") + m_d(m_r("i")), m_op("max") + m_d(m_r("a") + m_d(m_r("i")) + m_op(", ") + m_r("b") + m_d(m_r("i")), "{", "}")),
        "6.3",
        "Trong đó a(i) là khoảng cách trung bình từ quan sát i tới các điểm cùng cụm và b(i) là khoảng cách trung bình nhỏ nhất tới một cụm lân cận khác. Hệ số s(i) càng gần +1 chứng tỏ cấu trúc phân tách càng rõ rệt.",
    )

    add_prose(
        doc,
        "Để lựa chọn số cụm K dựa trên bằng chứng định lượng, mô-đun weekly_covid_kmeans.py kiểm định đầy đủ dải K = 2..8 theo bốn chỉ số gồm Inertia, "
        "Silhouette, Davies–Bouldin và Calinski–Harabasz. Riêng hệ số Silhouette có độ phức tạp không gian O(N²), nếu dựng ma trận khoảng cách đầy đủ cho "
        "56.477 điểm sẽ tiêu tốn khoảng 25,5 GB bộ nhớ cho mỗi giá trị K; vì vậy hệ thống áp dụng lấy mẫu đại diện cố định hạt giống (10.000 điểm, "
        "random_state = 42) cho riêng phép tính Silhouette trong khi vẫn huấn luyện K-Means và tính Inertia cùng Davies–Bouldin trên 100% tập dữ liệu. "
        "Nhằm loại bỏ hoàn toàn hiện tượng đổi mã cụm ngẫu nhiên (label switching), các tâm cụm sau khi hội tụ được sắp xếp theo thứ tự tăng dần tỷ lệ "
        "ca mắc trung bình rồi giải chuẩn hóa về thang đo gốc để tự động gán nhãn tiếng Việt theo ngưỡng cường độ và chiều biến động tuần (±0,15 trên "
        "thang log). Đồng thời, phép chiếu PCA 2 chiều nén ba đặc trưng xuống hai trục trực giao giúp quan sát rõ biên phân tách hình học của bốn cụm.",
    )

    add_table(
        doc,
        "Kết quả kiểm định định lượng dải số cụm K = 2..8 trên 56.477 quan sát tuần – quốc gia",
        ["Số cụm K", "Inertia (WCSS)", "Silhouette (cao là tốt)", "Davies–Bouldin (thấp là tốt)", "Nhận định lựa chọn"],
        [
            ["K = 2", "100.175", "0,571", "0,887", "Quá thô, chỉ tách được hai thái cực thấp và cao."],
            ["K = 3", "75.258", "0,539", "0,894", "Chưa tách riêng được pha chớm bùng phát tăng vọt."],
            ["K = 4 (Chọn)", "57.580", "0,548", "0,737", "Qua điểm khuỷu tay, khớp chuẩn 4 vùng dịch tễ Xanh–Vàng–Cam–Đỏ."],
            ["K = 5", "40.018", "0,582", "0,672", "Đỉnh toán học Silhouette nhưng chia vụn nhóm trung bình."],
            ["K = 6", "34.102", "0,556", "0,788", "Bắt đầu suy giảm Silhouette, tăng độ phức tạp ma trận Markov."],
            ["K = 7", "29.481", "0,566", "0,807", "Chỉ số Davies–Bouldin xấu dần do phân mảnh cụm."],
            ["K = 8", "26.126", "0,533", "0,857", "Giảm mạnh độ tách biệt, khó diễn giải chính sách y tế."],
        ],
        [2.3, 2.5, 3.0, 3.4, 5.1],
    )

    add_table(
        doc,
        "Hồ sơ thống kê định lượng và nhãn dịch tễ tự sinh của 4 cụm K-Means (K = 4)",
        ["Mã & Nhãn cụm tự sinh", "Số tuần – QG", "Tỷ trọng", "Ca mắc TB / 100k", "Tử vong TB / 100k", "Ý nghĩa dịch tễ học"],
        [
            ["Cụm 0: Thấp – ổn định", "35.222", "62,4%", "0,9", "0,02", "Vùng xanh kiểm soát tốt, độ gắn kết nội cụm cao (Silhouette 0,671)."],
            ["Cụm 1: Trung bình – ổn định", "14.915", "26,4%", "136,4", "0,36", "Lây nhiễm cộng đồng mức vừa, áp lực tử vong vẫn ở ngưỡng thấp."],
            ["Cụm 2: Cao – đang tăng", "770", "1,4%", "332,1", "0,39", "Pha chớm bùng phát tăng tốc mạnh (+705%/tuần), tử vong có độ trễ."],
            ["Cụm 3: Rất cao – ổn định", "5.570", "9,9%", "442,4", "4,14", "Đỉnh dịch kéo dài, tỷ lệ tử vong tăng gấp hơn 10 lần Cụm 2."],
        ],
        [3.6, 2.0, 1.6, 2.3, 2.3, 4.5],
    )

    add_h2(doc, "6.2. Khai phá động học chuyển dịch cụm bằng Chuỗi Markov và Dwell Time")
    add_prose(
        doc,
        "Bổ sung chiều thời gian cho kết quả phân cụm tĩnh, mô-đun covid_cluster_transitions.py khảo sát toàn bộ các cặp tuần liền kề trên từng quốc gia "
        "để ước lượng ma trận xác suất chuyển trạng thái Markov bậc nhất P kích thước 4×4, đồng thời sử dụng kỹ thuật nén dải tuần liên tiếp (Run-length "
        "Encoding) tính thời gian lưu trú trung bình, trung vị và cực đại của các đợt dịch trong mỗi cụm. Từ ma trận chuyển trạng thái thực nghiệm này, "
        "hệ thống cho phép dự phóng phân phối xác suất rơi vào bốn vùng dịch sau k tuần bất kỳ theo phương trình Chapman–Kolmogorov.",
    )

    # Phương trình (6.4): Xác suất chuyển dịch Markov & Dự phóng k bước
    add_omml_equation(
        doc,
        m_sub(m_r("P"), m_r("ij"))
        + m_op(" = ")
        + m_r("P")
        + m_d(m_sub(m_r("C"), m_r("t") + m_op("+1")) + m_op(" = ") + m_r("j") + m_op(" | ") + m_sub(m_r("C"), m_r("t")) + m_op(" = ") + m_r("i"))
        + m_op(" = ")
        + m_f(m_sub(m_r("N"), m_r("ij")), m_sum(m_r("m") + m_op(" = 0"), m_r("K") + m_op("−1"), m_sub(m_r("N"), m_r("im"))))
        + m_op(" ,     ")
        + m_sub(m_r("π"), m_r("k"))
        + m_op(" = ")
        + m_sub(m_r("π"), m_op("0"))
        + m_op(" · ")
        + m_sup(m_r("P"), m_r("k")),
        "6.4",
        "Trong đó Nᵢⱼ là tổng số lần một quốc gia chuyển từ cụm i ở tuần t sang cụm j ở tuần t + 1; π₀ là vector phân phối trạng thái hiện tại và πₖ là phân phối xác suất dự phóng sau k tuần.",
    )

    add_prose(
        doc,
        "Phân tích định lượng từ Bảng 6.3 đem lại giá trị thực tiễn rõ nét cho công tác hoạch định y tế. Cụm 2 (Cao – đang tăng) có xác suất tự duy trì "
        "ở tuần kế tiếp chỉ 1,95% với thời gian lưu trú trung bình 1,02 tuần/đợt (đợt dài nhất chỉ 2 tuần trên tổng số 755 đợt), khẳng định đây là pha "
        "chuyển tiếp rất ngắn trước khi dịch leo thang lên đỉnh hoặc lắng xuống. Trái lại, khi một quốc gia đã bước vào Cụm 3 (Rất cao – ổn định), xác "
        "suất kẹt lại ở vùng đỏ trong tuần tiếp theo lên tới 82,30% và mỗi đợt khủng hoảng kéo dài trung bình 5,65 tuần liên tiếp (đợt kỷ lục tới 75 "
        "tuần). Thông số này giúp các bệnh viện địa phương chủ động dự trù cơ số giường hồi sức tích cực, oxy và vật tư y tế tối thiểu cho chu kỳ năm "
        "đến sáu tuần ngay khi xuất hiện tín hiệu chuyển cụm.",
    )

    add_table(
        doc,
        "Thống kê thời gian lưu trú liên tục (Dwell Time) và xác suất duy trì cụm của chuỗi Markov",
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
        "Chuyển từ phân tích hiện trạng sang cảnh báo chủ động, mô-đun covid_early_warning.py xây dựng mô hình phân lớp nhị phân dự báo nguy cơ bùng phát "
        "dịch trước chân trời H = 2 tuần. Nhãn mục tiêu dương tính được định nghĩa bằng điều kiện kép nhằm loại bỏ hoàn toàn nhiễu số nhỏ khi nền ca mắc "
        "ban đầu gần bằng 0: quốc gia tại tuần t được gán nhãn bùng phát khi tỷ lệ ca mắc ở tuần t + 2 vừa tăng tối thiểu 1,5 lần so với tuần t vừa đạt "
        "ngưỡng tối thiểu 10 ca trên 100.000 dân.",
    )

    # Phương trình (6.5): Định nghĩa nhãn bùng phát sớm H = 2 tuần
    add_omml_equation(
        doc,
        m_sub(m_r("y"), m_r("c,t"))
        + m_op(" = 1  ⇔  ")
        + m_d(m_f(m_sub(m_r("r"), m_r("c,t") + m_op("+2")), m_op("max") + m_d(m_sub(m_r("r"), m_r("c,t")) + m_op(", 1"))) + m_op(" ≥ 1,5"))
        + m_op("  ∧  ")
        + m_d(m_sub(m_r("r"), m_r("c,t") + m_op("+2")) + m_op(" ≥ 10")),
        "6.5",
        "Trong đó r_{c,t} là số ca mắc mới trên 100.000 dân của quốc gia c tại tuần t. Điều kiện kép bảo đảm cảnh báo chỉ kích hoạt với những đợt tăng có quy mô dịch tễ thực sự.",
    )

    add_prose(
        doc,
        "Mô hình XGBoost được huấn luyện trên 18 đặc trưng nhân quả chỉ tính từ thông tin có mặt tại thời điểm t trở về trước, chia thành năm nhóm ý nghĩa "
        "gồm nhóm cường độ và độ trễ ca mắc (4 biến), nhóm động học vận tốc – gia tốc và độ biến động trượt 4 tuần (5 biến), nhóm áp lực tử vong và CFR "
        "(3 biến), nhóm miễn dịch cộng đồng theo độ phủ vắc-xin (2 biến) cùng nhóm bối cảnh mùa vụ sin/cos, xu hướng toàn cầu và nhãn cụm K-Means (4 biến). "
        "Để triệt tiêu rò rỉ dữ liệu thời gian (temporal leakage), tập dữ liệu được chia nghiêm ngặt theo trục thời gian bằng kỹ thuật Purged Time Split: "
        "80% giai đoạn đầu (44.520 mẫu) dùng huấn luyện, chèn khoảng trống loại bỏ đúng H = 2 tuần ở biên chia để nhãn tương lai của tập huấn luyện không "
        "tràn sang tập kiểm thử, rồi đánh giá độc lập trên 20% giai đoạn sau (11.006 mẫu từ 27/03/2023 đến 05/08/2024). Nhằm xử lý mất cân bằng lớp của "
        "sự kiện bùng phát hiếm, mô hình áp dụng trọng số lớp scale_pos_weight và tối ưu ngưỡng quyết định theo F1 trên tập thẩm định (đạt ngưỡng báo động "
        "64%). Ngoài ra, kiểm định loại trừ (Ablation Study) bỏ hoàn toàn biến cluster_id cho ROC-AUC = 0,926 và PR-AUC = 0,264, chứng minh kết quả hoàn "
        "toàn không bị ảnh hưởng bởi rò rỉ thông tin từ phân cụm.",
    )

    # Phương trình (6.6): Phân rã giải thích cục bộ TreeSHAP
    add_omml_equation(
        doc,
        m_op("logit")
        + m_d(m_r("p") + m_d(m_r("x")))
        + m_op(" = ")
        + m_op("ln")
        + m_d(m_f(m_r("p") + m_d(m_r("x")), m_op("1 − ") + m_r("p") + m_d(m_r("x"))))
        + m_op(" = ")
        + m_sub(m_r("ϕ"), m_op("0"))
        + m_op(" + ")
        + m_sum(m_r("j") + m_op(" = 1"), m_op("18"), m_sub(m_r("ϕ"), m_r("j")) + m_d(m_r("x"))),
        "6.6",
        "Trong đó ϕ₀ là giá trị kỳ vọng nền của mô hình và ϕⱼ(x) là đóng góp TreeSHAP chính xác (đơn vị log-odds) của đặc trưng thứ j cho riêng quốc gia x: ϕⱼ > 0 đẩy nguy cơ bùng phát tăng lên và ϕⱼ < 0 kéo nguy cơ giảm xuống.",
    )

    add_table(
        doc,
        "Đối sánh hiệu năng 3 mô hình cảnh báo sớm trên 11.006 mẫu kiểm thử Purged Time Split",
        ["Mô hình dự báo", "ROC-AUC", "PR-AUC (Lớp hiếm)", "F1-Score", "Recall", "Precision"],
        [
            ["XGBoost (Cây tăng cường — Mô hình chính)", "0,925", "0,270", "0,356", "0,663", "0,244"],
            ["XGBoost Ablation (Bỏ biến cluster_id)", "0,926", "0,264", "0,351", "0,654", "0,240"],
            ["Hồi quy Logistic (Logistic Regression)", "0,876", "0,165", "0,282", "0,750", "0,173"],
            ["Luật ngưỡng cơ sở (Tăng ≥ 25%/tuần)", "0,728", "0,070", "0,161", "0,347", "0,104"],
        ],
        [5.5, 2.0, 2.8, 2.0, 2.0, 2.0],
    )

    add_prose(
        doc,
        "Bảng 6.5 khẳng định ưu thế rõ rệt của XGBoost: trên bài toán sự kiện hiếm, chỉ số PR-AUC đạt 0,270 (gấp gần bốn lần luật ngưỡng cơ sở 0,070 và "
        "cao hơn 63% so với Hồi quy Logistic 0,165), trong khi ROC-AUC đạt 0,925. Ba nhóm yếu tố đóng góp lớn nhất vào quyết định của mô hình là mức ca "
        "mắc hiện tại (17,98%), trung bình trượt 4 tuần (12,64%) và tốc độ tăng trưởng 1–2 tuần (20,44%). Nhờ phân rã TreeSHAP theo phương trình (6.6), "
        "mỗi cảnh báo quốc gia trên bảng xếp hạng đều tự động hiển thị ba yếu tố quyết định bằng tiếng Việt (ví dụ Romania đạt xác suất 85,8% do tốc độ "
        "tăng 2 tuần đóng góp +0,58, tốc độ tăng 1 tuần +0,54 và mức ca mắc hiện tại +0,44), giúp chuyên gia y tế thẩm định ngay tính hợp lý của cảnh báo.",
    )

    add_h2(doc, "6.4. Khai phá luật kết hợp dịch tễ trên hồ sơ bệnh nhân CDC (Apriori)")
    add_prose(
        doc,
        "Trên dữ liệu bệnh nhân ẩn danh do luồng CDC đồng bộ về kho dữ liệu, mô-đun patient_association_rules.py nối bảng dim_patient với fact_vaccination "
        "qua khóa giả danh patient_id để rời rạc hóa mỗi hồ sơ thành một giỏ giao dịch năm chiều gồm nhóm tuổi, giới tính, bệnh nền mạn tính, số mũi tiêm "
        "(0, 1, 2 hoặc ≥ 3 mũi) và loại vắc-xin chính, hướng tới kết cục sức khỏe ở vế phải. Thuật toán Apriori trích lọc 40 quy luật mạnh nhất thỏa mãn "
        "đồng thời Support ≥ 1,5%, Confidence ≥ 45% và Lift ≥ 1,25.",
    )

    # Phương trình (6.7): Support, Confidence, Lift & Conviction
    add_omml_equation(
        doc,
        m_op("Conf")
        + m_d(m_r("X") + m_op(" ⇒ ") + m_r("Y"))
        + m_op(" = ")
        + m_f(m_r("P") + m_d(m_r("X") + m_op(" ∩ ") + m_r("Y")), m_r("P") + m_d(m_r("X")))
        + m_op(" ,     ")
        + m_op("Lift")
        + m_d(m_r("X") + m_op(" ⇒ ") + m_r("Y"))
        + m_op(" = ")
        + m_f(m_r("P") + m_d(m_r("X") + m_op(" ∩ ") + m_r("Y")), m_r("P") + m_d(m_r("X")) + m_op(" · ") + m_r("P") + m_d(m_r("Y")))
        + m_op(" ,     ")
        + m_op("Conv")
        + m_op(" = ")
        + m_f(m_op("1 − ") + m_r("P") + m_d(m_r("Y")), m_op("1 − Conf") + m_d(m_r("X") + m_op(" ⇒ ") + m_r("Y"))),
        "6.7",
        "Trong đó độ nâng Lift > 1 khẳng định vế trái X làm tăng xác suất xuất hiện kết cục Y vượt trội so với mức nền ngẫu nhiên, còn Conviction đo độ tin cậy chống lại giả thuyết độc lập.",
    )

    add_table(
        doc,
        "Các luật kết hợp dịch tễ có Độ nâng (Lift) cao nhất khai phá từ 1.520 hồ sơ bệnh nhân CDC",
        ["Hạng", "Tổ hợp điều kiện (Vế trái) ⇒ Kết cục sức khỏe", "Support (%)", "Confidence (%)", "Lift", "Conviction"],
        [
            ["1", "Bệnh nền: Tiểu đường + Chưa tiêm (0 mũi) ⇒ Dương tính COVID-19", "1,58%", "82,8%", "2,96x", "4,18"],
            ["2", "Giới tính: Nam + Chưa tiêm (0 mũi) + Tuổi ≥ 60 ⇒ Dương tính COVID-19", "1,64%", "78,1%", "2,79x", "3,20"],
            ["3", "Bệnh nền: Tăng huyết áp + Mới tiêm 1 mũi ⇒ Dương tính COVID-19", "2,04%", "73,8%", "2,64x", "2,75"],
            ["4", "Chưa tiêm (0 mũi) + Tuổi ≥ 60 ⇒ Dương tính COVID-19", "2,50%", "70,4%", "2,52x", "2,43"],
            ["5", "Bệnh nền: Tiểu đường + Tuổi 40–59 ⇒ Dương tính COVID-19", "1,64%", "65,8%", "2,35x", "2,11"],
            ["6", "Bệnh nền: Tiểu đường + Giới tính: Nam ⇒ Dương tính COVID-19", "3,09%", "65,3%", "2,33x", "2,07"],
        ],
        [1.1, 7.6, 2.0, 2.2, 1.5, 1.9],
    )

    add_prose(
        doc,
        "Những quy luật rút trích ở Bảng 6.6 phác họa rõ hiệu ứng cộng hưởng giữa bệnh nền chuyển hóa/tim mạch với tình trạng thiếu miễn dịch vắc-xin: "
        "bệnh nhân tiểu đường chưa tiêm mũi nào có xác suất dương tính lên tới 82,8% (cao gấp 2,96 lần mặt bằng chung của tập bệnh nhân, độ thuyết phục "
        "4,18); nhóm nam giới cao tuổi chưa tiêm đạt 78,1% (Lift 2,79x) và nhóm tăng huyết áp mới tiêm một mũi đạt 73,8% (Lift 2,64x). Ngược lại, các tổ "
        "hợp đã tiêm đủ từ hai mũi trở lên gắn chặt với trạng thái ổn định và khỏi bệnh, khẳng định cơ sở dữ liệu phục vụ sàng lọc ưu tiên tiêm nhắc lại.",
    )

    add_h2(doc, "6.5. Phát hiện bất thường kép: Isolation Forest và bộ dò ổ dịch Kafka")
    add_prose(
        doc,
        "Hệ thống giải quyết bài toán phát hiện bất thường ở cả hai cấp độ thời gian. Trên toàn bộ 56.477 quan sát tuần – quốc gia lịch sử, mô-đun "
        "covid_anomaly_detection.py vận hành thuật toán Isolation Forest gồm 200 cây cô lập (tỷ lệ dị thường contamination = 2%) trên năm chiều đặc trưng "
        "gồm log ca mắc, log tử vong, Z-score ca mắc nội quốc gia, Z-score tử vong nội quốc gia và tỷ lệ CFR tuần. Những tuần có số bước chia trung bình "
        "E(h(x)) nhỏ bất thường sẽ nhận điểm dị thường s(x, n) tiệm cận 1.",
    )

    # Phương trình (6.8): Điểm bất thường Isolation Forest
    add_omml_equation(
        doc,
        m_r("s")
        + m_d(m_r("x") + m_op(", ") + m_r("n"))
        + m_op(" = ")
        + m_sup(m_op("2"), m_op("−") + m_f(m_r("E") + m_d(m_r("h") + m_d(m_r("x"))), m_r("c") + m_d(m_r("n")))),
        "6.8",
        "Trong đó h(x) là độ sâu đường đi từ gốc đến nút lá cô lập quan sát x trong từng cây phân hoạch ngẫu nhiên và c(n) là độ sâu trung bình lý thuyết của cây tìm kiếm nhị phân có n nút dùng để chuẩn hóa.",
    )

    add_prose(
        doc,
        "Kết quả phân loại hậu nghiệm 1.130 tuần bất thường của Isolation Forest mang lại giá trị làm sạch tri thức rất thiết thực: có tới 570 tuần "
        "(50,4%) thuộc nhóm nhiễu dồn hoặc hiệu chỉnh báo cáo do các quốc gia cộng dồn số liệu sau kỳ nghỉ lễ, 532 tuần (47,1%) thuộc nhóm tử vong tăng "
        "dị thường có CFR vượt ngưỡng và chỉ 28 tuần (2,5%) là đột biến ca mắc cục bộ thực sự. Song song ở tầng trực tuyến, lớp StreamingOutbreakDetector "
        "trong cdc/consumer.py duy trì cửa sổ trượt 300 giây bằng cấu trúc deque với độ phức tạp O(1) cho mỗi sự kiện CONFIRMED_COVID trực tuyến (loại "
        "trừ sự kiện snapshot 'r'). Khi số ca dương tính trong cửa sổ tại một tỉnh đạt tối thiểu 8 ca, bộ dò tính chỉ số lệch chuẩn không gian Z-Score "
        "so với nền trung bình các tỉnh còn lại:",
    )

    # Phương trình (6.9): Streaming Z-Score trên luồng Kafka CDC
    add_omml_equation(
        doc,
        m_r("Z")
        + m_op(" = ")
        + m_f(m_sub(m_r("N"), m_r("p")) + m_op(" − ") + m_sub(m_r("μ"), m_op("nền")), m_op("max") + m_d(m_op("1, ") + m_rad(m_sub(m_r("μ"), m_op("nền")) + m_op(" + 1")))),
        "6.9",
        "Trong đó N_p là số ca dương tính tại tỉnh p trong cửa sổ trượt 300 giây và μ_nền là số ca trung bình của các tỉnh còn lại trong cùng khung thời gian. Khi bơm 8 ca dương tính tại Hà Nội với nền tỉnh khác bằng 1,0, hệ thống tính ra Z = 4,95 (CẢNH BÁO CAO) và đẩy cảnh báo vào DWH sau dưới 3 giây.",
    )

    add_table(
        doc,
        "Đối chiếu hai cơ chế phát hiện bất thường Batch (Isolation Forest) và Streaming (Kafka Z-Score)",
        ["Tiêu chí so sánh", "Isolation Forest (Batch Lịch sử)", "StreamingOutbreakDetector (Kafka Realtime)"],
        [
            ["Nguồn dữ liệu & Phạm vi", "56.477 tuần – quốc gia OWID (2020–08/2024).", "Sự kiện CONFIRMED_COVID trực tuyến từ MySQL OLTP."],
            ["Thuật toán & Không gian", "200 cây cô lập trên 5 chiều đặc trưng dịch tễ.", "Cửa sổ trượt 300 giây (deque O(1)) + Poisson Z-Score."],
            ["Độ trễ phát hiện", "Theo chu kỳ chạy DAG Airflow (phút / ngày).", "Tức thời dưới 3 giây kể từ khi commit trên MySQL."],
            ["Kết quả thực nghiệm", "1.130 tuần dị thường (570 nhiễu, 532 tử vong, 28 đột biến).", "Cụm 8 ca Hà Nội → Z-Score = 4,95 (CẢNH BÁO CAO)."],
        ],
        [3.6, 6.4, 6.3],
    )

    # ==========================================================================
    # CHƯƠNG 7: TRỰC QUAN HÓA BI TRÊN APACHE SUPERSET VÀ CỔNG TƯƠNG TÁC AI
    # ==========================================================================
    add_h1(doc, "CHƯƠNG 7: TRỰC QUAN HÓA BI TRÊN APACHE SUPERSET VÀ CỔNG TƯƠNG TÁC AI", page_break=True)

    add_h2(doc, "7.1. Tự động hóa khởi tạo tầng BI qua REST API và quy ước màu sắc ngữ nghĩa")
    add_prose(
        doc,
        "Toàn bộ tầng trực quan hóa trên Apache Superset (cổng 8089) được quản trị dưới dạng mã nguồn thông qua kịch bản scripts/init_superset_dashboards.py "
        "giao tiếp trực tiếp với Superset REST API. Kịch bản tự động đăng ký kết nối kho dữ liệu Health DWH, đồng bộ từ điển hơn 160 nhãn hiển thị tiếng "
        "Việt cho toàn bộ 17 Dataset Views, khởi tạo 28 biểu đồ và dàn trang trên hệ lưới 12 cột cho bốn cụm bảng điều khiển. Xuyên suốt cả bốn bảng điều "
        "khiển Superset lẫn bốn phân hệ của Cổng tương tác AI, hệ thống áp dụng thống nhất một bảng màu ngữ nghĩa dịch tễ: màu xanh ngọc biểu thị trạng "
        "thái an toàn và ổn định, màu vàng hổ phách biểu thị mức trung bình hoặc cần theo dõi, màu cam biểu thị pha tăng tốc cảnh báo và màu đỏ biểu thị "
        "mức nguy cơ cao, đỉnh dịch hoặc ca dương tính.",
    )

    add_table(
        doc,
        "Ánh xạ 4 Cụm Dashboard Apache Superset và Cổng Tương tác AI tới bài toán nghiệp vụ",
        ["Phân hệ giao diện", "Quy mô", "Câu hỏi nghiệp vụ trọng tâm trả lời"],
        [
            ["Cụm Dashboard 1 (Superset)", "4 biểu đồ", "Thế giới chia thành mấy vùng dịch K-Means và chênh lệch tử vong giữa các cụm ra sao?"],
            ["Cụm Dashboard 2 (Superset)", "8 biểu đồ", "Cơ sở toán học chọn K = 4, hình thái PCA 2D và xác suất chuyển cụm Markov / Dwell Time?"],
            ["Cụm Dashboard 3 (Superset)", "7 biểu đồ", "Quốc gia nào có nguy cơ bùng phát sau 2 tuần, lý do TreeSHAP và 1.130 tuần bất thường là gì?"],
            ["Cụm Dashboard 4 (Superset)", "9 biểu đồ", "Tình hình bệnh nhân ẩn danh/tiêm chủng CDC, luật Apriori nào mạnh nhất và ổ dịch Kafka ở đâu?"],
            ["Cổng Tương tác AI (:8501)", "4 Tab động", "Nếu thay đổi tốc độ tăng ca hay độ phủ vắc-xin thì xác suất XGBoost, TreeSHAP và Markov đổi ra sao?"],
        ],
        [4.2, 2.2, 9.9],
    )

    add_h2(doc, "7.2. Cụm Dashboard 1: Tổng quan phân cụm dịch tễ COVID-19 toàn cầu")
    add_prose(
        doc,
        "Cụm Dashboard 1 (covid19-kmeans-clusters) gồm bốn biểu đồ đóng vai trò trang tổng quan điều hành cho toàn bộ 56.477 quan sát tuần – quốc gia. "
        "Hàng trên kết hợp biểu đồ bong bóng (trục hoành là ca mắc trung bình/100.000 dân, trục tung là tử vong trung bình/100.000 dân và bán kính theo "
        "dân số) với biểu đồ vòng tỷ trọng thời gian của bốn cụm. Hàng dưới đặt biểu đồ cột ghép nhân hệ số 50 cho tỷ lệ tử vong cạnh bảng tổng hợp định "
        "lượng, giúp nhận diện ngay khoảng cách tử vong giữa pha chớm bùng phát Cụm 2 (0,39 ca tử vong/100k dân) và pha đỉnh dịch Cụm 3 (4,14/100k dân).",
    )
    add_figure(
        doc,
        shots_dir / "d1_full.png",
        "Ảnh chụp thực tế Cụm Dashboard 1 — Tổng quan phân cụm dịch tễ COVID-19 toàn cầu (4 biểu đồ).",
        width_cm=16.0,
    )

    add_h2(doc, "7.3. Cụm Dashboard 2: Đánh giá số cụm K, không gian PCA 2D và chuỗi Markov")
    add_prose(
        doc,
        "Cụm Dashboard 2 (covid19-kmeans-mining) gồm tám biểu đồ chia ba phân khu nhằm giải trình đầy đủ cơ sở toán học của K-Means và chuỗi Markov. "
        "Phân khu một hiển thị đồ thị khuỷu tay Inertia cùng biểu đồ kép Silhouette và Davies–Bouldin trên dải K = 2..8. Phân khu hai chiếu các cụm lên "
        "mặt phẳng PCA hai chiều, cho thấy đám mây màu cam tách vọt lên phía trên trục tung biến động, đi kèm biểu đồ cơ cấu tỷ trọng, bảng hồ sơ thống "
        "kê tự sinh và chuỗi diễn biến ca mắc theo năm tái hiện sắc nét các đợt sóng Delta 2021 và Omicron đầu năm 2022.",
    )
    add_figure(
        doc,
        shots_dir / "d2_part12.png",
        "Ảnh chụp thực tế Cụm Dashboard 2 (Phần 1 và Phần 2) — Kiểm định K = 2..8, bản đồ PCA 2D, hồ sơ cụm và diễn biến theo năm.",
        width_cm=16.0,
    )
    add_prose(
        doc,
        "Phân khu ba của Cụm Dashboard 2 đặt cạnh nhau biểu đồ cột chồng 100% ma trận xác suất chuyển cụm Markov và bảng thời gian lưu trú liên tục "
        "(Dwell Time). Cách sắp xếp song song giúp người xem đối chiếu tức thì trạng thái quá độ ngắn của Cụm 2 (giữ cụm 1,95%, trung bình 1,02 tuần) "
        "với tính bền bỉ của vùng khủng hoảng Cụm 3 (giữ cụm 82,30%, trung bình 5,65 tuần liên tiếp).",
    )
    add_figure(
        doc,
        shots_dir / "d2_part3.png",
        "Ảnh chụp thực tế Cụm Dashboard 2 (Phần 3) — Ma trận xác suất chuyển dịch Markov (%) và bảng Dwell Time.",
        width_cm=16.0,
    )

    add_h2(doc, "7.4. Cụm Dashboard 3: Cảnh báo sớm XGBoost + TreeSHAP và Isolation Forest")
    add_prose(
        doc,
        "Cụm Dashboard 3 (covid19-early-warning) gồm bảy biểu đồ kết nối trực tiếp vào đầu ra của XGBoost và Isolation Forest. Phân khu một gồm bản đồ "
        "thế giới theo mã quốc gia ISO-3 tô màu cường độ theo xác suất bùng phát hai tuần tới đi kèm biểu đồ vòng phân bổ ba mức cảnh báo. Phân khu hai "
        "trình bày biểu đồ so sánh năm chỉ số đánh giá của ba mô hình trên tập kiểm thử Purged Time Split cùng biểu đồ xếp hạng mười đặc trưng dịch tễ "
        "ảnh hưởng lớn nhất.",
    )
    add_figure(
        doc,
        shots_dir / "d3_part12.png",
        "Ảnh chụp thực tế Cụm Dashboard 3 (Phần 1 và Phần 2) — Bản đồ cảnh báo sớm 2 tuần tới, đối sánh 3 mô hình và Top 10 đặc trưng.",
        width_cm=16.0,
    )
    add_prose(
        doc,
        "Bảng xếp hạng toàn chiều ngang ngay bên dưới liệt kê các quốc gia có nguy cơ bùng phát cao nhất tại kỳ dự báo mới nhất (tuần đầu tháng 08/2024 "
        "theo mốc dữ liệu OWID) kèm cột giải thích cục bộ TreeSHAP cho từng quốc gia. Phân khu ba kết thúc bằng biểu đồ vòng phân loại 1.130 tuần dị "
        "thường của Isolation Forest và bảng tra cứu chi tiết điểm bất thường cùng câu diễn giải tiếng Việt tự động.",
    )
    add_figure(
        doc,
        shots_dir / "d3_part3.png",
        "Ảnh chụp thực tế Cụm Dashboard 3 — Bảng xếp hạng quốc gia kèm giải thích TreeSHAP và Phần 3 Isolation Forest.",
        width_cm=16.0,
    )

    add_h2(doc, "7.5. Cụm Dashboard 4: Giám sát CDC ẩn danh, luật Apriori và ổ dịch Kafka")
    add_prose(
        doc,
        "Cụm Dashboard 4 (covid19-cdc-patients-vaccination) gồm chín biểu đồ kết nối trực tiếp với các bảng vận hành do luồng CDC đồng bộ theo thời gian "
        "thực. Phân khu đầu tiên hiển thị hai thẻ KPI tổng hồ sơ bệnh nhân ẩn danh (1.520) và tổng mũi tiêm ghi nhận tức thời (2.910), theo sau là biểu "
        "đồ tình trạng sức khỏe theo nhóm tuổi, cơ cấu bệnh nền mạn tính, số lượt tiêm theo từng loại vắc-xin và bảng thống kê ca dương tính cùng bệnh "
        "nền theo từng tỉnh, thành phố Việt Nam.",
    )
    add_figure(
        doc,
        shots_dir / "d4_part1.png",
        "Ảnh chụp thực tế Cụm Dashboard 4 (Phần 1) — KPI thời gian thực CDC, phân bố nhóm tuổi, bệnh nền, vắc-xin và tỉnh/thành phố.",
        width_cm=16.0,
    )
    add_prose(
        doc,
        "Phân khu thứ hai trình bày biểu đồ cột kép Top 10 luật kết hợp có Độ nâng Lift cao nhất đặt cạnh bảng tra cứu đầy đủ 40 luật Apriori. Phân khu "
        "thứ ba hiển thị bảng cảnh báo ổ dịch bất thường thời gian thực từ luồng Kafka CDC, cập nhật tức thời các cụm ca dương tính vượt ngưỡng Z-Score "
        "trong cửa sổ trượt 300 giây như kịch bản tại Hà Nội (8 ca dương tính, Z-Score = 4,95).",
    )
    add_figure(
        doc,
        shots_dir / "d4_part23.png",
        "Ảnh chụp thực tế Cụm Dashboard 4 (Phần 2 và Phần 3) — Top 10 & bảng luật Apriori cùng bảng cảnh báo ổ dịch Kafka CDC.",
        width_cm=16.0,
    )

    add_h2(doc, "7.6. Cổng Tương tác AI và Giám sát Dịch tễ COVID-19 (Streamlit Portal)")
    add_prose(
        doc,
        "Vượt khỏi giới hạn báo cáo tĩnh, Cổng Tương tác AI chạy tại địa chỉ http://localhost:8501 (portal/app.py) kết nối chế độ chỉ đọc tới kho dữ liệu "
        "PostgreSQL và nạp trực tiếp tệp mô hình early_warning_model.pkl vào bộ nhớ RAM. Biểu ngữ báo động đỏ đầu trang tự động phản ánh cảnh báo ổ dịch "
        "mới nhất từ luồng Kafka theo múi giờ Việt Nam. Tại Tab 1, người dùng kéo bảy tham số giả định dịch tễ để hệ thống tái tạo vector 18 đặc trưng, "
        "suy luận xác suất bùng phát sau hai tuần bằng XGBoost và cập nhật tức thời biểu đồ ngang TreeSHAP tám đặc trưng quan trọng nhất mà không làm "
        "thay đổi dữ liệu gốc trong kho.",
    )
    add_figure(
        doc,
        shots_dir / "ai_tab1.png",
        "Cổng Tương tác AI (:8501) — Biểu ngữ báo động đỏ Kafka CDC và Tab 1 mô phỏng kịch bản What-If trên XGBoost + TreeSHAP.",
        width_cm=15.8,
    )
    add_prose(
        doc,
        "Tại Tab 2, bác sĩ chọn hồ sơ bệnh nhân năm chiều để thuật toán khớp tập con tiền đề đối chiếu với tập luật Apriori và bật cảnh báo nguy cơ cá "
        "nhân kèm khuyến nghị lâm sàng. Tại Tab 3, người dùng khảo sát quỹ đạo chuyển cụm lịch sử của hơn 200 quốc gia (mặc định Việt Nam) có phủ dấu X "
        "đỏ cho các tuần bất thường Isolation Forest, đồng thời kéo thanh trượt dự phóng ma trận chuỗi Markov P^k cho từ 1 đến 16 tuần tới. Tại Tab 4, "
        "người quản trị giám sát tập trung cả cảnh báo ổ dịch Kafka theo giờ Việt Nam lẫn bộ lọc tương tác khảo sát 200 tuần dị thường toàn cầu.",
    )
    add_figure(
        doc,
        shots_dir / "ai_tab2.png",
        "Cổng Tương tác AI (:8501) — Tab 2 tra cứu nguy cơ cá nhân đối chiếu trực tiếp tập luật kết hợp Apriori.",
        width_cm=15.8,
    )
    add_figure(
        doc,
        shots_dir / "ai_tab3.png",
        "Cổng Tương tác AI (:8501) — Tab 3 quỹ đạo phân cụm lịch sử Việt Nam tích hợp Isolation Forest và dự phóng Markov.",
        width_cm=15.8,
    )
    add_figure(
        doc,
        shots_dir / "ai_tab4.png",
        "Cổng Tương tác AI (:8501) — Tab 4 trung tâm giám sát bất thường kép kết hợp Kafka CDC và Isolation Forest.",
        width_cm=15.8,
    )

    # ==========================================================================
    # CHƯƠNG 8: KIỂM THỬ VÀ ĐÁNH GIÁ HỆ THỐNG
    # ==========================================================================
    add_h1(doc, "CHƯƠNG 8: KIỂM THỬ VÀ ĐÁNH GIÁ HỆ THỐNG", page_break=True)

    add_h2(doc, "8.1. Kiểm thử tích hợp End-to-End và kết quả đo đạc thực nghiệm")
    add_prose(
        doc,
        "Hệ thống được thẩm định qua ba lớp kiểm thử gồm kiểm thử khởi tạo container, kiểm thử tích hợp xuyên tầng dữ liệu (Batch ETL và Streaming CDC) "
        "và đối soát độ khớp số liệu giữa 28 biểu đồ Superset, bốn phân hệ Cổng AI với truy vấn gốc trong PostgreSQL. Thực nghiệm trên máy tính cá nhân "
        "chạy Windows WSL2 cho thấy cả 11 container duy trì trạng thái khỏe mạnh trong khoảng 5–7 GB RAM, một lượt chạy trọn vẹn đường ống Batch và năm "
        "mô hình học máy hoàn tất trong 2–3 phút, độ trễ đồng bộ một sự kiện CDC từ MySQL sang PostgreSQL đạt 0,78 giây và tổng thời gian phát hiện cụm "
        "8 ca dương tính tại Hà Nội cho tới khi bật biểu ngữ báo động đỏ trên Cổng AI đạt dưới 3 giây.",
    )

    add_table(
        doc,
        "Tổng hợp kịch bản kiểm thử tích hợp End-to-End và chỉ số đo đạc thực nghiệm",
        ["Hạng mục kiểm thử", "Kịch bản thực hiện", "Kết quả đo đạc & Xác nhận"],
        [
            ["Khởi tạo hạ tầng & Migration", "Chạy docker compose up --build -d trên môi trường sạch.", "11/11 containers khỏe mạnh, 17 Views DWH tự động khởi tạo."],
            ["Luồng Batch & Tính lũy đẳng", "Chạy lặp lại DAG health_data_pipeline hai lần liên tiếp.", "Nạp đủ 393.903 dòng OWID, 21.870 dòng WHO, không trùng dòng."],
            ["Đồng bộ CDC & Ẩn danh PII", "Chèn, sửa, xóa bệnh nhân kèm full_name/citizen_hash.", "Đồng bộ trong 0,78 giây; dwh.dim_patient không lưu trường PII."],
            ["Cảnh báo ổ dịch trực tuyến", "Chạy demo_realtime_outbreak.ps1 bơm 8 ca dương tính Hà Nội.", "Phát hiện Z-Score = 4,95 sau < 3 giây; bật Banner đỏ trên :8501."],
            ["Trực quan hóa & Suy luận AI", "Khởi tạo Superset REST API và thử kéo thanh trượt What-If.", "28/28 biểu đồ chạy không lỗi; TreeSHAP & Markov cập nhật tức thì."],
        ],
        [3.6, 5.7, 7.0],
    )

    add_h2(doc, "8.2. Kiểm thử đơn vị tự động (28/28 Unit Tests) và kiểm chứng chống rò rỉ")
    add_prose(
        doc,
        "Bên cạnh kiểm thử tích hợp toàn hệ thống, mã nguồn xử lý CDC và năm mô-đun khai phá dữ liệu được kiểm chứng bằng bộ 28 bài kiểm thử đơn vị tự "
        "động chạy thường xuyên trên Python và container Airflow. Bộ kiểm thử bảo đảm tính đúng đắn ở mức hàm đối với từng cơ chế kỹ thuật trọng yếu "
        "từ ẩn danh hóa PII, giữ chỗ khóa ngoại Placeholder, cửa sổ trượt 300 giây, chuẩn hóa nhãn cụm chống tráo mã, tính tổng xác suất hàng bằng 1 của "
        "ma trận Markov cho tới khoảng trống purge 2 tuần chống rò rỉ tương lai của XGBoost.",
    )

    add_table(
        doc,
        "Phân bổ 28 bài kiểm thử đơn vị tự động theo từng phân hệ mã nguồn",
        ["Tệp kiểm thử đơn vị", "Số lượng", "Nội dung xác minh trọng tâm", "Trạng thái"],
        [
            ["cdc/test_consumer.py", "11 tests", "Cắt bỏ PII, Placeholder lệch thứ tự, UPSERT/DELETE, StreamingOutbreakDetector (300s, Z-Score, cooldown).", "11/11 PASS"],
            ["airflow/tests/test_weekly_covid_kmeans.py", "5 tests", "Tiền xử lý /100k & log1p, đánh giá K = 2..8, PCA 2D và tự sinh nhãn chống tráo cụm.", "5/5 PASS"],
            ["airflow/tests/test_covid_early_warning.py", "5 tests", "18 đặc trưng nhân quả, Purged Time Split 2 tuần, Ablation và trích xuất TreeSHAP.", "5/5 PASS"],
            ["airflow/tests/test_markov_and_apriori.py", "4 tests", "Tổng hàng ma trận Markov bằng 1, tính Dwell Time và sàng lọc Lift/Confidence Apriori.", "4/4 PASS"],
            ["airflow/tests/test_covid_anomaly_detection.py", "3 tests", "Chấm điểm Isolation Forest 5 chiều và phân loại 3 nhóm dị thường kèm diễn giải tiếng Việt.", "3/3 PASS"],
        ],
        [5.2, 1.8, 7.3, 2.0],
    )

    # ==========================================================================
    # CHƯƠNG 9: KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN (DUY NHẤT KẾT LUẬN CUỐI CÙNG)
    # ==========================================================================
    add_h1(doc, "CHƯƠNG 9: KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN", page_break=True)

    add_h2(doc, "9.1. Kết quả đạt được")
    add_prose(
        doc,
        "Đề tài đã xây dựng và vận hành hoàn chỉnh một nền tảng dữ liệu đa nguồn kết hợp khai phá dữ liệu dịch tễ COVID-19 khép kín từ khâu thu thập đến "
        "trực quan hóa hỗ trợ ra quyết định. Về hạ tầng và kỹ thuật dữ liệu, hệ thống đóng gói gọn nhẹ 11 dịch vụ trên Docker Compose, phối hợp nhịp nhàng "
        "luồng Batch ETL (Apache Airflow và MinIO Data Lake S3) với luồng Streaming Log-based CDC (MySQL Binlog, Debezium và Apache Kafka) đổ chung về "
        "kho dữ liệu Snowflake trên PostgreSQL 15. Nhờ nguyên tắc phân tách chủ quyền ghi Single-Writer, bảng lịch khóa tất định YYYYMMDD, cơ chế giữ "
        "chỗ Placeholder Dimension và PostgreSQL MVCC, hai luồng dữ liệu vận hành đồng thời hoàn toàn không xung đột, đồng thời bảo vệ nghiêm ngặt dữ "
        "liệu định danh cá nhân ngay từ tầng thu thập.",
    )
    add_prose(
        doc,
        "Về khai phá dữ liệu và trình diễn tri thức, hệ thống tích hợp đồng bộ năm trụ cột phân tích định lượng gồm phân cụm K-Means kết hợp kiểm định "
        "K = 2..8 và PCA 2D, chuỗi chuyển dịch cụm Markov và thời gian lưu trú Dwell Time, cảnh báo sớm bùng phát trước hai tuần bằng XGBoost (ROC-AUC "
        "= 0,925, PR-AUC = 0,270 trên tập kiểm thử Purged Time Split) kèm giải thích cục bộ TreeSHAP, khai phá 40 luật kết hợp Apriori trên dữ liệu bệnh "
        "nhân ẩn danh (độ nâng Lift đạt tới 2,96x) và phát hiện bất thường kép kết hợp Isolation Forest (1.130 tuần dị thường) với bộ dò ổ dịch trực "
        "tuyến trên Kafka (độ trễ dưới 3 giây). Toàn bộ kết quả được trình bày trực quan trên 4 cụm Dashboard Việt hóa của Apache Superset (17 Datasets, "
        "28 biểu đồ khởi tạo tự động qua REST API) cùng Cổng Tương tác AI Streamlit cho phép mô phỏng kịch bản What-If trực tiếp trên mô hình học máy thật.",
    )

    add_h2(doc, "9.2. Ý nghĩa thực tiễn")
    add_prose(
        doc,
        "Kiến trúc nền tảng và quy trình khai phá dữ liệu của đề tài mang tính tổng quát cao, sẵn sàng áp dụng cho công tác giám sát nhiều bệnh truyền "
        "nhiễm theo mùa khác như cúm mùa, sốt xuất huyết hay tay chân miệng. Việc kết hợp giữa kho dữ liệu chuẩn hóa, các mô hình dự báo bạch hóa bằng "
        "TreeSHAP và năng lực mô phỏng kịch bản tương tác trực tiếp giúp thu hẹp khoảng cách giữa mô hình học máy với hoạt động điều phối y tế thực tế "
        "tại các bệnh viện và trung tâm kiểm soát bệnh tật.",
    )

    add_h2(doc, "9.3. Hướng nghiên cứu và mở rộng")
    add_prose(
        doc,
        "Trên nền tảng chuẩn S3 và hàng đợi phân tán Apache Kafka sẵn có, hệ thống có thể mở rộng theo ba định hướng chính. Thứ nhất, chuyển dịch tầng "
        "xử lý lô sang Apache Spark hoặc Apache Flink kết hợp định dạng bảng mở Apache Iceberg nhằm xây dựng kiến trúc Lakehouse đáp ứng dữ liệu quy mô "
        "hàng trăm triệu bản ghi. Thứ hai, mở rộng bài toán dự báo bằng các mô hình chuỗi thời gian đa biến và mạng học sâu không gian – thời gian nhằm "
        "dự báo định lượng trực tiếp nhu cầu giường hồi sức và vật tư y tế tại từng địa phương. Thứ ba, mở rộng cụm Debezium đa connector để kết nối đồng "
        "thời nhiều cơ sở dữ liệu bệnh viện tuyến tỉnh và tích hợp kênh gửi cảnh báo tự động theo thời gian thực qua email hoặc tin nhắn cho đội ngũ trực "
        "ban dịch tễ.",
    )

    # ==========================================================================
    # TÀI LIỆU THAM KHẢO
    # ==========================================================================
    add_h1(doc, "TÀI LIỆU THAM KHẢO", page_break=True)
    refs = [
        "[1] Kimball, R., & Ross, M. (2013). The Data Warehouse Toolkit: The Definitive Guide to Dimensional Modeling (3rd ed.). Wiley.",
        "[2] Han, J., Kamber, M., & Pei, J. (2011). Data Mining: Concepts and Techniques (3rd ed.). Morgan Kaufmann.",
        "[3] Kleppmann, M. (2017). Designing Data-Intensive Applications. O'Reilly Media.",
        "[4] Chen, T., & Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. Proceedings of the 22nd ACM SIGKDD Conference on Knowledge Discovery and Data Mining, 785–794.",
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
    # PHỤ LỤC: HƯỚNG DẪN TRIỂN KHAI VÀ VẬN HÀNH DEMO
    # ==========================================================================
    add_h1(doc, "PHỤ LỤC: HƯỚNG DẪN TRIỂN KHAI VÀ VẬN HÀNH DEMO", page_break=True)
    add_prose(
        doc,
        "Để khởi chạy toàn bộ nền tảng trên máy tính cài đặt Docker Desktop (Windows WSL2 hoặc Linux/macOS), người vận hành thực thi lệnh "
        "docker compose up --build -d tại thư mục gốc của kho mã nguồn và chờ các dịch vụ hoàn tất kiểm tra sức khỏe. Tiếp theo, truy cập giao diện quản "
        "trị Apache Airflow tại http://localhost:8081 (tài khoản admin / admin) để kích hoạt DAG health_data_pipeline nhằm tải dữ liệu vào MinIO, nạp kho "
        "dữ liệu PostgreSQL và huấn luyện đồng bộ cả năm mô hình khai phá dữ liệu. Khi DAG hoàn tất, thực thi lệnh python scripts/init_superset_dashboards.py "
        "để tự động khởi tạo 17 Datasets và 28 biểu đồ Việt hóa cho bốn cụm bảng điều khiển trên Apache Superset tại http://localhost:8089.",
    )
    add_prose(
        doc,
        "Để trình diễn trực tiếp luồng đồng bộ thời gian thực và phát hiện ổ dịch dưới 3 giây, người trình bày mở song song Cụm Dashboard 4 trên Superset "
        "và Cổng Tương tác AI tại http://localhost:8501, sau đó chạy kịch bản scripts/demo_realtime_outbreak.ps1 để chèn cụm ca dương tính mới vào MySQL "
        "OLTP. Ngay sau đó, hai thẻ KPI bệnh nhân và mũi tiêm tăng số liệu tức thì, bảng cảnh báo ổ dịch Kafka ghi nhận chỉ số Z-Score tương ứng và biểu "
        "ngữ báo động đỏ bật sáng trên đầu Cổng AI. Từ đây, người trình bày có thể kéo trực tiếp các thanh trượt mô phỏng What-If tại Tab 1, đối chiếu "
        "luật kết hợp Apriori tại Tab 2 và dự phóng chuỗi Markov tại Tab 3.",
    )

    doc.save(str(doc_path))
    print(
        f"[+] ĐÃ XUẤT BÁO CÁO HOÀN CHỈNH: {doc_path} ({doc_path.stat().st_size:,} bytes) | "
        f"Bảng SEQ={TBL_COUNTER}, Hình SEQ={FIG_COUNTER}, OMML Equations=9"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--doc", type=Path, default=DOC_PATH)
    parser.add_argument("--shots-dir", type=Path, default=Path("/shots"))
    parser.add_argument("--orig-media-dir", type=Path, default=Path("/orig_media"))
    args = parser.parse_args()
    build_report(args.doc, args.shots_dir, args.orig_media_dir)


if __name__ == "__main__":
    main()
