# -*- coding: utf-8 -*-
"""
Sinh tài liệu Word (.docx) Mô tả Kiến trúc Hệ thống Chi tiết
kèm 3 Sơ đồ Kiến trúc độ phân giải cao (2x Retina PNG):
  - baocao/diagrams/01_kien_truc_tong_the_he_thong.png
  - baocao/diagrams/02_luong_du_lieu_va_chong_xung_dot.png
  - baocao/diagrams/03_ha_tang_docker_11_containers.png

Đầu ra mặc định: baocao/KIEN_TRUC_HE_THONG_CHI_TIET.docx
"""

from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

REPO_ROOT = Path(__file__).resolve().parents[1]
DIAGRAMS_DIR = REPO_ROOT / "baocao" / "diagrams"
DEFAULT_OUTPUT = REPO_ROOT / "baocao" / "KIEN_TRUC_HE_THONG_CHI_TIET.docx"

NAVY = RGBColor(0x1E, 0x3A, 0x8A)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
PURPLE = RGBColor(0x5B, 0x21, 0xB6)
DARK = RGBColor(0x0F, 0x17, 0x2A)
SLATE = RGBColor(0x33, 0x41, 0x55)
MUTED = RGBColor(0x64, 0x74, 0x8B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def set_run_font(run, size_pt=12.0, bold=False, italic=False, color=DARK, font_name="Times New Roman"):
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


def add_field(run, field_name: str):
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> %s </w:instrText>' % (nsdecls("w"), field_name))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.extend([fldChar1, instrText, fldChar2, fldChar3])


def shade_cell(cell, hex_color: str):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))


def set_cell_margins(cell, top=90, bottom=90, left=115, right=115):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_chapter_heading(doc: Document, title: str, color=NAVY, hex_border="1E3A8A", page_break=True):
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
    set_run_font(r, size_pt=14.0, bold=True, color=color)


def add_sub_heading(doc: Document, title: str, color=NAVY):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title)
    set_run_font(r, size_pt=12.5, bold=True, color=color)


def add_body_para(doc: Document, text: str, bold_prefix: str = "", space_after: float = 5.0):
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


def add_bullet_list(doc: Document, items: list[tuple[str, str]], bullet_color=NAVY):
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


def add_callout(doc: Document, title: str, body: str, bg_hex="EFF6FF", border_hex="1E3A8A", title_color=NAVY):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Cm(16.5)
    shade_cell(cell, bg_hex)
    set_cell_margins(cell, top=105, bottom=105, left=145, right=135)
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
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def add_styled_table(doc: Document, headers: list[str], rows: list[list[str]], widths_cm: list[float], header_hex="1E3A8A", font_pt=9.8):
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
        set_cell_margins(cell, top=90, bottom=90, left=95, right=95)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        cell.width = Cm(widths_cm[c_idx])
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        set_run_font(r, size_pt=font_pt, bold=True, color=WHITE)

    for r_idx, row_vals in enumerate(rows):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        tbl.rows[r_idx + 1]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        for c_idx, val in enumerate(row_vals):
            cell = tbl.rows[r_idx + 1].cells[c_idx]
            shade_cell(cell, bg)
            set_cell_margins(cell, top=75, bottom=75, left=95, right=95)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            cell.width = Cm(widths_cm[c_idx])
            p = cell.paragraphs[0]
            p.paragraph_format.line_spacing = 1.18
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            set_run_font(r, size_pt=font_pt, bold=(c_idx == 0), color=DARK)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def add_diagram_figure(doc: Document, img_path: Path, caption: str, width_cm: float = 16.3):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Cm(16.5)
    shade_cell(cell, "FFFFFF")
    set_cell_margins(cell, top=75, bottom=75, left=75, right=75)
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
    p_img.add_run().add_picture(str(img_path), width=Cm(width_cm))

    p_cap = cell.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(0)
    rc = p_cap.add_run(caption)
    set_run_font(rc, size_pt=10.0, italic=True, color=MUTED)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(5)


def build_architecture_doc(output_path: Path) -> None:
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
        rh = hdr.add_run("Tài liệu Mô tả Kiến trúc Hệ thống Chi tiết — Nền tảng Dữ liệu & Khai phá Dịch tễ COVID-19")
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
    # TRANG BÌA & TÓM TẮT ĐIỀU HÀNH KIẾN TRÚC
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
        "TÀI LIỆU MÔ TẢ KIẾN TRÚC HỆ THỐNG CHI TIẾT\n"
        "NỀN TẢNG DỮ LIỆU ĐA NGUỒN, ĐỒNG BỘ THỜI GIAN THỰC CDC\n"
        "& KHAI PHÁ DỮ LIỆU DỊCH TỄ COVID-19"
    )
    set_run_font(r, size_pt=16.0, bold=True, color=NAVY)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(10)
    r = p_sub.add_run(
        "Đặc tả kiến trúc 5 tầng (Hybrid Batch + Streaming CDC), lược đồ Kho dữ liệu Snowflake, "
        "cơ chế chống xung đột Single-Writer/MVCC, 5 mô hình Khai phá dữ liệu và hạ tầng 11 Containers Docker."
    )
    set_run_font(r, size_pt=11.0, italic=True, color=SLATE)

    add_callout(
        doc,
        "Tóm lược Kiến trúc Cốt lõi: ",
        "Hệ thống được xây dựng theo mô hình Kiến trúc Lai (Hybrid Batch ETL + Streaming Log-based CDC) "
        "nhằm giải quyết đồng thời hai bài toán đặc thù của y tế công cộng: (1) tổng hợp và khai phá dữ liệu dịch tễ vĩ mô toàn cầu "
        "theo lô (OWID CSV + WHO REST API → Apache Airflow → MinIO S3 Data Lake → PostgreSQL DWH) và (2) đồng bộ biến động hồ sơ bệnh nhân "
        "– tiêm chủng nội bộ theo thời gian thực với độ trễ < 3 giây kèm ẩn danh hóa PII và phát hiện ổ dịch trực tuyến "
        "(MySQL 8.0 Binlog → Debezium Connect → Apache Kafka → Python CDC Consumer → PostgreSQL DWH).",
    )

    add_sub_heading(doc, "Bảng Tóm tắt 5 Tầng Kiến trúc & Công nghệ Thành phần")
    add_styled_table(
        doc,
        headers=["Tầng kiến trúc", "Công nghệ chủ đạo", "Vai trò & Dữ liệu xử lý", "Tệp cấu hình / Mã nguồn chính"],
        rows=[
            [
                "Tầng 1:\nNguồn Dữ liệu",
                "OWID CSV, WHO API,\nMySQL 8.0 OLTP (:3307)",
                "3 nguồn đa dạng: dịch tễ toàn cầu (~393.903 dòng), đối chiếu WHO và CSDL tiêm chủng nội bộ bật Binlog ROW.",
                "scripts/sql/init-oltp.sql\nscripts/seed_oltp_data.py",
            ],
            [
                "Tầng 2:\nThu thập & Điều phối",
                "Apache Airflow 2.9.3,\nMinIO S3, Debezium 2.5,\nKafka 2.5, CDC Consumer",
                "Nhánh Batch ETL theo lịch vào Data Lake S3; Nhánh Streaming CDC bắt từng sự kiện INSERT/UPDATE/DELETE, cắt PII và dò ổ dịch 300s.",
                "airflow/dags/health_data_pipeline.py\ncdc/consumer.py\nconfig/debezium/*.json",
            ],
            [
                "Tầng 3:\nKho Dữ liệu & Ngữ nghĩa",
                "PostgreSQL 15 Alpine\n(:5433, health_dwh)",
                "Lược đồ Snowflake Schema (bảng Dim/Fact cốt lõi + bảng ML + 17 Semantic Views dwh.vw_* Việt hóa 100%).",
                "scripts/sql/init-dwh.sql\nscripts/sql/upgrade-dwh.sql",
            ],
            [
                "Tầng 4:\nKhai phá Dữ liệu (5 ML)",
                "scikit-learn 1.5.2,\nXGBoost 2.1.4 (TreeSHAP),\nApriori, Isolation Forest",
                "5 mô hình: K-Means + PCA 2D, Chuỗi Markov + Dwell Time, XGBoost H=2w + TreeSHAP, Apriori (40 luật), Isolation Forest (1.130 tuần).",
                "airflow/dags/weekly_covid_kmeans.py\ncovid_cluster_transitions.py\ncovid_early_warning.py\npatient_association_rules.py\ncovid_anomaly_detection.py",
            ],
            [
                "Tầng 5:\nPhục vụ & Tương tác",
                "Apache Superset 3.1.1 (:8089),\nStreamlit AI Portal (:8501)",
                "4 Cụm Dashboard BI (28 biểu đồ khởi tạo qua REST API) kết hợp Cổng AI 4 Tab mô phỏng What-If trên model .pkl thật.",
                "scripts/init_superset_dashboards.py\nportal/app.py",
            ],
        ],
        widths_cm=[3.0, 3.6, 5.7, 4.2],
        font_pt=9.5,
    )

    # ==========================================================================
    # CHƯƠNG 1: KIẾN TRÚC TỔNG THỂ 5 TẦNG
    # ==========================================================================
    add_chapter_heading(
        doc,
        "CHƯƠNG 1. KIẾN TRÚC TỔNG THỂ HỆ THỐNG (HYBRID BATCH ETL + STREAMING CDC)",
        page_break=True,
    )

    add_body_para(
        doc,
        "Sơ đồ tổng thể dưới đây minh họa toàn bộ hành trình của dữ liệu xuyên suốt 5 tầng kiến trúc, "
        "từ thời điểm phát sinh ở các hệ thống nguồn (OWID, WHO, MySQL OLTP) cho tới khi trở thành tri thức trực quan trên "
        "4 Cụm Dashboard Apache Superset và công cụ suy luận tương tác What-If trên Streamlit AI Portal.",
    )

    add_diagram_figure(
        doc,
        DIAGRAMS_DIR / "01_kien_truc_tong_the_he_thong.png",
        "Hình 1.1. Sơ đồ Kiến trúc Tổng thể 5 Tầng của Nền tảng Dữ liệu & Khai phá Dịch tễ COVID-19.",
    )

    add_sub_heading(doc, "1.1. Các Nguyên lý Thiết kế Kiến trúc (Architectural Principles)")
    add_bullet_list(
        doc,
        [
            (
                "Tách biệt luồng Dữ liệu Lịch sử Vĩ mô (Batch) và Dữ liệu Vận hành Tức thời (Streaming CDC): ",
                "Các nguồn công khai bên thứ ba (OWID, WHO) chỉ chốt số liệu theo ngày và không cung cấp quyền truy cập Binlog nên được điều phối theo lô bằng Apache Airflow. "
                "Ngược lại, CSDL bệnh viện nội bộ MySQL OLTP cần độ trễ dưới 3 giây và phải bắt được cả thao tác xóa (DELETE) nên đi qua đường ống Log-based CDC (Debezium + Kafka).",
            ),
            (
                "Lưu trữ Vùng Hạ cánh Bất biến (Immutable Raw Data Lake): ",
                "Mọi tệp dữ liệu thô thu thập từ OWID, WHO và bản chụp đối soát OLTP đều được lưu nguyên trạng phân vùng theo ngày chạy (raw/owid/{ds}/, raw/who/{ds}/, raw/oltp/{ds}/) trên MinIO S3 trước khi biến đổi. "
                "Thiết kế này cho phép chạy lại (Replay/Backfill) khi thay đổi quy tắc làm sạch mà không phụ thuộc kết nối Internet.",
            ),
            (
                "Bảo mật ngay từ Thiết kế (Privacy-by-Design): ",
                "Dữ liệu định danh công dân nhạy cảm (họ tên full_name, mã băm căn cước citizen_hash) bị chặn và loại bỏ hoàn toàn tại cả hai cửa ngõ (Python CDC Consumer và task backup MinIO) trước khi bước vào tầng Kho dữ liệu phân tích.",
            ),
            (
                "Tái lập 100% dưới dạng Mã nguồn (Infrastructure & Dashboard-as-Code): ",
                "Toàn bộ 11 containers Docker, lược đồ SQL (init-dwh.sql, upgrade-dwh.sql), cấu hình Debezium Connector v2, 17 Datasets và 28 biểu đồ Việt hóa trên Superset đều được khởi tạo tự động, lũy đẳng (idempotent) bằng mã nguồn.",
            ),
        ],
    )

    # ==========================================================================
    # CHƯƠNG 2: TẦNG NGUỒN DỮ LIỆU & THU THẬP KÉP (BATCH ETL VS. STREAMING CDC)
    # ==========================================================================
    add_chapter_heading(
        doc,
        "CHƯƠNG 2. ĐẶC TẢ TẦNG NGUỒN DỮ LIỆU & ĐƯỜNG ỐNG THU THẬP KÉP",
        page_break=True,
    )

    add_sub_heading(doc, "2.1. Nhánh Batch ETL trên Apache Airflow & MinIO Data Lake")
    add_body_para(
        doc,
        "Luồng Batch được điều phối bởi Apache Airflow 2.9.3 (LocalExecutor, max_active_runs = 1) thông qua DAG chính "
        "health_data_pipeline (airflow/dags/health_data_pipeline.py) với chuỗi tác vụ có phụ thuộc chặt chẽ:",
    )
    add_bullet_list(
        doc,
        [
            (
                "Thu thập đa nguồn (Extract → MinIO S3): ",
                "Tải tệp CSV dịch tễ toàn cầu OWID (~393.903 dòng, mã ISO-3, 200+ quốc gia), trích xuất chuỗi ngày của 15 quốc gia trọng điểm từ nguồn WHO (mã ISO-2) "
                "và chụp bản sao kiểm toán (đã lọc bỏ cột full_name) từ MySQL OLTP đẩy lên bucket s3://covid19-landing-zone.",
            ),
            (
                "Làm sạch & Nạp Kho dữ liệu (Transform & Load): ",
                "Chuẩn hóa mã quốc gia, lọc các dòng tổng hợp khu vực không phải quốc gia (OWID_*), ép kiểu an toàn cho giá trị thiếu/âm hồi tố và nạp lô tốc độ cao bằng psycopg2.extras.execute_values gói trọn trong 1 Transaction ACID duy nhất.",
            ),
            (
                "Chuỗi 5 Tác vụ Khai phá Dữ liệu Tự động (Downstream ML Tasks): ",
                "Ngay sau khi dữ liệu cốt lõi được commit vào DWH, Airflow lần lượt kích hoạt các mô hình K-Means/PCA, Chuỗi Markov, Cảnh báo sớm XGBoost + TreeSHAP (đồng thời xuất tệp early_warning_model.pkl ra thư mục chia sẻ ./data/models/), Luật kết hợp Apriori và Isolation Forest.",
            ),
        ],
    )

    add_sub_heading(doc, "2.2. Nhánh Streaming Log-based CDC (MySQL Binlog → Debezium → Kafka → Python Consumer)")
    add_body_para(
        doc,
        "Nhánh thời gian thực đảm nhiệm đồng bộ tức thì 3 bảng giao dịch của CSDL tiêm chủng & bệnh nhân nội bộ vaccination_oltp "
        "(patients, vaccination_centers, vaccination_records) với kiến trúc 4 mắt xích:",
    )
    add_bullet_list(
        doc,
        [
            (
                "MySQL 8.0 Binlog chế độ ROW: ",
                "Khởi chạy với các cờ --server-id=1, --log-bin=mysql-bin, --binlog-format=ROW, --binlog-row-image=FULL, ghi nhận đầy đủ ảnh trước (before) và ảnh sau (after) của từng dòng bị thay đổi mà không tốn truy vấn SELECT quét bảng OLTP.",
            ),
            (
                "Debezium Connect 2.5 (Connector v2 tự di trú): ",
                "Python Consumer tự động gọi REST API (:8083) để gỡ connector cũ (vaccination-oltp-connector) và đăng ký vaccination-oltp-connector-v2 bắt trọn 3 bảng vào 3 Kafka topics độc lập dưới tiền tố health_cdc.vaccination_oltp.*.",
            ),
            (
                "Python CDC Consumer (cdc/consumer.py): ",
                "Lắng nghe 3 topics với enable_auto_commit=False; thực thi cắt bỏ PII (full_name, citizen_hash), tạo bản ghi giữ chỗ Placeholder khi bản tin mũi tiêm đến trước hồ sơ bệnh nhân, UPSERT lũy đẳng vào PostgreSQL DWH rồi mới gọi consumer.commit() trên Kafka.",
            ),
            (
                "Phát hiện Ổ dịch Trực tuyến trên Luồng (StreamingOutbreakDetector): ",
                "Duy trì cửa sổ trượt 300 giây (collections.deque) theo từng Tỉnh/Thành phố cho các sự kiện trực tuyến op ∈ {'c', 'u'} có trạng thái CONFIRMED_COVID (loại trừ snapshot 'r'). Khi số ca vượt ngưỡng đột biến (≥ 8 ca/300s), bộ dò tính nền trung bình các tỉnh khác, tính điểm Z-Score, áp dụng cooldown 30s chống spam và ghi thẳng vào dwh.fact_realtime_anomalies với độ trễ < 3 giây.",
            ),
        ],
        bullet_color=TEAL,
    )

    # ==========================================================================
    # CHƯƠNG 3: KHO DỮ LIỆU SNOWFLAKE & TẦNG NGỮ NGHĨA 17 VIEWS
    # ==========================================================================
    add_chapter_heading(
        doc,
        "CHƯƠNG 3. KIẾN TRÚC KHO DỮ LIỆU SNOWFLAKE (POSTGRESQL 15) & TẦNG NGỮ NGHĨA 17 VIEWS",
        page_break=True,
    )

    add_body_para(
        doc,
        "Kho dữ liệu trung tâm health_dwh chạy trên PostgreSQL 15 Alpine (schema dwh), được tổ chức theo mô hình Bông tuyết (Snowflake Schema) "
        "nhằm chuẩn hóa phân cấp địa lý quốc tế (dim_region → dim_country → fact_cases) và tách biệt rõ ràng giữa dữ liệu vĩ mô quốc tế, "
        "dữ liệu vận hành CDC ẩn danh và kho lưu trữ kết quả của 5 mô hình khai phá dữ liệu.",
    )

    add_styled_table(
        doc,
        headers=["Nhóm bảng trong schema dwh", "Danh sách Bảng vật lý", "Khóa chính / Ràng buộc lũy đẳng", "Chủ quyền ghi"],
        rows=[
            [
                "Chiều & Sự kiện\nDịch tễ Vĩ mô",
                "dim_region, dim_country,\ndim_indicator, fact_cases,\nfact_who_covid_daily",
                "UNIQUE(country_id, date_id) trên fact_cases;\nUNIQUE(country_code, date_id) trên fact_who_covid_daily",
                "Độc quyền\nAirflow Batch",
            ],
            [
                "Chiều Thời gian\nDùng chung",
                "dim_date",
                "PK tự nhiên tất định: date_id = YYYYMMDD\n(INSERT ... ON CONFLICT DO NOTHING)",
                "Chung (Chỉ chèn,\nkhông xóa/sửa)",
            ],
            [
                "Chiều & Sự kiện\nVận hành CDC",
                "dim_patient (ẩn danh),\ndim_vaccination_center,\nfact_vaccination,\nfact_realtime_anomalies",
                "PK: patient_id, center_id, record_id,\nalert_id; hỗ trợ is_placeholder cho FK",
                "Độc quyền\nCDC Consumer",
            ],
            [
                "Kho Kết quả\n5 Mô hình ML",
                "fact_weekly_covid_clusters,\nfact_kmeans_evaluation, _profile,\nfact_cluster_transition, _dwell_time,\nfact_early_warning (+top_reasons_vi),\nfact_early_warning_evaluation, _fi,\nfact_patient_association_rules,\nfact_covid_anomalies",
                "Khóa tổ hợp gắn model_version\n(ví dụ: week_start, country_code, model_version)\nđảm bảo chạy lại không trùng dòng",
                "Độc quyền\nAirflow ML Tasks",
            ],
        ],
        widths_cm=[3.2, 5.2, 5.1, 3.0],
        font_pt=9.5,
    )

    add_callout(
        doc,
        "Vai trò của 17 Semantic Views (dwh.vw_*): ",
        "Toàn bộ 28 biểu đồ trên Apache Superset và 4 Tab của Streamlit AI Portal KHÔNG truy vấn trực tiếp vào bảng vật lý mà đi qua "
        "tầng ngữ nghĩa gồm 17 Views được định nghĩa trong init-dwh.sql và cập nhật tự động bởi job dwh-migrate (upgrade-dwh.sql). "
        "Các View này đóng gói sẵn phép JOIN của Snowflake Schema, lọc bỏ bản ghi placeholder tạm (is_placeholder = FALSE) và ánh xạ sẵn toàn bộ "
        "nhãn phân loại sang tiếng Việt (*_vi).",
        bg_hex="F0FDFA",
        border_hex="0F766E",
        title_color=TEAL,
    )

    # ==========================================================================
    # CHƯƠNG 4: CƠ CHẾ CHỐNG XUNG ĐỘT ETL VS. CDC (SINGLE-WRITER + MVCC)
    # ==========================================================================
    add_chapter_heading(
        doc,
        "CHƯƠNG 4. CƠ CHẾ PHÂN TÁCH CHỦ QUYỀN GHI (SINGLE-WRITER) & CHỐNG XUNG ĐỘT DỮ LIỆU",
        page_break=True,
    )

    add_body_para(
        doc,
        "Khi cả luồng Batch ETL (Apache Airflow) và luồng Streaming CDC (Debezium – Kafka – Python Consumer) cùng đổ vào chung một "
        "PostgreSQL Data Warehouse, câu hỏi kỹ thuật quan trọng nhất là làm thế nào để triệt tiêu hoàn toàn nguy cơ tranh chấp khóa (deadlock), "
        "ghi đè dữ liệu (lost update) hoặc khiến người dùng Dashboard nhìn thấy dữ liệu rỗng giữa chừng. "
        "Hệ thống giải quyết triệt để bài toán này bằng kiến trúc 5 lớp phòng vệ như minh họa ở Hình 4.1:",
    )

    add_diagram_figure(
        doc,
        DIAGRAMS_DIR / "02_luong_du_lieu_va_chong_xung_dot.png",
        "Hình 4.1. Sơ đồ Cơ chế Phân tách Chủ quyền Ghi (Single-Writer Ownership), Bảng dim_date Tất định và Đọc – Ghi Đồng thời MVCC.",
    )

    add_bullet_list(
        doc,
        [
            (
                "Lớp 1 — Phân tách Chủ quyền Ghi Tuyệt đối (Single-Writer Principle): ",
                "Tập bảng ghi của Airflow và tập bảng ghi của CDC hoàn toàn rời nhau (Disjoint Write Sets). "
                "Task extract_mysql_oltp trên Airflow chỉ xuất CSV backup lên MinIO chứ tuyệt đối không ghi bảng OLTP vào DWH. "
                "Task patient_association_rules (Apriori) chỉ chạy SELECT đọc bảng của CDC rồi ghi kết quả sang bảng riêng fact_patient_association_rules.",
            ),
            (
                "Lớp 2 — Tách Khóa ngoại Chéo Miền (Decoupled Cross-Domain Keys): ",
                "dim_patient và dim_vaccination_center lưu country_code dạng VARCHAR(10) độc lập thay vì khóa ngoại cứng tham chiếu dim_country(id), "
                "nhờ đó khi Airflow làm mới chiều quốc gia sẽ không bao giờ khóa bảng lên tiến trình CDC.",
            ),
            (
                "Lớp 3 — Khóa Tự nhiên Tất định trên Bảng Dùng chung Duy nhất (dim_date): ",
                "Không dùng khóa tự tăng SERIAL mà dùng date_id = YYYYMMDD (đã nạp sẵn giai đoạn 2020–2025), kết hợp lệnh INSERT ... ON CONFLICT (date_id) DO NOTHING và cấm tuyệt đối DELETE/TRUNCATE.",
            ),
            (
                "Lớp 4 — Giao dịch Nguyên tử ACID & Manual Kafka Offset Commit: ",
                "Mỗi lô nạp của Airflow và mỗi sự kiện của CDC đều nằm trong một transaction duy nhất; trên CDC, chỉ gọi consumer.commit() lưu offset lên Kafka SAU KHI connection.commit() vào PostgreSQL thành công, đảm bảo ngữ nghĩa At-least-once kết hợp UPSERT lũy đẳng (Effectively-once).",
            ),
            (
                "Lớp 5 — Cơ chế Đọc – Ghi Không khóa nhau của PostgreSQL MVCC: ",
                "Mức cô lập READ COMMITTED với Multi-Version Concurrency Control cho phép Superset (:8089), AI Portal (:8501) và Apriori đọc bản chụp nhất quán song song với luồng ghi CDC và Batch mà không chặn nhau.",
            ),
        ],
    )

    # ==========================================================================
    # CHƯƠNG 5: ĐỘNG CƠ KHAI PHÁ DỮ LIỆU (5 MÔ HÌNH) & PHỤC VỤ KÉP
    # ==========================================================================
    add_chapter_heading(
        doc,
        "CHƯƠNG 5. KIẾN TRÚC ĐỘNG CƠ KHAI PHÁ DỮ LIỆU (5 MÔ HÌNH ML) & TẦNG PHỤC VỤ KÉP",
        color=PURPLE,
        hex_border="5B21B6",
        page_break=True,
    )

    add_sub_heading(doc, "5.1. Ma trận 5 Mô hình Khai phá Dữ liệu Tích hợp Sâu trong Hệ thống", color=PURPLE)
    add_styled_table(
        doc,
        headers=["Mô hình & Bài toán", "Đầu vào & Tiền xử lý", "Cơ chế Chống lỗi & Kiểm định", "Đầu ra DWH & Ứng dụng"],
        rows=[
            [
                "1. K-Means & PCA 2D\n(Phân cụm Không giám sát)",
                "56.477 tuần–QG (OWID);\nchuẩn hóa /100k dân,\nlog1p và StandardScaler.",
                "Kiểm định K = 2..8 (Elbow, Silhouette mẫu 10k điểm, Davies–Bouldin); chuẩn hóa thứ tự tâm cụm chống tráo nhãn.",
                "K = 4 (Sil = 0,548);\nDashboard 1, Phần 1–2 Dashboard 2 & Tab 3 AI.",
            ],
            [
                "2. Chuỗi Markov\n(Khai phá Chuyển dịch)",
                "Chuỗi nhãn cụm liên tiếp\n(c_t → c_{t+1}) theo từng\nquốc gia.",
                "Ước lượng ma trận chuyển 4×4 P và nén dải tuần liên tục (Run-length Encoding) tính Dwell Time.",
                "Cụm 2: 1,02w (quá độ);\nCụm 3: 5,65w (82,3% giữ cụm);\nPhần 3 Dashboard 2 & Tab 3 AI (P^k).",
            ],
            [
                "3. XGBoost + TreeSHAP\n(Cảnh báo Sớm H = 2w)",
                "18 đặc trưng nhân quả\n(lag 1..3, roll4, tốc độ,\ntử vong, vắc-xin, mùa vụ).",
                "Purged Time Split (44.520 Train / 2w gap / 11.006 Test); kiểm định Ablation bỏ cluster_id; giải thích cục bộ pred_contribs.",
                "ROC-AUC = 0,925; PR-AUC = 0,270;\nXuất early_warning_model.pkl;\nDashboard 3 & Tab 1 What-If AI.",
            ],
            [
                "4. Apriori / FP-Growth\n(Luật Kết hợp CDC)",
                "1.520 bệnh nhân ẩn danh\nnối 2.910 mũi tiêm → giỏ\ngiao dịch 5 chiều.",
                "Lọc min_support = 0,015, min_confidence = 0,45, min_lift = 1,25; xếp hạng Top 40 luật theo Lift & Confidence.",
                "Luật #1: Tiểu đường + 0 mũi ⇒ Dương tính (Conf 82,8%, Lift 2,96x);\nDashboard 4 & Tab 2 AI.",
            ],
            [
                "5. Isolation Forest +\nKafka Outbreak Detector",
                "5 chiều tuần–QG toàn cầu\n(Batch) & cửa sổ 300s\nCONFIRMED_COVID (CDC).",
                "IF (200 cây, contamination = 0,02) tách 3 nhóm dị thường; Streaming dùng Z-Score + cooldown 30s loại snapshot 'r'.",
                "1.130 tuần dị thường (570 nhiễu báo cáo) + Cảnh báo ổ dịch < 3s;\nDashboard 3, 4 & Tab 4 AI.",
            ],
        ],
        widths_cm=[3.2, 3.8, 5.0, 4.5],
        header_hex="5B21B6",
        font_pt=9.3,
    )

    add_sub_heading(doc, "5.2. Tầng Phục vụ Kép: Apache Superset BI (:8089) & Streamlit AI Portal (:8501)", color=TEAL)
    add_bullet_list(
        doc,
        [
            (
                "Apache Superset 3.1.1 (Cổng 8089 — BI Tổng hợp OLAP): ",
                "Phục vụ 4 Cụm Dashboard gồm 28 biểu đồ trên 17 Datasets được khởi tạo và Việt hóa tự động 100% qua REST API "
                "(scripts/init_superset_dashboards.py), sử dụng bảng màu ngữ nghĩa dịch tễ thống nhất (Xanh – Vàng – Cam – Đỏ).",
            ),
            (
                "Streamlit AI Portal (Cổng 8501 — Suy luận Động & What-If): ",
                "Gắn kết trực tiếp thư mục chia sẻ ./data/models/ (chế độ chỉ đọc :ro) để nạp tệp early_warning_model.pkl do Airflow huấn luyện "
                "và kết nối PostgreSQL DWH (cache 20s). Cung cấp Biểu ngữ báo động đỏ Kafka thời gian thực cùng 4 Tab tương tác: "
                "(1) Mô phỏng What-If 7 thanh trượt + TreeSHAP, (2) Tra cứu nguy cơ bệnh nhân Apriori, (3) Quỹ đạo quốc gia + dự phóng Markov P^k, "
                "và (4) Trung tâm giám sát bất thường kép Kafka + Isolation Forest.",
            ),
        ],
        bullet_color=TEAL,
    )

    # ==========================================================================
    # CHƯƠNG 6: KIẾN TRÚC TRIỂN KHAI HẠ TẦNG DOCKER COMPOSE (11 CONTAINERS)
    # ==========================================================================
    add_chapter_heading(
        doc,
        "CHƯƠNG 6. KIẾN TRÚC TRIỂN KHAI HẠ TẦNG DOCKER COMPOSE (11 CONTAINERS, MẠNG & VOLUMES)",
        page_break=True,
    )

    add_body_para(
        doc,
        "Toàn bộ nền tảng được đóng gói gọn nhẹ trong một tệp docker-compose.yml duy nhất tối ưu cho Windows Docker Desktop (WSL2 Backend), "
        "gồm 11 dịch vụ chạy thường trực (long-running containers) cùng 2 tác vụ khởi tạo tự động một lần (dwh-migrate và airflow-init), "
        "giao tiếp hoàn toàn trong mạng cầu nối nội bộ health_data_network.",
    )

    add_diagram_figure(
        doc,
        DIAGRAMS_DIR / "03_ha_tang_docker_11_containers.png",
        "Hình 6.1. Sơ đồ Triển khai Hạ tầng Docker Compose gồm 11 Containers thường trực, 2 Init Jobs, Cổng ánh xạ và 7 Persistent Volumes.",
    )

    add_sub_heading(doc, "6.1. Bảng Quy hoạch Cổng kết nối (Port Mapping) & Lưu trữ Bền vững")
    add_styled_table(
        doc,
        headers=["STT & Container", "Image / Build", "Cổng Host → Internal", "Volume / Bind Mount chính", "Chức năng vận hành"],
        rows=[
            ["1. mysql-oltp", "mysql:8.0", "3307 → 3306", "mysql_oltp_data", "CSDL OLTP tiêm chủng (Binlog ROW)"],
            ["2. minio", "elestio/minio:latest", "9000 / 9001", "minio_data", "Data Lake chuẩn S3 (Landing Zone)"],
            ["3. postgres-dwh", "postgres:15-alpine", "5433 → 5432", "postgres_dwh_data", "Kho dữ liệu Snowflake + Airflow DB"],
            ["4. zookeeper", "debezium/zookeeper:2.5", "2181", "zookeeper_data, _txns", "Điều phối cụm Kafka"],
            ["5. kafka", "debezium/kafka:2.5", "9092 → 9092", "kafka_data", "Hàng đợi sự kiện CDC (3 topics)"],
            ["6. debezium", "debezium/connect:2.5", "8083 → 8083", "— (Offset trên Kafka)", "Đọc Binlog MySQL → đẩy vào Kafka"],
            ["7. cdc-consumer", "./cdc/Dockerfile", "Internal only", "register-mysql-connector.json", "Cắt PII, UPSERT DWH & Dò ổ dịch 300s"],
            ["8–9. airflow-web / sched", "apache/airflow:2.9.3", "8081 → 8080", "./airflow/dags, ./data", "Điều phối Batch ETL & 5 mô hình ML"],
            ["10. superset", "apache/superset:3.1.1", "8089 → 8088", "superset_home", "4 Cụm Dashboard BI (28 biểu đồ)"],
            ["11. ai-portal", "./portal/Dockerfile", "8501 → 8501", "./data:/app/data:ro", "Cổng Tương tác AI 4 Tab & What-If"],
        ],
        widths_cm=[3.2, 3.4, 2.6, 3.5, 3.8],
        font_pt=9.2,
    )

    add_sub_heading(doc, "6.2. Định hướng Mở rộng Kiến trúc lên Quy mô Sản xuất (Production Scalability)")
    add_bullet_list(
        doc,
        [
            (
                "Tách biệt tầng Tính toán & Lưu trữ Big Data: ",
                "Nhờ sử dụng chuẩn giao tiếp S3 (MinIO) và hàng đợi phân tán Apache Kafka, khi quy mô dữ liệu tăng lên hàng trăm triệu bản ghi, "
                "có thể thay thế MinIO bằng AWS S3 / GCS, chuyển khối biến đổi Pandas sang Apache Spark / dbt và chuyển PostgreSQL sang ClickHouse / BigQuery mà không phải viết lại kiến trúc tổng thể.",
            ),
            (
                "Mở rộng đa nguồn CDC & Đa Consumer Group: ",
                "Có thể gắn thêm nhiều Debezium Connectors (PostgreSQL, Oracle, SQL Server của nhiều bệnh viện tuyến tỉnh) đẩy chung vào Kafka, "
                "tăng số partition trên mỗi topic và chạy song song nhiều bản sao cdc-consumer trong cùng một Kafka Consumer Group để nhân tuyến tính thông lượng xử lý.",
            ),
        ],
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    print(f"[+] ĐÃ XUẤT THÀNH CÔNG TÀI LIỆU KIẾN TRÚC WORD: {output_path} ({output_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_architecture_doc(DEFAULT_OUTPUT)
