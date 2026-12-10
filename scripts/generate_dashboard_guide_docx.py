# -*- coding: utf-8 -*-
"""
Sinh tài liệu Word (.docx) đặc tả chuyên sâu & giới thiệu chi tiết:
  - Kiến trúc tầng ngữ nghĩa 17 DWH Views & cơ chế tự động hóa Việt hóa qua REST API
  - Đặc tả kỹ thuật, cấu hình SQL/Metric, bố cục lưới 12 cột và phân tích ý nghĩa dịch tễ
    cho toàn bộ 28 Biểu đồ thuộc 4 Cụm Dashboard Apache Superset (:8089)
  - Đặc tả cơ chế suy luận thời gian thực của 4 Phân hệ (Tabs) trên Cổng Tương tác AI (:8501)
  - Kịch bản dẫn dắt Demo liên thông trước Hội đồng bảo vệ đồ án
  - Nhúng trực tiếp bộ 11 ảnh chụp giao diện thực tế độ phân giải cao (2x Retina)

Đầu ra mặc định: baocao/GIOI_THIEU_DASHBOARD_VA_AI_PORTAL.docx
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
DEFAULT_OUTPUT = REPO_ROOT / "baocao" / "GIOI_THIEU_DASHBOARD_VA_AI_PORTAL.docx"
DEFAULT_SHOTS_DIR = Path(os.getenv("SCREENSHOT_TMP_DIR", "/shots"))

NAVY = RGBColor(0x1E, 0x3A, 0x8A)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
DARK = RGBColor(0x0F, 0x17, 0x2A)
SLATE = RGBColor(0x33, 0x41, 0x55)
MUTED = RGBColor(0x64, 0x74, 0x8B)
CRIMSON = RGBColor(0xB9, 0x1C, 0x1C)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


# ==============================================================================
# HÀM TIỆN ÍCH ĐỊNH DẠNG WORD (.DOCX) CHUẨN HỌC THUẬT PTIT
# ==============================================================================
def set_run_font(
    run,
    size_pt: float = 12.0,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = DARK,
    font_name: str = "Times New Roman",
) -> None:
    run.font.name = font_name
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
        rFonts.set(qn(attr), font_name)


def add_field(run, field_name: str) -> None:
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(
        r'<w:instrText %s xml:space="preserve"> %s </w:instrText>' % (nsdecls("w"), field_name)
    )
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.extend([fldChar1, instrText, fldChar2, fldChar3])


def shade_cell(cell, hex_color: str) -> None:
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))


def set_cell_margins(cell, top: int = 90, bottom: int = 90, left: int = 120, right: int = 120) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_chapter_heading(doc: Document, title: str, color: RGBColor = NAVY, hex_border: str = "1E3A8A", page_break: bool = True) -> None:
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    p._p.get_or_add_pPr().append(
        parse_xml(
            f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="14" w:space="5" w:color="{hex_border}"/></w:pBdr>'
        )
    )
    r = p.add_run(title)
    set_run_font(r, size_pt=14.5, bold=True, color=color)


def add_sub_heading(doc: Document, title: str, color: RGBColor = NAVY) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title)
    set_run_font(r, size_pt=12.5, bold=True, color=color)


def add_body_para(doc: Document, text: str, bold_prefix: str = "", space_after: float = 5.0) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.28
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.first_line_indent = Cm(0.75) if not bold_prefix else Cm(0.0)
    if bold_prefix:
        rp = p.add_run(bold_prefix)
        set_run_font(rp, size_pt=11.5, bold=True, color=DARK)
    rb = p.add_run(text)
    set_run_font(rb, size_pt=11.5, color=SLATE)


def add_bullet_list(doc: Document, items: list[tuple[str, str]], bullet_color: RGBColor = NAVY) -> None:
    for lead, body in items:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(0.70)
        p.paragraph_format.first_line_indent = Cm(-0.40)
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_after = Pt(3.5)
        rd = p.add_run("•  ")
        set_run_font(rd, size_pt=11.5, bold=True, color=bullet_color)
        if lead:
            rl = p.add_run(lead)
            set_run_font(rl, size_pt=11.5, bold=True, color=DARK)
        rb = p.add_run(body)
        set_run_font(rb, size_pt=11.5, color=SLATE)


def add_callout_box(
    doc: Document,
    title: str,
    body: str,
    bg_hex: str = "EFF6FF",
    border_hex: str = "1E3A8A",
    title_color: RGBColor = NAVY,
) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Cm(16.5)
    shade_cell(cell, bg_hex)
    set_cell_margins(cell, top=110, bottom=110, left=150, right=140)
    cell._tc.get_or_add_tcPr().append(
        parse_xml(
            f"""
            <w:tcBorders {nsdecls("w")}>
                <w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>
                <w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>
                <w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>
                <w:left w:val="single" w:sz="24" w:space="0" w:color="{border_hex}"/>
            </w:tcBorders>
            """
        )
    )
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_after = Pt(0)
    rt = p.add_run(title)
    set_run_font(rt, size_pt=11.0, bold=True, color=title_color)
    rb = p.add_run(body)
    set_run_font(rb, size_pt=11.0, color=DARK)

    gap = doc.add_paragraph()
    gap.paragraph_format.space_after = Pt(4)


def add_styled_table(
    doc: Document,
    headers: list[str],
    rows: list[list[str]],
    widths_cm: list[float],
    header_hex: str = "1E3A8A",
    font_pt: float = 10.0,
) -> None:
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl._tbl.tblPr.append(
        parse_xml(
            f"""
            <w:tblBorders {nsdecls("w")}>
                <w:top w:val="single" w:sz="6" w:space="0" w:color="{header_hex}"/>
                <w:bottom w:val="single" w:sz="8" w:space="0" w:color="{header_hex}"/>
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
        shade_cell(cell, header_hex)
        set_cell_margins(cell, top=95, bottom=95, left=100, right=100)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        cell.width = Cm(widths_cm[c_idx])
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        set_run_font(r, size_pt=font_pt, bold=True, color=WHITE)

    for r_idx, row_vals in enumerate(rows):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        tr_pr = tbl.rows[r_idx + 1]._tr.get_or_add_trPr()
        tr_pr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        for c_idx, val in enumerate(row_vals):
            cell = tbl.rows[r_idx + 1].cells[c_idx]
            shade_cell(cell, bg)
            set_cell_margins(cell, top=75, bottom=75, left=100, right=100)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            cell.width = Cm(widths_cm[c_idx])
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.18
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            set_run_font(r, size_pt=font_pt, bold=(c_idx == 0), color=DARK)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def add_screenshot_figure(doc: Document, img_path: Path, caption: str, width_cm: float = 16.3) -> None:
    if img_path.exists():
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = tbl.cell(0, 0)
        cell.width = Cm(16.5)
        shade_cell(cell, "FFFFFF")
        set_cell_margins(cell, top=80, bottom=80, left=80, right=80)
        cell._tc.get_or_add_tcPr().append(
            parse_xml(
                f"""
                <w:tcBorders {nsdecls("w")}>
                    <w:top w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>
                    <w:right w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>
                    <w:bottom w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>
                    <w:left w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>
                </w:tcBorders>
                """
            )
        )
        p_img = cell.paragraphs[0]
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_after = Pt(4)
        p_img.paragraph_format.keep_with_next = True
        run_img = p_img.add_run()
        run_img.add_picture(str(img_path), width=Cm(width_cm))

        p_cap = cell.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_after = Pt(0)
        rc = p_cap.add_run(caption)
        set_run_font(rc, size_pt=10.0, italic=True, color=MUTED)
    else:
        add_callout_box(
            doc,
            "[Thiếu tệp ảnh minh họa]: ",
            f"{caption} (Không tìm thấy tệp {img_path})",
            bg_hex="FEF2F2",
            border_hex="DC2626",
            title_color=CRIMSON,
        )

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(5)


def add_chart_deep_dive_card(
    doc: Document,
    code_title: str,
    meta_line: str,
    sql_formula: str,
    how_to_read: str,
    insight: str,
    accent_hex: str = "1E3A8A",
    accent_color: RGBColor = NAVY,
) -> None:
    """Khung phân tích chuyên sâu từng biểu đồ đơn lẻ: Cấu hình SQL, Cách đọc & Phát hiện dịch tễ."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.rows[0]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    cell = tbl.cell(0, 0)
    cell.width = Cm(16.5)
    shade_cell(cell, "F8FAFC")
    set_cell_margins(cell, top=95, bottom=95, left=140, right=130)
    cell._tc.get_or_add_tcPr().append(
        parse_xml(
            f"""
            <w:tcBorders {nsdecls("w")}>
                <w:top w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>
                <w:right w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>
                <w:bottom w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>
                <w:left w:val="single" w:sz="20" w:space="0" w:color="{accent_hex}"/>
            </w:tcBorders>
            """
        )
    )

    p0 = cell.paragraphs[0]
    p0.paragraph_format.space_after = Pt(2)
    rt = p0.add_run(code_title)
    set_run_font(rt, size_pt=11.5, bold=True, color=accent_color)

    p1 = cell.add_paragraph()
    p1.paragraph_format.space_after = Pt(3)
    rm = p1.add_run(meta_line)
    set_run_font(rm, size_pt=10.0, italic=True, color=MUTED)

    for label, content in (
        ("• Thiết kế dữ liệu & Biểu thức SQL: ", sql_formula),
        ("• Hướng dẫn đọc & Giải mã trực quan: ", how_to_read),
        ("• Kết quả thực nghiệm & Ý nghĩa dịch tễ: ", insight),
    ):
        px = cell.add_paragraph()
        px.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        px.paragraph_format.line_spacing = 1.22
        px.paragraph_format.space_after = Pt(2)
        rl = px.add_run(label)
        set_run_font(rl, size_pt=10.5, bold=True, color=DARK)
        rc = px.add_run(content)
        set_run_font(rc, size_pt=10.5, color=SLATE)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


# ==============================================================================
# XÂY DỰNG NỘI DUNG TÀI LIỆU WORD ĐẶC TẢ CHUYÊN SÂU 4 CỤM DASHBOARD & CỔNG AI
# ==============================================================================
def build_dashboard_guide_docx(output_path: Path, shots_dir: Path) -> None:
    doc = Document()

    for sec in doc.sections:
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.0)
        sec.bottom_margin = Cm(2.0)
        sec.left_margin = Cm(2.5)
        sec.right_margin = Cm(2.0)
        sec.different_first_page_header_footer = True

        hdr = sec.header.paragraphs[0]
        hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        rh = hdr.add_run(
            "Tài liệu Đặc tả & Giới thiệu Chuyên sâu 4 Cụm Dashboard BI & Cổng Tương tác AI COVID-19"
        )
        set_run_font(rh, size_pt=9.5, italic=True, color=MUTED)

        ftr = sec.footer.paragraphs[0]
        ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rf1 = ftr.add_run("Đồ án Kho dữ liệu & Khai phá dữ liệu (PTIT)  •  Trang ")
        set_run_font(rf1, size_pt=10.0, color=MUTED)
        rpg = ftr.add_run()
        set_run_font(rpg, size_pt=10.0, bold=True, color=NAVY)
        add_field(rpg, "PAGE")
        rf2 = ftr.add_run(" / ")
        set_run_font(rf2, size_pt=10.0, color=MUTED)
        rnum = ftr.add_run()
        set_run_font(rnum, size_pt=10.0, bold=True, color=NAVY)
        add_field(rnum, "NUMPAGES")

    # ==========================================================================
    # TRANG BÌA & TỔNG QUAN HỆ SINH THÁI TRỰC QUAN HÓA
    # ==========================================================================
    p_org = doc.add_paragraph()
    p_org.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_org.paragraph_format.space_after = Pt(3)
    r = p_org.add_run(
        "HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG (PTIT)\n"
        "HỌC PHẦN: KHO DỮ LIỆU VÀ KHAI PHÁ DỮ LIỆU (INT1422)"
    )
    set_run_font(r, size_pt=11.5, bold=True, color=TEAL)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(8)
    p_title.paragraph_format.space_after = Pt(6)
    r = p_title.add_run(
        "TÀI LIỆU ĐẶC TẢ & GIỚI THIỆU CHUYÊN SÂU\n"
        "HỆ THỐNG 4 CỤM DASHBOARD APACHE SUPERSET\n"
        "& CỔNG TƯƠNG TÁC AI GIÁM SÁT DỊCH TỄ COVID-19"
    )
    set_run_font(r, size_pt=16.5, bold=True, color=NAVY)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(12)
    r = p_sub.add_run(
        "Phân tích kiến trúc tầng ngữ nghĩa (17 Semantic Views), đặc tả kỹ thuật chi tiết toàn bộ 28 biểu đồ BI, "
        "cơ chế suy luận mô phỏng “What-If” thời gian thực trên 4 phân hệ AI và kịch bản thuyết trình bảo vệ đồ án."
    )
    set_run_font(r, size_pt=11.0, italic=True, color=SLATE)

    add_callout_box(
        doc,
        "Mục tiêu của tài liệu: ",
        "Trong khi tệp PDF đóng vai trò cẩm nang trực quan nhanh gọn, tài liệu Word này đi sâu giải thích "
        "từng biểu đồ trong 4 Cụm Dashboard Apache Superset (:8089) và từng phân hệ trên Cổng Tương tác AI (:8501) "
        "ở cả 3 góc độ: (1) Nguồn dữ liệu DWH View, phép đo SQL & bố cục lưới 12 cột; (2) Cách đọc trục, màu sắc, "
        "kích thước và chỉ số thống kê trên giao diện; và (3) Ý nghĩa dịch tễ học, giá trị hỗ trợ ra quyết định y tế công cộng.",
    )

    add_sub_heading(doc, "Bảng Tổng hợp Quy mô Hệ thống Trực quan hóa & Tương tác AI")
    add_styled_table(
        doc,
        headers=[
            "Phân hệ giao diện",
            "Đường dẫn / Slug truy cập",
            "Quy mô",
            "Nguồn DWH Views kết nối",
            "Mô hình Data Mining cốt lõi",
        ],
        rows=[
            [
                "Cụm Dashboard 1:\nTổng quan Phân cụm Toàn cầu",
                "http://localhost:8089/superset/dashboard/covid19-kmeans-clusters/",
                "4 biểu đồ\n(2 hàng lưới)",
                "dwh.vw_weekly_covid_clusters",
                "K-Means (K = 4, chuẩn hóa /100k dân, log1p, Z-score)",
            ],
            [
                "Cụm Dashboard 2:\nĐánh giá K, PCA & Chuỗi Markov",
                "http://localhost:8089/superset/dashboard/covid19-kmeans-mining/",
                "8 biểu đồ\n(3 phân khu)",
                "vw_kmeans_evaluation,\nvw_kmeans_cluster_profile,\nvw_weekly_covid_clusters,\nvw_cluster_transition,\nvw_cluster_dwell_time",
                "Kiểm định K = 2..8, Giảm chiều PCA 2D, Chuỗi Markov bậc 1 & Dwell Time",
            ],
            [
                "Cụm Dashboard 3:\nCảnh báo Sớm & Bất thường",
                "http://localhost:8089/superset/dashboard/covid19-early-warning/",
                "7 biểu đồ\n(3 phân khu)",
                "vw_early_warning_latest,\nvw_early_warning_evaluation,\nvw_early_warning_feature_importance,\nvw_covid_anomalies",
                "XGBoost (H = 2 tuần, Purged Split), TreeSHAP & Isolation Forest",
            ],
            [
                "Cụm Dashboard 4:\nCDC Ẩn danh, Apriori & Kafka",
                "http://localhost:8089/superset/dashboard/covid19-cdc-patients-vaccination/",
                "9 biểu đồ\n(3 phân khu)",
                "vw_dashboard_patients,\nvw_dashboard_vaccinations,\nvw_vaccination_by_patient,\nvw_patient_association_rules,\nvw_realtime_anomalies",
                "Log-based CDC ẩn danh PII, Luật kết hợp Apriori & Dò ổ dịch Kafka (< 3 giây)",
            ],
            [
                "Cổng Tương tác AI:\nGiám sát Dịch tễ COVID-19",
                "http://localhost:8501\n(Container: ai-portal)",
                "4 Tab động\n+ Banner đỏ",
                "Truy vấn trực tiếp PostgreSQL DWH + Nạp tệp early_warning_model.pkl",
                "Suy luận trực tuyến XGBoost + TreeSHAP, khớp giỏ Apriori, dự phóng Markov P^k",
            ],
        ],
        widths_cm=[3.3, 3.8, 2.0, 3.6, 3.8],
        font_pt=9.5,
    )

    # ==========================================================================
    # CHƯƠNG 1: KIẾN TRÚC TẦNG TRỰC QUAN HÓA KÉP & TẦNG NGỮ NGHĨA 17 VIEWS
    # ==========================================================================
    add_chapter_heading(
        doc,
        "CHƯƠNG 1. KIẾN TRÚC TRỰC QUAN HÓA KÉP, TẦNG NGỮ NGHĨA 17 DWH VIEWS & CƠ CHẾ VIỆT HÓA TỰ ĐỘNG",
        page_break=True,
    )

    add_sub_heading(doc, "1.1. Triết lý Thiết kế Hai Tầng Giao diện Bổ trợ (Apache Superset BI + Streamlit AI Portal)")
    add_body_para(
        doc,
        "Một hạn chế phổ biến của các đồ án Kho dữ liệu truyền thống là chỉ dừng lại ở các bảng biểu thống kê tĩnh: "
        "người xem nhìn thấy kết quả mô hình đã chạy sẵn từ hôm trước nhưng không thể đặt câu hỏi giả định "
        "“Nếu tuần tới tỷ lệ tiêm chủng tăng thêm 20% hoặc tốc độ ca mắc giảm một nửa thì xác suất bùng phát thay đổi ra sao?”. "
        "Để giải quyết triệt để bài toán này, hệ thống được thiết kế theo kiến trúc giao diện kép chạy song song trên Docker:",
    )
    add_bullet_list(
        doc,
        [
            (
                "Tầng 1 — Quản trị & Phân tích Đa chiều OLAP trên Apache Superset (Cổng 8089): ",
                "Đảm nhiệm vai trò Trung tâm Điều hành BI chính thức với 4 Cụm Dashboard và 28 biểu đồ chuẩn hóa. "
                "Superset phát huy thế mạnh tổng hợp khối lượng lớn dữ liệu lịch sử (393.903 bản ghi ngày OWID, "
                "56.477 quan sát tuần – quốc gia, 11.478 dự báo kiểm thử, 1.520 bệnh nhân và 2.910 mũi tiêm CDC) "
                "bằng các truy vấn SQL GROUP BY tốc độ cao trên PostgreSQL DWH.",
            ),
            (
                "Tầng 2 — Mô phỏng Tương tác & Hỗ trợ Quyết định Thời gian thực trên Streamlit AI Portal (Cổng 8501): ",
                "Đóng vai trò bàn làm việc tương tác (Interactive Decision Workbench) nạp trực tiếp mô hình học máy đã huấn luyện "
                "(early_warning_model.pkl) vào bộ nhớ RAM. Khi người dùng kéo thanh trượt hoặc chọn hồ sơ bệnh nhân, "
                "ứng dụng tính toán lại vector 18 đặc trưng, gọi trực tiếp bộ phân loại XGBoost, giải mã đóng góp cục bộ TreeSHAP "
                "và nhân lũy thừa ma trận chuyển trạng thái Markov P^k ngay trong vài chục mili-giây.",
            ),
        ],
    )

    add_sub_heading(doc, "1.2. Tầng Ngữ nghĩa 17 DWH Views (Semantic Layer) & Từ điển Việt hóa 100%")
    add_body_para(
        doc,
        "Thay vì nối các biểu đồ Superset trực tiếp vào bảng vật lý thô (như dwh.fact_cases hay dwh.dim_patient), "
        "hệ thống xây dựng một tầng ngữ nghĩa gồm 17 khung nhìn SQL (dwh.vw_*) trong tệp scripts/sql/init-dwh.sql. "
        "Cách tiếp cận này mang lại 3 lợi ích cốt lõi: (1) Đóng gói sẵn các phép JOIN phức tạp của lược đồ Bông tuyết (Snowflake Schema); "
        "(2) Ánh xạ sẵn toàn bộ mã kỹ thuật tiếng Anh sang cột nhãn tiếng Việt (*_vi) nhất quán; và (3) Tách biệt cấu trúc lưu trữ vật lý "
        "khỏi giao diện hiển thị giúp Dashboard không bao giờ bị gãy khi tối ưu bảng bên dưới.",
    )

    add_styled_table(
        doc,
        headers=["Nhóm nghiệp vụ", "Tên View trong schema dwh", "Bảng vật lý gốc", "Vai trò cung cấp dữ liệu cho Dashboard"],
        rows=[
            [
                "Dịch tễ Vĩ mô\n(Batch ETL)",
                "vw_dashboard_cases\nvw_who_covid_daily",
                "fact_cases, dim_country,\ndim_region, dim_date,\nfact_who_covid_daily",
                "Chuẩn hóa chuỗi thời gian ngày OWID (ISO-3) và WHO (ISO-2) theo châu lục, dân số, ca mắc và vắc-xin.",
            ],
            [
                "Phân cụm K-Means\n& Giảm chiều PCA",
                "vw_weekly_covid_clusters\nvw_kmeans_evaluation\nvw_kmeans_cluster_profile",
                "fact_weekly_covid_clusters,\nfact_kmeans_evaluation,\nfact_kmeans_cluster_profile",
                "Cấp dữ liệu cho Cụm Dashboard 1, Phần 1–2 Cụm Dashboard 2 và Tab 3 Cổng AI (56.477 tuần–QG, K=2..8, PCA 2D).",
            ],
            [
                "Động học Chuyển cụm\nChuỗi Markov",
                "vw_cluster_transition\nvw_cluster_dwell_time",
                "fact_cluster_transition,\nfact_cluster_dwell_time",
                "Cấp ma trận xác suất chuyển cụm P(t+1 | t) 4×4 và thống kê số tuần lưu trú liên tục cho Phần 3 Cụm Dashboard 2 & Tab 3 AI.",
            ],
            [
                "Cảnh báo Sớm\nXGBoost & TreeSHAP",
                "vw_early_warning\nvw_early_warning_latest\nvw_early_warning_evaluation\nvw_early_warning_feature_importance",
                "fact_early_warning,\nfact_early_warning_evaluation,\nfact_early_warning_feature_importance",
                "Cấp xác suất bùng phát sau 2 tuần, ngưỡng báo động, giải thích cục bộ top_reasons_vi (TreeSHAP) và bảng so sánh 3 mô hình.",
            ],
            [
                "Đồng bộ CDC Ẩn danh\n& Luật Apriori",
                "vw_dashboard_patients\nvw_dashboard_vaccinations\nvw_vaccination_by_patient\nvw_patient_association_rules",
                "dim_patient, fact_vaccination,\ndim_vaccination_center,\nfact_patient_association_rules",
                "Phục vụ Phần 1–2 Cụm Dashboard 4 và Tab 2 Cổng AI: giám sát hồ sơ bệnh nhân đã cắt PII, mũi tiêm và 40 luật kết hợp.",
            ],
            [
                "Phát hiện Bất thường\nLịch sử & Realtime",
                "vw_covid_anomalies\nvw_realtime_anomalies",
                "fact_covid_anomalies,\nfact_realtime_anomalies",
                "Phục vụ Phần 3 Cụm Dashboard 3, Phần 3 Cụm Dashboard 4, Banner đỏ và Tab 4 Cổng AI (1.130 tuần IF + ổ dịch Kafka 300s).",
            ],
        ],
        widths_cm=[3.1, 4.3, 3.8, 5.3],
        font_pt=9.5,
    )

    add_sub_heading(doc, "1.3. Cơ chế Khởi tạo Lũy đẳng qua REST API (Dashboard-as-Code) & Quy hoạch Màu sắc Ngữ nghĩa")
    add_bullet_list(
        doc,
        [
            (
                "Tự động hóa 100% không cần dựng tay (scripts/init_superset_dashboards.py): ",
                "Kịch bản Python sử dụng duy nhất thư viện chuẩn (urllib, http.cookiejar, json) gọi vào Superset REST API (/api/v1/dataset/, "
                "/api/v1/chart/, /api/v1/dashboard/) để đồng bộ từ điển hơn 160 nhãn cột tiếng Việt (COLUMN_VERBOSE_NAMES), khởi tạo 28 biểu đồ "
                "và dàn trang chính xác trên hệ lưới 12 cột (Superset Grid v2). Nhờ đó, khi clone dự án từ GitHub sang bất kỳ máy tính nào khác, "
                "toàn bộ 4 Cụm Dashboard tự động xuất hiện đầy đủ 100% chỉ sau một lệnh docker compose up --build.",
            ),
            (
                "Quy ước Bảng màu Ngữ nghĩa Dịch tễ Xuyên suốt (Unified Semantic Color Palette): ",
                "Hệ thống khóa cứng mã màu HEX trong json_metadata (label_colors) trên cả Superset lẫn Plotly của Streamlit để người xem nhận diện tức thì mức độ nguy hiểm mà không cần đọc lại chú giải: "
                "Màu Xanh ngọc (#10B981) = An toàn / Thấp – ổn định / Nguy cơ thấp / Bình thường; "
                "Màu Vàng hổ phách (#F59E0B) = Trung bình – ổn định / Cần theo dõi / Nghi nhiễm / Nhiễu báo cáo; "
                "Màu Cam đậm (#F97316) = Cao – đang tăng / Tăng huyết áp; "
                "Màu Đỏ tươi (#EF4444 / #DC2626) = Rất cao – ổn định / Nguy cơ cao / Dương tính COVID-19 / Đột biến ổ dịch.",
            ),
        ],
    )

    # ==========================================================================
    # CHƯƠNG 2: CỤM DASHBOARD 1 — TỔNG QUAN PHÂN CỤM DỊCH TỄ TOÀN CẦU
    # ==========================================================================
    add_chapter_heading(
        doc,
        "CHƯƠNG 2. CỤM DASHBOARD 1: TỔNG QUAN PHÂN CỤM DỊCH TỄ COVID-19 TOÀN CẦU (4 NHÓM XU HƯỚNG)",
        page_break=True,
    )

    add_body_para(
        doc,
        "Cụm Dashboard 1 (Slug: covid19-kmeans-clusters) được thiết kế theo chuẩn Bảng điều khiển Điều hành Cấp cao (Executive Overview Dashboard). "
        "Mục tiêu của cụm này là cung cấp cho nhà quản lý y tế cái nhìn toàn cảnh chỉ trong 10 giây đầu tiên: "
        "toàn bộ 56.477 quan sát tuần – quốc gia của hơn 200 vùng lãnh thổ trong suốt 5 năm đại dịch (2020–2024) được thuật toán K-Means "
        "gom thành 4 trạng thái dịch tễ đặc trưng như thế nào, tỷ trọng mỗi nhóm chiếm bao nhiêu phần trăm và sự chênh lệch gánh nặng tử vong giữa chúng lớn đến mức nào.",
    )

    add_screenshot_figure(
        doc,
        shots_dir / "d1_full.png",
        "Hình 2.1. Giao diện thực tế Cụm Dashboard 1 — Tổng quan Phân cụm Dịch tễ COVID-19 Toàn cầu (4 biểu đồ trên hệ lưới 12 cột).",
    )

    add_sub_heading(doc, "2.1. Bố cục Không gian Hiển thị (Layout 12 Cột trên Apache Superset)")
    add_styled_table(
        doc,
        headers=["Vị trí hàng lưới", "Tên biểu đồ trên giao diện", "Loại biểu đồ (viz_type)", "Kích thước (Rộng × Cao)", "Nguồn View"],
        rows=[
            ["Hàng tiêu đề", "Banner thuyết minh phạm vi 56.477 quan sát tuần – quốc gia OWID", "Markdown", "12/12 cột × 13 đv", "—"],
            ["Hàng biểu đồ 1 (Trái)", "1.1. Tương quan Ca mắc & Tử vong theo Nhóm Dịch tễ", "Bubble Chart (bubble)", "8/12 cột × 54 đv", "vw_weekly_covid_clusters"],
            ["Hàng biểu đồ 1 (Phải)", "1.2. Tỷ lệ Phân bố 4 Nhóm Dịch tễ Toàn cầu", "Donut Chart (pie)", "4/12 cột × 54 đv", "vw_weekly_covid_clusters"],
            ["Hàng biểu đồ 2 (Trái)", "1.3. Đối sánh Mức Ca mắc & Tử vong giữa 4 Nhóm Dịch tễ", "Grouped Bar (dist_bar)", "6/12 cột × 52 đv", "vw_weekly_covid_clusters"],
            ["Hàng biểu đồ 2 (Phải)", "1.4. Bảng Tổng hợp 4 Nhóm Dịch tễ theo Cụm", "Data Table (table)", "6/12 cột × 52 đv", "vw_weekly_covid_clusters"],
        ],
        widths_cm=[2.8, 5.2, 3.0, 2.5, 3.0],
        font_pt=9.5,
    )

    add_sub_heading(doc, "2.2. Phân tích Chuyên sâu Từng Biểu đồ Thành phần")

    add_chart_deep_dive_card(
        doc,
        "Biểu đồ 1.1: Tương quan Ca mắc & Tử vong theo Nhóm Dịch tễ (Bubble Chart)",
        "Loại: bubble  |  Thực thể (Entity): country_name  |  Phân nhóm màu (Series): cluster_label  |  Bố cục: 8/12 cột",
        "Trục X = ROUND(AVG(cases_per_100k), 1); Trục Y = ROUND(AVG(deaths_per_100k), 2); Bán kính bong bóng = MAX(population) (giới hạn max_bubble_size = 40, hiển thị 200 thực thể quốc gia–cụm lớn nhất).",
        "Mỗi hình tròn đại diện cho một quốc gia trong một trạng thái cụm. Vị trí càng lệch sang phải chứng tỏ tốc độ lây nhiễm cộng đồng càng cao; vị trí càng nhô lên trên chứng tỏ áp lực tử vong trên 100.000 dân càng nặng nề; vòng tròn càng to biểu thị quốc gia đông dân (như Mỹ, Ấn Độ, Brazil, Việt Nam).",
        "Biểu đồ cho thấy sự phân tầng rõ rệt: cụm màu Xanh (Thấp – ổn định) gom đặc sát gốc tọa độ (0; 0); cụm màu Vàng (Trung bình – ổn định) dịch chuyển ngang theo trục ca mắc nhưng vẫn giữ trục tử vong rất thấp (< 1 ca/100k); trong khi các bong bóng màu Đỏ (Rất cao – ổn định) bung rộng lên vùng tử vong cao 3–40 ca/100k dân, phản ánh giai đoạn quá tải hệ thống hồi sức cấp cứu trước khi phủ vắc-xin.",
    )

    add_chart_deep_dive_card(
        doc,
        "Biểu đồ 1.2: Tỷ lệ Phân bố 4 Nhóm Dịch tễ Toàn cầu (Donut Chart)",
        "Loại: pie (donut=True)  |  Nhóm: cluster_label  |  Thước đo: COUNT(*) (Số tuần ghi nhận)  |  Bố cục: 4/12 cột",
        "Đếm tổng số bản ghi tuần – quốc gia rơi vào từng nhãn cụm trên toàn bộ 56.477 quan sát hợp lệ của phiên bản mô hình weekly-kmeans-v1.",
        "Độ rộng cung tròn phản ánh xác suất tiên nghiệm (tỷ trọng thời gian) mà các quốc gia trên thế giới trải qua ở từng cấp độ dịch trong giai đoạn 2020–2024.",
        "Trạng thái Thấp – ổn định chiếm đa số áp đảo với 35.222 tuần (62,4%), tiếp theo là Trung bình – ổn định với 14.915 tuần (26,4%), Rất cao – ổn định chiếm 5.570 tuần (9,9%) và nhóm Cao – đang tăng chỉ chiếm đúng 770 tuần (1,4%). Tỷ lệ 1,4% này cực kỳ đắt giá về mặt khai phá dữ liệu: nó chứng minh giai đoạn chớm bùng phát tăng vọt là một hiện tượng hiếm và chớp nhoáng.",
    )

    add_chart_deep_dive_card(
        doc,
        "Biểu đồ 1.3: Đối sánh Mức Ca mắc & Tử vong giữa 4 Nhóm Dịch tễ (Grouped Bar Chart)",
        "Loại: dist_bar  |  Trục X: cluster_label  |  2 Cột ghép song song  |  Bố cục: 6/12 cột",
        "Cột 1 = ROUND(AVG(cases_per_100k), 1); Cột 2 = ROUND(AVG(deaths_per_100k) * 50, 1) (nhân hệ số tỷ lệ ×50 cho chỉ số tử vong).",
        "Vì tỷ lệ tử vong trên 100.000 dân nhỏ hơn số ca mắc khoảng 100–300 lần (ví dụ 4,14 so với 442,4), nếu vẽ chung một trục tung nguyên bản thì cột tử vong sẽ bẹp sát đáy không thể quan sát bằng mắt thường. Việc nhân hệ số ×50 ngay trong biểu thức SQL giúp đặt hai đại lượng lên cùng một mặt phẳng thị giác trực quan.",
        "Làm nổi bật nghịch lý quan trọng giữa Cụm 2 (Cao – đang tăng) và Cụm 3 (Rất cao – ổn định): Cụm 2 tuy có số ca mắc trung bình đã vọt lên rất cao (332,1 ca/100k) nhưng cột tử vong vẫn còn thấp (0,39/100k — tương đương Cụm 1); sang đến Cụm 3 (442,4 ca/100k), cột tử vong dựng đứng lên tới 4,14/100k (gấp hơn 10 lần Cụm 2) do độ trễ sinh học 2–3 tuần từ lúc nhiễm bệnh đến khi biến chứng nặng.",
    )

    add_chart_deep_dive_card(
        doc,
        "Biểu đồ 1.4: Bảng Tổng hợp 4 Nhóm Dịch tễ theo Cụm (Summary Table with Cell Bars)",
        "Loại: table (show_cell_bars=True)  |  Sắp xếp: cluster_id tăng dần (0 → 3)  |  Bố cục: 6/12 cột",
        "GROUP BY cluster_id, cluster_label với 4 phép đo tổng hợp: COUNT(*) (Số tuần ghi nhận), AVG(cases_per_100k), AVG(deaths_per_100k) và AVG(case_growth_pct).",
        "Các thanh nền xám (cell bars) chạy ngầm trong từng ô số liệu giúp đối chiếu độ lớn tương đối ngay lập tức mà không cần nhẩm số.",
        "Chốt lại bảng hồ sơ định lượng rõ ràng cho 4 cụm: Cụm 0 (35,2k tuần | 0,9 ca/100k | 0,02 tử vong/100k), Cụm 1 (14,9k tuần | 136,4 ca/100k | 0,36 tử vong/100k), Cụm 2 (770 tuần | 332,1 ca/100k | tốc độ tăng trưởng trung bình vọt đột biến do các tuần khởi phát ổ dịch từ nền thấp), và Cụm 3 (5,57k tuần | 442,4 ca/100k | 4,14 tử vong/100k).",
    )

    # ==========================================================================
    # CHƯƠNG 3: CỤM DASHBOARD 2 — ĐÁNH GIÁ K, PCA 2D & CHUỖI MARKOV
    # ==========================================================================
    add_chapter_heading(
        doc,
        "CHƯƠNG 3. CỤM DASHBOARD 2: PHÂN TÍCH CHUYÊN SÂU K-MEANS — ĐÁNH GIÁ SỐ CỤM K, KHÔNG GIAN PCA 2D & CHUỖI MARKOV",
        page_break=True,
    )

    add_body_para(
        doc,
        "Cụm Dashboard 2 (Slug: covid19-kmeans-mining, gồm 8 biểu đồ chia làm 3 phân khu rõ rệt) được thiết kế dành riêng cho "
        "nhà khoa học dữ liệu và Hội đồng chấm đồ án môn Khai phá dữ liệu. Thay vì áp đặt chủ quan số cụm K = 4, bảng điều khiển này "
        "trình bày minh bạch toàn bộ bằng chứng thực nghiệm lựa chọn mô hình trên dải K = 2..8, trực quan hóa biên phân lớp trên không gian "
        "thành phần chính 2 chiều (PCA 2D), kiểm tra cơ chế tự động gán nhãn tiếng Việt chống tráo cụm (Centroid Canonicalization) "
        "và mô hình hóa quy luật chuyển trạng thái tuần tự giữa các cụm bằng Chuỗi Markov bậc 1.",
    )

    add_screenshot_figure(
        doc,
        shots_dir / "d2_part12.png",
        "Hình 3.1. Cụm Dashboard 2 (Phần 1 & Phần 2) — Kiểm định số cụm K = 2..8, Bản đồ PCA 2 chiều, Cơ cấu cụm, Bảng hồ sơ cụm tự sinh và Diễn biến theo thời gian.",
    )

    add_screenshot_figure(
        doc,
        shots_dir / "d2_part3.png",
        "Hình 3.2. Cụm Dashboard 2 (Phần 3) — Ma trận Xác suất Chuyển dịch Cụm sang Tuần Kế tiếp (Markov %) & Bảng Thời gian Lưu trú Liên tục (Dwell Time).",
    )

    add_sub_heading(doc, "3.1. Bố cục 3 Phân khu & 8 Biểu đồ của Cụm Dashboard 2")
    add_styled_table(
        doc,
        headers=["Phân khu", "Mã & Tên biểu đồ", "Loại biểu đồ", "Kích thước lưới", "View DWH nguồn"],
        rows=[
            ["Phần 1:\nKiểm định K = 2..8", "2.1. Độ phân tán nội cụm theo Số cụm K (Phương pháp Khuỷu tay)", "Bar (dist_bar)", "6/12 × 50", "vw_kmeans_evaluation"],
            ["Phần 1:\nKiểm định K = 2..8", "2.2. Độ tách biệt Cụm theo K (Hệ số Silhouette & Davies–Bouldin)", "Grouped Bar", "6/12 × 50", "vw_kmeans_evaluation"],
            ["Phần 2:\nPCA 2D & Hồ sơ Cụm", "2.3. Bản đồ Phân bố các Cụm Dịch tễ trên Không gian 2 Chiều (PCA)", "Bubble Scatter", "7/12 × 56", "vw_weekly_covid_clusters"],
            ["Phần 2:\nPCA 2D & Hồ sơ Cụm", "2.4. Cơ cấu Tỷ trọng Số tuần – Quốc gia theo Nhãn Cụm", "Donut (pie)", "5/12 × 56", "vw_kmeans_cluster_profile"],
            ["Phần 2:\nPCA 2D & Hồ sơ Cụm", "2.5. Bảng Hồ sơ Thống kê & Nhãn Dịch tễ Tự sinh của Từng Cụm", "Table (table)", "6/12 × 52", "vw_kmeans_cluster_profile"],
            ["Phần 2:\nPCA 2D & Hồ sơ Cụm", "2.6. Diễn biến Ca mắc Trung bình (trên 100.000 dân) theo Cụm qua các Năm", "Time-series Line", "6/12 × 52", "vw_weekly_covid_clusters"],
            ["Phần 3:\nChuỗi Markov", "2.7. Ma trận Xác suất Chuyển dịch Cụm sang Tuần Kế tiếp (Markov %)", "100% Stacked Bar", "6/12 × 54", "vw_cluster_transition"],
            ["Phần 3:\nChuỗi Markov", "2.8. Bảng Thời gian Lưu trú Liên tục (Dwell Time) & Độ Bền từng Cụm", "Table (table)", "6/12 × 54", "vw_cluster_dwell_time"],
        ],
        widths_cm=[2.8, 5.4, 2.5, 2.3, 3.5],
        font_pt=9.5,
    )

    add_sub_heading(doc, "3.2. Phân tích Chuyên sâu Từng Biểu đồ Thành phần")

    add_chart_deep_dive_card(
        doc,
        "Biểu đồ 2.1: Độ phân tán nội cụm theo Số cụm K (Phương pháp Khuỷu tay — Elbow Method)",
        "Loại: dist_bar (show_bar_value=True)  |  Trục X: k = 2..8  |  Trục Y: Tổng phương sai nội cụm (Inertia / WCSS)",
        "Truy vấn ROUND(AVG(inertia)::numeric, 0) từ dwh.vw_kmeans_evaluation trên không gian 3 chiều đã chuẩn hóa Z-score: [log1p(cases_per_100k), log1p(deaths_per_100k), log_case_change].",
        "Quan sát tốc độ giảm của cột Inertia khi tăng dần K từ 2 lên 8. Điểm khuỷu tay (Elbow) là vị trí mà trước đó Inertia sụt giảm rất mạnh nhưng sau đó đường cong thoải dần (lợi ích biên giảm dần).",
        "Inertia giảm dựng đứng từ 100.175 (K = 2) xuống 75.258 (K = 3), 57.580 (K = 4) và 40.018 (K = 5); từ K = 5 trở đi (34.102 → 29.481 → 26.126), mức giảm mỗi bước thu hẹp rõ rệt, khoanh vùng nghiệm tối ưu nằm tại K ∈ {4, 5}.",
    )

    add_chart_deep_dive_card(
        doc,
        "Biểu đồ 2.2: Độ tách biệt Cụm theo K (Hệ số Silhouette & Chỉ số Davies–Bouldin)",
        "Loại: dist_bar kép  |  Trục X: k = 2..8  |  2 Thước đo kiểm định độc lập",
        "Cột xanh = ROUND(AVG(silhouette)::numeric, 3) (tính trên mẫu ngẫu nhiên cố định 10.000 điểm để tránh bùng nổ bộ nhớ O(N²), càng gần +1 càng tốt); Cột cam = ROUND(AVG(davies_bouldin)::numeric, 3) (tính trên toàn bộ 56.477 điểm, càng thấp càng tốt).",
        "Đối sánh đồng thời hai chỉ số đối lập chiều tối ưu: một cấu hình K tốt phải vừa có cột Silhouette cao vừa có cột Davies–Bouldin thấp.",
        "K = 5 đạt đỉnh toán học thuần túy (Silhouette = 0,582; Davies–Bouldin = 0,672), theo sát ngay sau là K = 4 (Silhouette = 0,548; Davies–Bouldin = 0,737). Hệ thống chọn K = 4 làm cấu hình vận hành mặc định vì K = 4 ánh xạ 1-1 hoàn hảo với 4 vùng cảnh báo dịch tễ chuẩn (Xanh – Vàng – Cam – Đỏ), trong khi K = 5 chỉ tách nhỏ nhóm trung bình làm tăng kích thước ma trận Markov lên 25 ô mà không sinh thêm hành động y tế mới.",
    )

    add_chart_deep_dive_card(
        doc,
        "Biểu đồ 2.3: Bản đồ Phân bố các Cụm Dịch tễ trên Không gian 2 Chiều (PCA 2D Projection)",
        "Loại: bubble  |  Trục X: pca_1 (Mức độ nghiêm trọng)  |  Trục Y: pca_2 (Tốc độ biến động ca mắc)  |  Bố cục: 7/12 cột",
        "Phép chiếu trực giao Principal Component Analysis nén ma trận đặc trưng 3 chiều chuẩn hóa xuống 2 trục thành phần chính giữ lại phần lớn phương sai, nhóm theo country_name và cluster_label.",
        "Trục hoành PCA 1 đại diện cho độ lớn tổng hợp của ca mắc và tử vong (càng sang phải dịch càng nặng); Trục tung PCA 2 đại diện cho gia tốc biến động tuần (càng lên cao tốc độ nhân bội số ca càng gắt).",
        "Bản đồ PCA 2D chứng minh trực quan tính đúng đắn hình học của K-Means: 4 đám mây màu hoàn toàn không chồng lấn hỗn độn — Cụm Xanh gom chặt bên trái (PCA 1 < 0), Cụm Vàng nằm ở dải giữa (PCA 1 từ 0 đến 2, PCA 2 ≈ 0), Cụm Đỏ kéo dài sang cực phải (PCA 1 từ 2 đến 5), còn Cụm Cam (Cao – đang tăng) tách hẳn lên tầng trên (PCA 2 từ +2 đến +8) bắt trọn các điểm nhảy vọt!",
    )

    add_chart_deep_dive_card(
        doc,
        "Biểu đồ 2.4 & 2.5: Cơ cấu Tỷ trọng Cụm & Bảng Hồ sơ Thống kê Nhãn Dịch tễ Tự sinh",
        "Loại: pie (5/12 cột) + table (6/12 cột)  |  Nguồn: dwh.vw_kmeans_cluster_profile",
        "Bảng hồ sơ hiển thị đồng thời Trung bình (avg_cases_per_100k), Trung vị (median_cases_per_100k), Tử vong TB (avg_deaths_per_100k) và Độ gắn kết nội cụm riêng biệt (avg_silhouette của từng cụm).",
        "So sánh khoảng cách giữa Trung bình và Trung vị giúp đánh giá độ lệch phân phối bên trong từng cụm; cột Độ gắn kết cụm cho biết cụm nào cô đặc nhất.",
        "Cụm 0 (Thấp – ổn định) có độ gắn kết Silhouette nội cụm rất cao (0,671) với trung vị ca mắc = 0,0/100k; Cụm 3 (Rất cao – ổn định) có ca mắc trung bình 442,4/100k (trung vị 212,9/100k) và tử vong 4,14/100k; đặc biệt toàn bộ tên tiếng Việt đều được hàm canonicalize sinh tự động bằng cách khôi phục tâm cụm về thang đo gốc (inverse_transform) để không bao giờ xảy ra lỗi tráo nhãn (Label Switching) khi huấn luyện lại.",
    )

    add_chart_deep_dive_card(
        doc,
        "Biểu đồ 2.6: Diễn biến Ca mắc Trung bình (trên 100.000 dân) theo Cụm qua các Năm (2020–2024)",
        "Loại: line (Time-series P1W)  |  Trục thời gian: week_start  |  Phân nhánh: cluster_label  |  Bố cục: 6/12 cột",
        "Vẽ chuỗi thời gian tuần ROUND(AVG(cases_per_100k)::numeric, 1) cho từng cụm xuyên suốt từ tháng 01/2020 đến hết năm 2024.",
        "Theo dõi các đỉnh nhọn trên đường biểu diễn màu Cam và Đỏ để đối chiếu với lịch sử các biến chủng SARS-CoV-2 đã được Tổ chức Y tế Thế giới (WHO) ghi nhận.",
        "Biểu đồ tái hiện chính xác lịch sử đại dịch toàn cầu: các đợt sóng vừa năm 2020–2021 ứng với biến chủng gốc và Delta, sau đó vọt lên đỉnh cực đại hơn 4.000 ca/100.000 dân/tuần vào quý I/2022 khi biến chủng siêu lây nhiễm Omicron quét qua châu Âu – Mỹ – Á, rồi hạ nhiệt rõ rệt từ cuối 2023 sang 2024 nhờ miễn dịch cộng đồng.",
    )

    add_chart_deep_dive_card(
        doc,
        "Biểu đồ 2.7 & 2.8: Ma trận Chuyển dịch Cụm Markov (%) & Bảng Thời gian Lưu trú Liên tục (Dwell Time)",
        "Loại: 100% Stacked Bar (6/12 cột) + Table (6/12 cột)  |  Nguồn: vw_cluster_transition & vw_cluster_dwell_time",
        "Đếm mọi cặp tuần liên tiếp (c_t = i → c_{t+1} = j) trên từng quốc gia để ước lượng ma trận xác suất chuyển trạng thái P_ij = N_ij / Σ_k N_ik, đồng thời gom các dải tuần liên tục (Run-length Encoding) để tính thời gian lưu trú trung bình, trung vị và cực đại.",
        "Trên biểu đồ cột chồng 100%, chọn cụm hiện tại ở trục X và đọc tỷ trọng các dải màu để biết tuần sau quốc gia đó có bao nhiêu % giữ nguyên cụm, bao nhiêu % leo thang hay hạ nhiệt.",
        "Phát hiện định lượng cực kỳ giá trị cho hoạch định nguồn lực y tế: (1) Cụm 2 (Cao – đang tăng) có xác suất giữ cụm chỉ 1,95% và thời gian lưu trú trung bình đúng 1,02 tuần/đợt (755 đợt, dài nhất chỉ 2 tuần) — khẳng định bản chất trạng thái quá độ chớp nhoáng trước khi chuyển sang ổn định hoặc đẩy lên đỉnh dịch; (2) Ngược lại, khi đã rơi vào Cụm 3 (Rất cao – ổn định), xác suất kẹt lại ở tuần kế tiếp lên tới 82,30% với thời gian lưu trú trung bình 5,65 tuần liên tiếp (đợt kỷ lục kéo dài 75 tuần), nghĩa là bệnh viện địa phương phải chuẩn bị vật tư oxy/ICU tối thiểu cho chu kỳ 5–6 tuần; (3) Cụm 0 (Thấp – ổn định) rất bền vững với xác suất duy trì 94,77% (trung bình 17,15 tuần/đợt).",
        accent_hex="0F766E",
        accent_color=TEAL,
    )

    # ==========================================================================
    # CHƯƠNG 4: CỤM DASHBOARD 3 — CẢNH BÁO SỚM XGBOOST + TREESHAP & ISOLATION FOREST
    # ==========================================================================
    add_chapter_heading(
        doc,
        "CHƯƠNG 4. CỤM DASHBOARD 3: HỆ THỐNG CẢNH BÁO SỚM BÙNG PHÁT (XGBOOST + TREESHAP) & PHÁT HIỆN BẤT THƯỜNG (ISOLATION FOREST)",
        page_break=True,
    )

    add_body_para(
        doc,
        "Cụm Dashboard 3 (Slug: covid19-early-warning, gồm 7 biểu đồ chia làm 3 phân khu) đại diện cho bước nhảy từ "
        "Phân tích Mô tả (Descriptive Analytics) sang Phân tích Dự báo & Giải thích Mô hình (Predictive & Explainable AI - XAI). "
        "Trọng tâm của bảng điều khiển là dự báo sớm trước H = 2 tuần xem quốc gia nào sắp xảy ra bùng phát dịch "
        "(định nghĩa chặt chẽ: tỷ lệ ca mắc sau 2 tuần tăng gấp ≥ 1,5 lần tuần hiện tại VÀ đạt tối thiểu ≥ 10 ca / 100.000 dân để loại bỏ nhiễu số nhỏ), "
        "giải thích rõ 3 lý do cốt lõi đằng sau mỗi cảnh báo bằng TreeSHAP và đồng thời quét phát hiện 1.130 tuần dị thường lịch sử bằng Isolation Forest.",
    )

    add_screenshot_figure(
        doc,
        shots_dir / "d3_part12.png",
        "Hình 4.1. Cụm Dashboard 3 (Phần 1 & Phần 2) — Bản đồ Thế giới cảnh báo sớm 2 tuần tới, Cơ cấu mức cảnh báo, Đối sánh 3 mô hình trên tập kiểm thử Purged Time Split & Top 10 đặc trưng quan trọng nhất.",
    )

    add_screenshot_figure(
        doc,
        shots_dir / "d3_part3.png",
        "Hình 4.2. Cụm Dashboard 3 (Bảng Xếp hạng Quốc gia kèm cột giải thích cục bộ TreeSHAP & Phần 3 Cô lập 1.130 tuần bất thường bằng Isolation Forest).",
    )

    add_sub_heading(doc, "4.1. Bố cục 3 Phân khu & 7 Biểu đồ của Cụm Dashboard 3")
    add_styled_table(
        doc,
        headers=["Phân khu", "Mã & Tên biểu đồ", "Loại biểu đồ", "Kích thước lưới", "View DWH nguồn"],
        rows=[
            ["Phần 1:\nGiám sát Toàn cầu", "3.1. Bản đồ Thế giới: Xác suất Bùng phát Dịch trong 2 Tuần tới", "World Map (cca3)", "8/12 × 56", "vw_early_warning_latest"],
            ["Phần 1:\nGiám sát Toàn cầu", "3.2. Tỷ lệ Quốc gia theo Mức Cảnh báo Sớm", "Donut (pie)", "4/12 × 56", "vw_early_warning_latest"],
            ["Phần 2:\nKiểm định & XAI", "3.3. Đối sánh Độ chính xác của 3 Mô hình Dự báo trên Tập Kiểm thử", "Grouped Bar", "6/12 × 54", "vw_early_warning_evaluation"],
            ["Phần 2:\nKiểm định & XAI", "3.4. 10 Yếu tố Ảnh hưởng Lớn nhất đến Nguy cơ Bùng phát Dịch", "Bar (dist_bar)", "6/12 × 54", "vw_early_warning_feature_importance"],
            ["Phần 2:\nKiểm định & XAI", "3.5. Bảng Xếp hạng Cảnh báo Sớm theo Quốc gia (Kỳ Dự báo Mới nhất)", "Full-width Table", "12/12 × 58", "vw_early_warning_latest"],
            ["Phần 3:\nIsolation Forest", "3.6. Phân loại Tuần Bất thường Dịch tễ Toàn cầu (Isolation Forest)", "Donut (pie)", "5/12 × 52", "vw_covid_anomalies"],
            ["Phần 3:\nIsolation Forest", "3.7. Bảng Chi tiết các Tuần Bất thường Dịch tễ Toàn cầu (Isolation Forest)", "Table (table)", "7/12 × 52", "vw_covid_anomalies"],
        ],
        widths_cm=[2.8, 5.4, 2.5, 2.3, 3.5],
        font_pt=9.5,
    )

    add_sub_heading(doc, "4.2. Phân tích Chuyên sâu Từng Biểu đồ Thành phần")

    add_chart_deep_dive_card(
        doc,
        "Biểu đồ 3.1 & 3.2: Bản đồ Thế giới Xác suất Bùng phát 2 Tuần tới & Tỷ lệ Mức Cảnh báo Sớm",
        "Loại: world_map (8/12 cột) + pie donut (4/12 cột)  |  Nguồn: dwh.vw_early_warning_latest",
        "Bản đồ ánh xạ theo mã quốc gia chuẩn ISO-3 (country_fieldtype = 'cca3') với 2 lớp thông tin lồng nhau: màu nền quốc gia biểu diễn MAX(surge_probability) * 100 (%), còn kích thước vòng tròn tâm quốc gia biểu diễn quy mô ca mắc hiện tại MAX(cases_per_100k). Biểu đồ vòng bên phải phân loại các quốc gia theo ngưỡng quyết định tối ưu F1 (decision_threshold = 0,64): Nguy cơ cao (≥ 64%), Cần theo dõi (32% – 64%) và Nguy cơ thấp (< 32%).",
        "Cho phép trung tâm kiểm soát dịch bệnh định vị ngay lập tức các “điểm nóng” địa lý theo châu lục (ví dụ cụm các nước Đông – Trung Âu hoặc Nam Thái Bình Dương đang chuyển màu đậm) đồng thời nắm tỷ lệ an toàn chung toàn cầu.",
        "Tại kỳ dự báo mới nhất trong Kho dữ liệu, phần lớn quốc gia nằm ở vùng Xanh (Nguy cơ thấp), nhưng mô hình vẫn tách riêng một nhóm nhỏ quốc gia ở mức Cần theo dõi (Vàng) và Nguy cơ cao (Đỏ) có gia tốc lây nhiễm ngắn hạn vượt ngưỡng báo động 64%.",
    )

    add_chart_deep_dive_card(
        doc,
        "Biểu đồ 3.3: Đối sánh Độ chính xác của 3 Mô hình Dự báo trên Tập Kiểm thử Độc lập",
        "Loại: dist_bar (5 thước đo × 3 mô hình)  |  Nguồn: dwh.vw_early_warning_evaluation  |  Bố cục: 6/12 cột",
        "Đánh giá nghiêm ngặt theo phương pháp Chia tập thời gian có khoảng trống chống rò rỉ (Purged Time Split: 44.520 mẫu Train, chèn khoảng trống Purge Gap 2 tuần để triệt tiêu chồng lấn nhãn tương lai t+2, kiểm thử độc lập trên 11.006 mẫu Test giai đoạn sau). So sánh 5 chỉ số: ROC-AUC, PR-AUC, F1-Score, Recall và Precision.",
        "Vì sự kiện bùng phát dịch trên tập kiểm thử là lớp thiểu số rất hiếm (tỷ lệ dương tính chỉ vài phần trăm), chỉ số PR-AUC (Precision–Recall AUC — cột màu cam) và F1-Score là hai thước đo phản ánh trung thực nhất năng lực bắt trúng ổ dịch mà không báo động giả tràn lan.",
        "Mô hình chính XGBoost (Cây tăng cường) dẫn đầu toàn diện với ROC-AUC = 0,925, PR-AUC = 0,270 và F1 = 0,356 — bỏ xa Hồi quy Logistic (ROC-AUC = 0,876; PR-AUC = 0,165; F1 = 0,282) và vượt gấp gần 4 lần về PR-AUC so với Luật ngưỡng cơ sở Tăng ≥ 25%/tuần (ROC-AUC = 0,728; PR-AUC = 0,070; F1 = 0,161). Nhóm cũng kiểm chứng thêm mô hình Ablation bỏ biến cluster_id đạt ROC-AUC = 0,926, chứng minh 100% không có rò rỉ thông tin từ K-Means.",
    )

    add_chart_deep_dive_card(
        doc,
        "Biểu đồ 3.4: 10 Yếu tố Ảnh hưởng Lớn nhất đến Nguy cơ Bùng phát Dịch (Global Feature Importance)",
        "Loại: dist_bar (lọc importance_rank <= 10)  |  Nguồn: dwh.vw_early_warning_feature_importance  |  Bố cục: 6/12 cột",
        "Trích xuất trọng số đóng góp toàn cục (Gain Importance quy đổi ra tỷ lệ %) của 18 đặc trưng đầu vào không rò rỉ tương lai (gồm 4 biến trễ ca mắc, trung bình/độ lệch chuẩn trượt 4 tuần, tốc độ tăng 1–2 tuần, gia tốc, tử vong, CFR, độ phủ vắc-xin, chu kỳ mùa sin/cos, xu hướng toàn cầu và nhãn cụm K-Means).",
        "Các cột xếp theo thứ tự giảm dần từ trái sang phải cho biết mô hình XGBoost dựa vào tín hiệu dịch tễ nào nhiều nhất khi phán đoán khả năng bùng phát sau 2 tuần.",
        "Đứng đầu là Mức ca mắc hiện tại log/100k (17,98%), Trung bình ca mắc 4 tuần (12,64%), Tốc độ tăng ca 1 tuần (10,40%), Tốc độ tăng ca 2 tuần (10,04%) và Độ biến động ca mắc 4 tuần (7,57%). Kết quả này hoàn toàn phù hợp với quy luật truyền nhiễm học: nền lây nhiễm gần nhất kết hợp với vận tốc và độ dao động ngắn hạn quyết định đà bùng phát 14 ngày tới.",
    )

    add_chart_deep_dive_card(
        doc,
        "Biểu đồ 3.5: Bảng Xếp hạng Cảnh báo Sớm theo Quốc gia Tích hợp Giải thích Cục bộ TreeSHAP",
        "Loại: table (toàn chiều ngang 12/12 cột)  |  Sắp xếp: Xác suất bùng phát (%) giảm dần",
        "Hiển thị country_code, country_name, week_start, alert_level_vi, cột văn bản giải thích tự động top_reasons_vi và 4 chỉ số định lượng (Xác suất bùng phát %, Ca mắc hiện tại/100k, Tăng trưởng tuần %, Ngưỡng báo động 64%).",
        "Thay vì chỉ đưa ra một con số xác suất “hộp đen” như 85,8%, cột Giải thích TreeSHAP (3 yếu tố chính) tính toán giá trị đóng góp log-odds riêng cho đúng dòng quốc gia đó (pred_contribs=True) để chỉ đích danh 3 biến nào đang đẩy rủi ro tăng cao nhất.",
        "Ví dụ thực tế ngay trên bảng: Romania (xác suất 85,8%, ca hiện tại 23,6/100k, tăng +54,5%/tuần) được giải thích rõ nhờ “Tốc độ tăng 2 tuần (tăng rủi ro +0,58); Tốc độ tăng 1 tuần (+0,54); Mức ca mắc hiện tại (+0,44)”. Điều này giúp chuyên gia dịch tễ kiểm chứng ngay tính hợp lý của từng cảnh báo trước khi ban hành khuyến cáo đi lại.",
        accent_hex="0F766E",
        accent_color=TEAL,
    )

    add_chart_deep_dive_card(
        doc,
        "Biểu đồ 3.6 & 3.7: Phát hiện & Phân loại 1.130 Tuần Bất thường Lịch sử Toàn cầu (Isolation Forest)",
        "Loại: pie donut (5/12 cột) + table (7/12 cột)  |  Nguồn: dwh.vw_covid_anomalies (model_version = 'iforest-v1')",
        "Thuật toán rừng cô lập Isolation Forest (n_estimators = 200, contamination = 0,02) quét không giám sát trên không gian 5 chiều (log ca mắc, log tử vong, biến động ca tuần, Z-score ca mắc nội quốc gia, Z-score tử vong nội quốc gia) để cô lập đúng 2% quan sát dị thường nhất (1.130 / 56.477 tuần), sau đó phân loại hậu nghiệm thành 3 nhóm nghiệp vụ.",
        "Biểu đồ vòng bên trái cho biết cơ cấu bản chất của các điểm dị thường trên dữ liệu y tế thế giới; bảng chi tiết bên phải xếp hạng các tuần có Anomaly Score cao nhất kèm câu diễn giải tự động (explanation_vi).",
        "Một phát hiện cực kỳ sâu sắc về chất lượng dữ liệu y tế toàn cầu: trong 1.130 tuần bất thường, có tới 570 tuần (50,4%) là Nhiễu dồn / hiệu chỉnh báo cáo (do các quốc gia ngừng nhập liệu dịp nghỉ lễ rồi xả bù hàng chục nghìn ca vào một tuần duy nhất hoặc điều chỉnh hồi tố), 532 tuần (47,1%) là Tử vong tăng dị thường (tỷ lệ CFR vọt bất thường) và 28 tuần (2,5%) là Đột biến ca mắc cục bộ thực sự. Việc tách riêng lớp nhiễu báo cáo giúp bảo vệ nhà phân tích không đưa ra nhận định sai lầm từ các đỉnh giả tạo.",
        accent_hex="0F766E",
        accent_color=TEAL,
    )

    # ==========================================================================
    # CHƯƠNG 5: CỤM DASHBOARD 4 — CDC ẨN DANH, LUẬT APRIORI & CẢNH BÁO KAFKA
    # ==========================================================================
    add_chapter_heading(
        doc,
        "CHƯƠNG 5. CỤM DASHBOARD 4: GIÁM SÁT THỜI GIAN THỰC CDC (BỆNH NHÂN ẨN DANH & TIÊM CHỦNG), LUẬT KẾT HỢP APRIORI & CẢNH BÁO Ổ DỊCH KAFKA",
        page_break=True,
    )

    add_body_para(
        doc,
        "Nếu 3 Cụm Dashboard đầu tiên khai thác nguồn dữ liệu vĩ mô quốc tế theo lô hàng ngày (Batch ETL qua Apache Airflow), "
        "thì Cụm Dashboard 4 (Slug: covid19-cdc-patients-vaccination, gồm 9 biểu đồ chia làm 3 phân khu) là minh chứng sống động cho "
        "nhánh xử lý dữ liệu vận hành thời gian thực nội bộ (MySQL OLTP → Debezium Binlog Connector → Apache Kafka → Python CDC Consumer → PostgreSQL DWH). "
        "Bảng điều khiển này tích hợp trọn vẹn 3 trụ cột kỹ thuật cao: (1) Đồng bộ tức thì dưới 2 giây kèm cơ chế ẩn danh hóa PII từ trong thiết kế (Privacy-by-Design); "
        "(2) Khai phá Luật kết hợp dịch tễ Apriori / FP-Growth tìm tổ hợp bệnh nền – mũi tiêm nhạy cảm nhất; và (3) Phát hiện ổ dịch bùng phát trực tuyến ngay trên dòng sự kiện Kafka.",
    )

    add_screenshot_figure(
        doc,
        shots_dir / "d4_part1.png",
        "Hình 5.1. Cụm Dashboard 4 (Phần 1) — Hai thẻ Big Number KPI thời gian thực, Tình trạng sức khỏe theo nhóm tuổi, Cơ cấu bệnh nền, Lượt tiêm theo vắc-xin & Bảng thống kê Tỉnh / Thành phố.",
    )

    add_screenshot_figure(
        doc,
        shots_dir / "d4_part23.png",
        "Hình 5.2. Cụm Dashboard 4 (Phần 2 & Phần 3) — Top 10 Luật kết hợp có Lift cao nhất, Bảng 40 Luật kết hợp Apriori & Bảng Cảnh báo Ổ dịch Thời gian thực từ luồng Kafka CDC.",
    )

    add_sub_heading(doc, "5.1. Bố cục 3 Phân khu & 9 Biểu đồ của Cụm Dashboard 4")
    add_styled_table(
        doc,
        headers=["Phân khu", "Mã & Tên biểu đồ", "Loại biểu đồ", "Kích thước lưới", "View DWH nguồn"],
        rows=[
            ["Phần 1:\nĐồng bộ CDC", "4.1. Tổng số Hồ sơ Bệnh nhân Đã Đồng bộ Ẩn danh", "Big Number KPI", "6/12 × 36", "vw_dashboard_patients"],
            ["Phần 1:\nĐồng bộ CDC", "4.2. Tổng số Mũi tiêm Đã Ghi nhận Thời gian thực", "Big Number KPI", "6/12 × 36", "vw_dashboard_vaccinations"],
            ["Phần 1:\nĐồng bộ CDC", "4.3. Phân bố Tình trạng Sức khỏe theo Nhóm Tuổi", "Stacked Bar", "7/12 × 52", "vw_dashboard_patients"],
            ["Phần 1:\nĐồng bộ CDC", "4.4. Cơ cấu Nhóm Bệnh nền của Bệnh nhân", "Donut (pie)", "5/12 × 52", "vw_dashboard_patients"],
            ["Phần 1:\nĐồng bộ CDC", "4.5. Số Lượt Tiêm theo Loại Vắc-xin & Nhóm Tuổi", "Grouped Bar", "6/12 × 52", "vw_vaccination_by_patient"],
            ["Phần 1:\nĐồng bộ CDC", "4.6. Bảng Thống kê Bệnh nhân, Ca Dương tính & Bệnh nền theo Tỉnh / Thành phố", "Table (table)", "6/12 × 52", "vw_dashboard_patients"],
            ["Phần 2:\nLuật Apriori", "4.7. Top 10 Luật Kết hợp Dịch tễ có Độ nâng (Lift) Cao nhất", "Grouped Bar", "6/12 × 58", "vw_patient_association_rules"],
            ["Phần 2:\nLuật Apriori", "4.8. Bảng Khai phá Luật Kết hợp Bệnh nhân & Tiêm chủng (Apriori / FP-Growth)", "Table (table)", "6/12 × 58", "vw_patient_association_rules"],
            ["Phần 3:\nKafka Outbreak", "4.9. Bảng Cảnh báo Ổ dịch Bất thường Thời gian thực (Kafka CDC)", "Full-width Table", "12/12 × 46", "vw_realtime_anomalies"],
        ],
        widths_cm=[2.6, 5.6, 2.5, 2.3, 3.5],
        font_pt=9.5,
    )

    add_sub_heading(doc, "5.2. Phân tích Chuyên sâu Từng Biểu đồ Thành phần")

    add_chart_deep_dive_card(
        doc,
        "Biểu đồ 4.1 & 4.2: Bộ đôi Thẻ KPI Thời gian thực (Hồ sơ Bệnh nhân Ẩn danh & Mũi tiêm Ghi nhận)",
        "Loại: big_number_total (6/12 cột × 2)  |  Nguồn: vw_dashboard_patients & vw_dashboard_vaccinations",
        "Thẻ trái tính SUM(patient_count) trên bảng dwh.dim_patient (loại bỏ các bản ghi giữ chỗ tạm is_placeholder = FALSE); Thẻ phải tính SUM(vaccination_count) trên bảng sự kiện dwh.fact_vaccination.",
        "Đây là hai đồng hồ kiểm chứng trực quan nhất khi demo luồng CDC trực tiếp trước Hội đồng: ngay khi chạy lệnh chèn bệnh nhân hoặc mũi tiêm mới vào MySQL OLTP (cổng 3307), chỉ sau 1–2 giây bấm F5 trên Dashboard, hai con số KPI này lập tức nhảy tăng tương ứng.",
        "Hệ thống đang đồng bộ ổn định 1.520 hồ sơ bệnh nhân ẩn danh (đã cắt bỏ 100% cột họ tên full_name và mã băm căn cước citizen_hash ngay tại tầng Python Consumer trước khi chạm tới PostgreSQL) cùng 2.910 mũi tiêm chủng chi tiết.",
    )

    add_chart_deep_dive_card(
        doc,
        "Biểu đồ 4.3 & 4.4: Phân bố Tình trạng Sức khỏe theo Nhóm Tuổi & Cơ cấu Nhóm Bệnh nền",
        "Loại: Stacked Bar (7/12 cột) + Donut Chart (5/12 cột)  |  Nguồn: dwh.vw_dashboard_patients",
        "Biểu đồ cột chồng nhóm theo 4 dải tuổi chuẩn hóa từ năm sinh (1. Dưới 18 tuổi, 2. Từ 18 – 39 tuổi, 3. Từ 40 – 59 tuổi, 4. Từ 60 tuổi trở lên) phân tách theo 4 trạng thái lâm sàng (Dương tính COVID-19, Nghi nhiễm, Đã khỏi bệnh, Bình thường). Biểu đồ vòng bên phải thống kê tỷ lệ 6 nhóm bệnh nền mạn tính.",
        "So sánh chiều cao phần màu Cam/Đỏ (Dương tính COVID-19) giữa các cột tuổi để nhận diện nhóm dân số dễ tổn thương nhất, kết hợp đối chiếu tỷ lệ bệnh nền đi kèm.",
        "Nhóm tuổi lao động 18–39 và trung niên 40–59 có tổng số lượng hồ sơ khai báo lớn nhất, nhưng tỷ trọng ca Dương tính COVID-19 trên tổng số người trong nhóm lại gia tăng rõ rệt ở người từ 60 tuổi trở lên và những người mang bệnh nền Tăng huyết áp, Tiểu đường, Tim mạch.",
    )

    add_chart_deep_dive_card(
        doc,
        "Biểu đồ 4.5 & 4.6: Số Lượt Tiêm theo Loại Vắc-xin & Bảng Thống kê Địa phương theo Tỉnh / Thành phố",
        "Loại: Grouped Bar (6/12 cột) + Table (6/12 cột)  |  Nguồn: vw_vaccination_by_patient & vw_dashboard_patients",
        "Biểu đồ 4.5 nối khóa giả danh patient_id giữa fact_vaccination và dim_patient để đếm số mũi tiêm theo 4 loại vắc-xin (Pfizer-BioNTech, AstraZeneca, Moderna, VeroCell) chia theo từng độ tuổi. Biểu đồ 4.6 dùng biểu thức SQL có điều kiện SUM(CASE WHEN health_status = 'CONFIRMED_COVID' ...) và SUM(CASE WHEN comorbidity <> 'None' ...) nhóm theo Tỉnh / Thành phố.",
        "Đánh giá cơ cấu phân bổ nguồn vắc-xin theo lứa tuổi và giám sát nhanh các địa phương đang có mật độ ca dương tính lẫn bệnh nhân nền cao nhất cả nước.",
        "Pfizer-BioNTech và AstraZeneca chiếm tỷ trọng mũi tiêm chủ lực trên mọi nhóm tuổi trưởng thành; trên bảng địa phương, các đô thị và trung tâm công nghiệp lớn như TP. Hồ Chí Minh (396 BN, 118 ca dương tính), Hà Nội (355 BN, 96 ca dương tính), Bình Dương (177 BN, 57 ca dương tính) và Đồng Nai (135 BN, 33 ca dương tính) dẫn đầu quy mô giám sát, với hiển thị tiếng Việt Unicode chuẩn xác 100%.",
    )

    add_chart_deep_dive_card(
        doc,
        "Biểu đồ 4.7 & 4.8: Khai phá Luật Kết hợp Dịch tễ Bệnh nhân & Tiêm chủng (Apriori / FP-Growth)",
        "Loại: Grouped Bar Top 10 (6/12 cột) + Table Top 40 luật (6/12 cột)  |  Nguồn: dwh.vw_patient_association_rules",
        "Mỗi bệnh nhân ẩn danh được biến đổi thành một giỏ giao dịch 5 chiều: {Nhóm tuổi, Giới tính, Bệnh nền, Số mũi đã tiêm (0 / 1 / 2 / ≥3 mũi), Loại vắc-xin chính} ⇒ {Kết cục sức khỏe}. Thuật toán Apriori lọc các tập phổ biến thỏa min_support = 0,015 (≥ 1,5% tổng bệnh nhân), min_confidence = 0,45 và min_lift = 1,25 để rút trích 40 luật mạnh nhất xếp theo Độ nâng (Lift) giảm dần.",
        "Trên biểu đồ 4.7, cột xanh đậm biểu diễn Độ nâng Lift (cho biết tổ hợp điều kiện vế trái làm tăng nguy cơ kết cục vế phải lên gấp bao nhiêu lần so với mức ngẫu nhiên trung bình của quần thể; Lift > 1 là tương quan thuận có ý nghĩa), còn cột cam biểu diễn Độ tin cậy Confidence (xác suất có điều kiện P(Y | X)).",
        "Thuật toán tự động phát hiện những quy luật y học cực kỳ sắc bén mà thống kê đơn biến dễ bỏ sót: Luật #1 [Bệnh nền: Tiểu đường + Tiêm chủng: Chưa tiêm (0 mũi)] ⇒ [Dương tính COVID-19] đạt Confidence = 82,8% và Lift = 2,96x (cao gần gấp 3 lần mặt bằng chung, Conviction = 4,18); Luật #2 [Giới tính: Nam + Chưa tiêm (0 mũi) + Tuổi: Từ 60 trở lên] ⇒ [Dương tính COVID-19] đạt Confidence = 78,1%, Lift = 2,79x; Luật #3 [Bệnh nền: Tăng huyết áp + Mới tiêm 1 mũi] ⇒ [Dương tính COVID-19] đạt Confidence = 73,8%, Lift = 2,64x. Ngược lại, các tổ hợp đã tiêm đủ ≥ 2–3 mũi gắn chặt với kết cục Bình thường / Đã khỏi bệnh.",
        accent_hex="0F766E",
        accent_color=TEAL,
    )

    add_chart_deep_dive_card(
        doc,
        "Biểu đồ 4.9: Bảng Cảnh báo Ổ dịch Bất thường Thời gian thực trên Luồng Kafka CDC",
        "Loại: Full-width Table (12/12 cột)  |  Nguồn: dwh.vw_realtime_anomalies  |  Độ trễ đầu–cuối: < 3 giây",
        "Ngay bên trong tiến trình cdc/consumer.py, lớp StreamingOutbreakDetector duy trì bộ nhớ đệm cửa sổ trượt 300 giây (5 phút) đếm số sự kiện CONFIRMED_COVID mới phát sinh theo từng Tỉnh / Thành phố và tính chỉ số lệch chuẩn không gian Z-score so với mặt bằng các tỉnh còn lại (ngưỡng kích hoạt: ≥ 5 ca dương tính trong 300s VÀ Z-score ≥ 2,5, kèm cơ chế cooldown 120 giây chống spam cảnh báo trùng).",
        "Bảng hiển thị mã cảnh báo, địa phương phát hiện ổ dịch, mức độ khẩn cấp (CẢNH BÁO CAO khi Z ≥ 3,5 hoặc CẢNH BÁO SỚM khi Z ≥ 2,5), thông điệp tiếng Việt chi tiết, số ca dương tính trong cửa sổ 300 giây, mức nền tỉnh khác và chỉ số Z-Score.",
        "Khi kích hoạt kịch bản bùng phát cụm ca bệnh tại Hà Nội (scripts/demo_realtime_outbreak.ps1), hệ thống lập tức bắt được 8 ca dương tính dồn dập trong 300 giây (so với nền tỉnh khác = 1,0 ca), tính ra Z-Score = 4,95 — mức CẢNH BÁO CAO và đẩy thẳng lên cả Cụm Dashboard 4 lẫn biểu ngữ báo động đỏ trên Cổng AI (:8501) trong chưa đầy 3 giây!",
        accent_hex="B91C1C",
        accent_color=CRIMSON,
    )

    # ==========================================================================
    # CHƯƠNG 6: CỔNG TƯƠNG TÁC AI & GIÁM SÁT DỊCH TỄ COVID-19 (STREAMLIT :8501)
    # ==========================================================================
    add_chapter_heading(
        doc,
        "CHƯƠNG 6. ĐẶC TẢ CỔNG TƯƠNG TÁC AI & GIÁM SÁT DỊCH TỄ COVID-19 (STREAMLIT PORTAL — CỔNG 8501)",
        color=TEAL,
        hex_border="0F766E",
        page_break=True,
    )

    add_body_para(
        doc,
        "Cổng Tương tác AI & Giám sát Dịch tễ COVID-19 (chạy độc lập trong container ai-portal tại địa chỉ http://localhost:8501, "
        "mã nguồn tại portal/app.py) là mảnh ghép hoàn thiện trải nghiệm người dùng cuối của đồ án. "
        "Khác hoàn toàn với trang HTML tĩnh, ứng dụng Streamlit giữ kết nối WebSocket hai chiều với trình duyệt, "
        "truy vấn trực tiếp PostgreSQL DWH (cache thông minh TTL = 20 giây kèm nút “Làm mới dữ liệu DWH” tức thì ở thanh bên trái) "
        "và nạp trực tiếp đối tượng mô hình học máy early_warning_model.pkl để thực thi suy luận thời gian thực trên 4 phân hệ (Tabs):",
    )

    add_sub_heading(doc, "6.1. Biểu ngữ Báo động Đỏ Kafka CDC & Tab 1: Mô phỏng Kịch bản “What-If” (XGBoost & TreeSHAP)", color=TEAL)
    add_screenshot_figure(
        doc,
        shots_dir / "ai_tab1.png",
        "Hình 6.1. Giao diện Cổng Tương tác AI (:8501) — Biểu ngữ cảnh báo ổ dịch Kafka ở đầu trang, Thanh điều khiển nhanh & Tab 1 Mô phỏng kịch bản “What-If” trên mô hình XGBoost + Biểu đồ phân rã TreeSHAP.",
    )
    add_bullet_list(
        doc,
        [
            (
                "Biểu ngữ Cảnh báo Ổ dịch Thời gian thực toàn cục (Global Kafka Alert Banner): ",
                "Đặt ngay dưới tiêu đề chính của cổng web để luôn hiển thị dù người dùng đang mở bất kỳ Tab nào. "
                "Truy vấn trực tiếp bản ghi mới nhất từ dwh.vw_realtime_anomalies và quy đổi sang múi giờ Việt Nam "
                "(AT TIME ZONE 'Asia/Ho_Chi_Minh') giúp trực ban dịch tễ nhận biết ngay lập tức khi có địa phương vượt ngưỡng Z-Score.",
            ),
            (
                "Cột trái Tab 1 — 7 Tham số Giả định Dịch tễ Đầu vào: ",
                "Người dùng điều chỉnh trực quan 6 thanh trượt liên tục và 1 hộp chọn: (1) Số ca mắc tuần này / 100.000 dân (0 – 1.500); "
                "(2) Tốc độ tăng ca so với tuần trước (-80% đến +300%); (3) Tốc độ tăng ca so với 2 tuần trước (-80% đến +400%); "
                "(4) Số ca tử vong tuần này / 100.000 dân (0 – 20); (5) Độ phủ tiêm chủng đầy đủ (0% – 100% dân số); "
                "(6) Xu hướng tăng trung bình toàn cầu cùng tuần (-40% đến +100%); và (7) Nhóm mức dịch K-Means hiện tại (Cụm 0 → Cụm 3).",
            ),
            (
                "Cột phải Tab 1 — Suy luận Mô hình Thật & Biểu đồ Ngang TreeSHAP 8 Đặc trưng: ",
                "Từ 7 đầu vào giả định, hệ thống tái tạo đầy đủ vector 18 đặc trưng chuẩn nhân quả (nội suy các biến trễ log_cases_lag_1..3, "
                "trung bình trượt và độ lệch chuẩn 4 tuần, gia tốc lây nhiễm growth_accel, tỷ lệ CFR và độ phủ ≥ 1 mũi), sau đó gọi trực tiếp "
                "estimator.predict_proba(X_input) để hiển thị Thẻ Xác suất Bùng phát sau 2 tuần (đổi màu viền Xanh / Vàng / Đỏ theo ngưỡng 64%). "
                "Ngay bên dưới, lệnh booster.predict(dmat, pred_contribs=True) trích xuất giá trị đóng góp TreeSHAP (đơn vị log-odds) và vẽ biểu đồ "
                "thanh ngang Plotly cho Top 8 yếu tố mạnh nhất: thanh Đỏ hướng sang phải là yếu tố đẩy nguy cơ bùng phát tăng lên, thanh Xanh hướng sang trái là yếu tố bảo vệ kéo nguy cơ giảm xuống.",
            ),
            (
                "Phần dưới Tab 1 — Bảng Xếp hạng 15 Quốc gia Nguy cơ Cao nhất Thực tế: ",
                "Kết nối trực tiếp dwh.vw_early_warning_latest giúp người dùng đối chiếu kết quả mô phỏng giả định bên trên với danh sách cảnh báo thực tế của thế giới.",
            ),
        ],
        bullet_color=TEAL,
    )

    add_sub_heading(doc, "6.2. Tab 2: Tra cứu Nguy cơ Cá nhân theo Luật Kết hợp Dịch tễ (Apriori / FP-Growth)", color=TEAL)
    add_screenshot_figure(
        doc,
        shots_dir / "ai_tab2.png",
        "Hình 6.2. Cổng Tương tác AI (:8501) — Tab 2: Tra cứu Nguy cơ Bệnh nhân 5 chiều đối chiếu trực tiếp với Tập Luật kết hợp Apriori.",
    )
    add_bullet_list(
        doc,
        [
            (
                "Giao diện Lưới 2 Hàng Thoáng & Chuẩn hóa Tập Hạng mục (Itemset Construction): ",
                "Hàng 1 gồm 3 hộp chọn (Nhóm tuổi, Giới tính, Bệnh nền); Hàng 2 gồm 2 hộp chọn (Trạng thái tiêm chủng, Loại vắc-xin chính; "
                "tự động lược bỏ hạng mục vắc-xin nếu người dùng chọn “Chưa tiêm 0 mũi” để đảm bảo tính nhất quán logic y khoa).",
            ),
            (
                "Thuật toán Khớp Tập con Tiền đề (Antecedent Subset Matching): ",
                "Ứng dụng tải danh sách luật kết hợp phiên bản apriori-v1 từ dwh.vw_patient_association_rules và kiểm tra điều kiện tập con "
                "ant_set.issubset(user_items). Mọi quy luật mà hồ sơ bệnh nhân thỏa mãn toàn bộ điều kiện vế trái đều được trích lọc và sắp xếp theo Lift, Confidence giảm dần.",
            ),
            (
                "Phân tầng Hộp Cảnh báo Lâm sàng Thông minh: ",
                "Nếu luật mạnh nhất dẫn tới kết cục Dương tính COVID-19 (như ví dụ Nam, Từ 60 trở lên, Tăng huyết áp, Mới tiêm 1 mũi AstraZeneca khớp 7 luật với Confidence = 73,8%, Lift = 2,64x), "
                "hệ thống bật hộp báo động đỏ khuyến nghị tiêm đủ liều/nhắc lại và tầm soát sớm; nếu khớp nhóm luật bảo vệ sẽ hiển thị hộp xanh xác nhận nguy cơ thấp; nếu không rơi vào luật đột biến nào sẽ thông báo mức rủi ro tương đương nền chung.",
            ),
        ],
        bullet_color=TEAL,
    )

    add_sub_heading(doc, "6.3. Tab 3: Quỹ đạo Phân cụm Lịch sử Quốc gia & Mô phỏng Dự phóng Chuỗi Markov P^k", color=TEAL)
    add_screenshot_figure(
        doc,
        shots_dir / "ai_tab3.png",
        "Hình 6.3. Cổng Tương tác AI (:8501) — Tab 3: Quỹ đạo phân cụm lịch sử của Việt Nam (VNM) tích hợp dấu X bất thường Isolation Forest & Mô phỏng nhân lũy thừa ma trận Markov P^k.",
    )
    add_bullet_list(
        doc,
        [
            (
                "Đồ thị Quỹ đạo Dịch tễ Đa lớp (K-Means + Isolation Forest Overlay): ",
                "Cho phép chọn bất kỳ quốc gia nào trong hơn 200 quốc gia/vùng lãnh thổ (mặc định mở sẵn Vietnam — VNM). "
                "Mỗi điểm tuần từ 2020 đến 2024 được tô màu theo đúng nhãn cụm K-Means của tuần đó, đồng thời phủ chồng (overlay) "
                "các điểm đánh dấu chữ X màu đỏ tươi tại những tuần bị thuật toán Isolation Forest phát hiện dị thường (khi rê chuột vào chữ X sẽ hiện rõ câu giải thích tiếng Việt).",
            ),
            (
                "Bộ Mô phỏng Dự phóng Ma trận Markov Bậc k (π_k = π_0 · P^k): ",
                "Phần dưới cho phép chọn trạng thái cụm xuất phát ở tuần hiện tại và kéo thanh trượt số tuần dự phóng tiếp theo k từ 1 đến 16 tuần. "
                "Ứng dụng dựng ma trận chuyển trạng thái thực nghiệm 4×4 P trực tiếp từ dwh.vw_cluster_transition, thực hiện phép lũy thừa ma trận "
                "np.linalg.matrix_power(P, k) và vẽ biểu đồ cột phân phối xác suất rơi vào 4 vùng dịch sau k tuần (minh họa rõ quá trình hội tụ dần về phân phối dừng của chuỗi Markov).",
            ),
        ],
        bullet_color=TEAL,
    )

    add_sub_heading(doc, "6.4. Tab 4: Trung tâm Giám sát Bất thường Kép (Kafka CDC Streaming & Isolation Forest)", color=TEAL)
    add_screenshot_figure(
        doc,
        shots_dir / "ai_tab4.png",
        "Hình 6.4. Cổng Tương tác AI (:8501) — Tab 4: Kết hợp giám sát ổ dịch nội địa thời gian thực từ luồng Kafka CDC (giờ VN) và khảo sát 1.130 tuần bất thường toàn cầu bằng Isolation Forest.",
    )
    add_bullet_list(
        doc,
        [
            (
                "Phân khu 1 — Bảng Giám sát Ổ dịch Trực tuyến từ Kafka CDC: ",
                "Hiển thị danh sách cảnh báo ổ dịch thời gian thực theo múi giờ Việt Nam (UTC+7), đối chiếu trực tiếp số ca dương tính trong cửa sổ trượt 300 giây với mức nền trung bình các tỉnh khác và điểm Z-Score.",
            ),
            (
                "Phân khu 2 — Khảo sát Tương tác 1.130 Tuần Dị thường Lịch sử (Isolation Forest): ",
                "Cung cấp 3 thẻ Metric KPI tự động cập nhật theo bộ lọc đa chọn (Multiselect) gồm 3 nhóm nguyên nhân: "
                "Đột biến ca mắc cục bộ, Tử vong tăng dị thường và Nhiễu dồn / hiệu chỉnh báo cáo, giúp người dùng tra cứu linh hoạt Top 200 tuần dị thường lớn nhất thế giới.",
            ),
        ],
        bullet_color=TEAL,
    )

    # ==========================================================================
    # CHƯƠNG 7: KỊCH BẢN DẪN DẮT DEMO LIÊN THÔNG TRƯỚC HỘI ĐỒNG BẢO VỆ
    # ==========================================================================
    add_chapter_heading(
        doc,
        "CHƯƠNG 7. KỊCH BẢN THUYẾT TRÌNH & DEMO LIÊN THÔNG 4 CỤM DASHBOARD VỚI CỔNG TƯƠNG TÁC AI (5 – 7 PHÚT)",
        page_break=True,
    )

    add_body_para(
        doc,
        "Để phát huy tối đa sức mạnh trực quan của hệ thống trong buổi bảo vệ đồ án trước Hội đồng giảng viên, "
        "nhóm có thể trình bày theo mạch câu chuyện 5 bước khép kín từ Vĩ mô → Cơ sở toán học → Dự báo sớm → Luồng thời gian thực → Suy luận tương tác:",
    )

    add_styled_table(
        doc,
        headers=["Bước & Thời lượng", "Màn hình trình chiếu", "Điểm nhấn thuyết trình & Thao tác trực tiếp", "Câu chốt ghi điểm với Hội đồng"],
        rows=[
            [
                "Bước 1\n(60 giây)",
                "Cụm Dashboard 1\n(:8089)",
                "Chỉ vào Biểu đồ Bong bóng & Donut: 56.477 tuần–QG được chuẩn hóa /100k dân và gom thành 4 nhóm rõ rệt; chỉ ra Cụm 2 (Cao – đang tăng) chỉ chiếm 1,4% nhưng có tử vong thấp hơn hẳn Cụm 3 (4,14/100k).",
                "“Chuẩn hóa dân số, log1p và Z-score giúp thuật toán tách đúng bản chất dịch tễ chứ không bị lệch bởi nước đông dân.”",
            ],
            [
                "Bước 2\n(75 giây)",
                "Cụm Dashboard 2\n(:8089)",
                "Chỉ vào Elbow/Silhouette giải thích lý do chọn K=4 thay vì K=5; lướt xuống Bản đồ PCA 2D chỉ vùng màu Cam vọt lên trục tung; chốt bằng bảng Dwell Time (Cụm 2 chỉ lưu 1,02 tuần, Cụm 3 kéo dài 5,65 tuần).",
                "“Nhãn cụm được hệ thống tự sinh bằng phép biến đổi ngược tâm cụm nên tuyệt đối không bao giờ bị lỗi tráo nhãn khi chạy lại.”",
            ],
            [
                "Bước 3\n(90 giây)",
                "Cụm Dashboard 3\n(:8089)",
                "Chỉ vào biểu đồ so sánh 3 mô hình (XGBoost đạt ROC-AUC = 0,925, PR-AUC = 0,270 gấp 4 lần Baseline trên Purged Time Split 2 tuần); chỉ cột Giải thích TreeSHAP trên bảng quốc gia và biểu đồ tròn Isolation Forest (tách 570 tuần nhiễu báo cáo).",
                "“Hệ thống vừa chống rò rỉ dữ liệu tương lai bằng khoảng trống 2 tuần, vừa giải thích minh bạch lý do cảnh báo bằng TreeSHAP.”",
            ],
            [
                "Bước 4\n(90 giây)",
                "Cụm Dashboard 4\n(:8089) + PowerShell",
                "Mở song song cửa sổ lệnh chạy scripts/demo_realtime_outbreak.ps1 (bơm cụm ca dương tính Hà Nội vào MySQL). Bấm F5 trên Dashboard 4 để Hội đồng thấy 2 thẻ KPI nhảy số tức thì và dòng cảnh báo Hà Nội (Z-Score = 4,95) xuất hiện sau < 3 giây.",
                "“Dữ liệu đi qua Debezium Binlog & Kafka được cắt sạch họ tên/CCCD trước khi vào DWH và phát hiện ổ dịch ngay trên dòng chảy.”",
            ],
            [
                "Bước 5\n(90 giây)",
                "Cổng Tương tác AI\n(:8501 — 4 Tab)",
                "Chuyển sang cổng :8501: chỉ banner báo động đỏ vừa đồng bộ sang; ở Tab 1 kéo thanh trượt tốc độ tăng ca & tiêm chủng để thẻ xác suất XGBoost và biểu đồ TreeSHAP biến thiên trực tiếp; mở nhanh Tab 2 (Apriori) & Tab 3 (quỹ đạo Việt Nam + Markov P^k).",
                "“Kết hợp Superset BI và Streamlit AI giúp hệ thống vượt khỏi báo cáo tĩnh để trở thành công cụ mô phỏng hỗ trợ ra quyết định thực thụ.”",
            ],
        ],
        widths_cm=[2.3, 3.0, 6.4, 4.8],
        font_pt=9.5,
    )

    add_callout_box(
        doc,
        "Ghi chú triển khai trên máy bất kỳ khi bảo vệ: ",
        "Toàn bộ 11 containers, 17 DWH Semantic Views, 28 biểu đồ trên 4 Cụm Dashboard Apache Superset và Cổng Tương tác AI Streamlit "
        "đều đã được đóng gói tự động hóa hoàn toàn trong kho mã nguồn GitHub. Khi clone về máy tính mới và chạy docker compose up --build -d, "
        "hệ thống tự động dựng lược đồ Kho dữ liệu, đồng bộ CDC, nạp mô hình và Việt hóa 100% giao diện mà không cần bất kỳ thao tác cấu hình thủ công nào.",
        bg_hex="F0FDFA",
        border_hex="0F766E",
        title_color=TEAL,
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    print(f"[+] ĐÃ XUẤT THÀNH CÔNG TÀI LIỆU WORD CHUYÊN SÂU: {output_path} ({output_path.stat().st_size:,} bytes)")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Sinh tài liệu Word (.docx) giới thiệu chuyên sâu 4 Cụm Dashboard Superset & Cổng Tương tác AI."
    )
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Đường dẫn file .docx đầu ra")
    parser.add_argument("--shots-dir", type=Path, default=DEFAULT_SHOTS_DIR, help="Thư mục chứa 11 ảnh chụp PNG Retina")
    args = parser.parse_args()
    build_dashboard_guide_docx(args.output, args.shots_dir)


if __name__ == "__main__":
    main()
