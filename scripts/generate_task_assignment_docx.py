# -*- coding: utf-8 -*-
"""
Sinh tài liệu Word (.docx) Bảng Phân công Công việc Nhóm KNH
theo tỷ trọng đóng góp 50% - 25% - 25%:
  - Dương Văn Ninh (B23DCCC126 - Nhóm trưởng): 50% (ML/Data Mining, BI Superset, AI Portal, Tích hợp & Báo cáo)
  - Lương Trung Kiên (B23DCCC090): 25% (Khởi tạo dữ liệu ban đầu, Snowflake DWH & Luồng Batch ETL)
  - Phạm Thế Hiệp (B23DCCC062): 25% (CSDL MySQL OLTP & Toàn bộ luồng Streaming CDC)

Đầu ra mặc định: baocao/BANG_PHAN_CONG_CONG_VIEC.docx
"""

from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

REPO_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATH = REPO_ROOT / "baocao" / "BANG_PHAN_CONG_CONG_VIEC.docx"

NAVY = RGBColor(0x1E, 0x3A, 0x8A)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
DARK = RGBColor(0x00, 0x00, 0x00)
SLATE = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x47, 0x55, 0x69)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def set_font(run, size_pt=12.0, bold=False, italic=False, color=DARK, name="Times New Roman"):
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


def set_cell_margins(cell, top=80, bottom=80, left=100, right=100):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_section_title(doc: Document, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_font(r, size_pt=13.0, bold=True, color=NAVY)


def add_styled_table(
    doc: Document,
    headers: list[str],
    rows: list[list[str]],
    widths_cm: list[float],
    center_cols: set[int] = None,
    bold_last_row: bool = False,
):
    center_cols = center_cols or set()
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl._tbl.tblPr.append(
        parse_xml(
            f"""
            <w:tblBorders {nsdecls("w")}>
                <w:top w:val="single" w:sz="6" w:space="0" w:color="1E3A8A"/>
                <w:bottom w:val="single" w:sz="8" w:space="0" w:color="1E3A8A"/>
                <w:left w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>
                <w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>
                <w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>
                <w:insideV w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>
            </w:tblBorders>
            """
        )
    )
    tbl.rows[0]._tr.get_or_add_trPr().append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for c_idx, h in enumerate(headers):
        cell = tbl.rows[0].cells[c_idx]
        shade_cell(cell, "1E3A8A")
        set_cell_margins(cell, top=85, bottom=85, left=90, right=90)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        cell.width = Cm(widths_cm[c_idx])
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx in center_cols else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        set_font(r, size_pt=10.5, bold=True, color=WHITE)

    for r_idx, row_vals in enumerate(rows):
        is_last = bold_last_row and (r_idx == len(rows) - 1)
        bg = "EFF6FF" if is_last else ("F8FAFC" if r_idx % 2 == 1 else "FFFFFF")
        tbl.rows[r_idx + 1]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        for c_idx, val in enumerate(row_vals):
            cell = tbl.rows[r_idx + 1].cells[c_idx]
            shade_cell(cell, bg)
            set_cell_margins(cell, top=72, bottom=72, left=90, right=90)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            cell.width = Cm(widths_cm[c_idx])
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx in center_cols else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.2
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            set_font(
                r,
                size_pt=10.5,
                bold=(is_last or c_idx == 0),
                color=(NAVY if is_last else DARK),
            )

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def build_assignment_doc(output_path: Path):
    doc = Document()

    for sec in doc.sections:
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.0)
        sec.bottom_margin = Cm(2.0)
        sec.left_margin = Cm(2.2)
        sec.right_margin = Cm(2.0)

    # Tiêu đề quốc hiệu / học viện
    p_org = doc.add_paragraph()
    p_org.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_org.paragraph_format.space_after = Pt(2)
    r = p_org.add_run(
        "HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG\n"
        "VIỆN KHOA HỌC KỸ THUẬT BƯU ĐIỆN"
    )
    set_font(r, size_pt=11.5, bold=True, color=NAVY)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(8)
    p_title.paragraph_format.space_after = Pt(4)
    r = p_title.add_run("BẢNG PHÂN CÔNG CÔNG VIỆC VÀ ĐÁNH GIÁ ĐÓNG GÓP NHÓM KNH")
    set_font(r, size_pt=15.0, bold=True, color=NAVY)

    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_meta.paragraph_format.line_spacing = 1.3
    p_meta.paragraph_format.space_after = Pt(10)
    r = p_meta.add_run(
        "Đề tài: Xây dựng Nền tảng Dữ liệu Đa nguồn, Đồng bộ Thời gian thực CDC & Khai phá Dịch tễ COVID-19\n"
        "Học phần: Kho dữ liệu và Khai phá dữ liệu (INT1422-20261-02)  •  Giảng viên hướng dẫn: TS. Phan Lý Huỳnh"
    )
    set_font(r, size_pt=11.0, italic=True, color=SLATE)

    # MỤC 1: TỔNG HỢP TỶ TRỌNG ĐÓNG GÓP 50% - 25% - 25%
    add_section_title(doc, "1. Tổng hợp phân công vai trò và tỷ trọng đóng góp (50% – 25% – 25%)")
    add_styled_table(
        doc,
        headers=["STT", "Họ và tên", "Mã sinh viên", "Vai trò", "Phạm vi phụ trách chính", "Tỷ trọng"],
        rows=[
            [
                "1",
                "Dương Văn Ninh",
                "B23DCCC126",
                "Nhóm trưởng",
                "Toàn bộ 5 mô hình ML / Data Mining, Tầng trực quan hóa 4 Dashboard Superset (REST API), Cổng Tương tác AI Streamlit (:8501), tích hợp hệ thống & hoàn thiện báo cáo.",
                "50%",
            ],
            [
                "2",
                "Lương Trung Kiên",
                "B23DCCC090",
                "Thành viên",
                "Khởi tạo dữ liệu nguồn ban đầu (OWID, WHO), MinIO Data Lake, lược đồ Kho dữ liệu Snowflake (PostgreSQL) và đường ống Batch ETL trên Apache Airflow.",
                "25%",
            ],
            [
                "3",
                "Phạm Thế Hiệp",
                "B23DCCC062",
                "Thành viên",
                "CSDL vận hành MySQL 8.0 OLTP, cụm Streaming CDC (Zookeeper, Kafka, Debezium v2), bộ tiêu thụ ẩn danh PII, Placeholder Dimension & cảnh báo ổ dịch Kafka.",
                "25%",
            ],
            ["", "TỔNG CỘNG", "", "3 thành viên", "Hoàn thiện 100% khối lượng đồ án (11 containers, 5 mô hình ML, 28 biểu đồ BI & 4 Tab AI).", "100%"],
        ],
        widths_cm=[1.1, 3.2, 2.3, 2.1, 6.4, 1.7],
        center_cols={0, 2, 3, 5},
        bold_last_row=True,
    )

    # MỤC 2: PHÂN CÔNG CHI TIẾT TỪNG HẠNG MỤC & SẢN PHẨM BÀN GIAO
    add_section_title(doc, "2. Chi tiết hạng mục công việc và sản phẩm bàn giao của từng thành viên")
    add_styled_table(
        doc,
        headers=["Thành viên", "Hạng mục công việc cụ thể", "Sản phẩm / Mã nguồn bàn giao", "Tỷ trọng", "Tiến độ"],
        rows=[
            # Dương Văn Ninh - 50% (12 + 12 + 10 + 10 + 6 = 50%)
            [
                "Dương Văn Ninh\n(50%)",
                "Thiết kế bài toán & cài đặt Phân cụm K-Means (tiền xử lý /100k, log1p, Z-score, kiểm định K = 2..8, PCA 2D, tự sinh nhãn chống tráo cụm) và Chuỗi chuyển dịch cụm Markov + Dwell Time.",
                "airflow/dags/weekly_covid_kmeans.py\nairflow/dags/covid_cluster_transitions.py",
                "12%",
                "100%",
            ],
            [
                "Dương Văn Ninh\n(50%)",
                "Xây dựng mô hình Cảnh báo sớm bùng phát trước 2 tuần bằng XGBoost (18 đặc trưng nhân quả, Purged Time Split 2 tuần, kiểm định Ablation) và giải thích cục bộ TreeSHAP.",
                "airflow/dags/covid_early_warning.py\ndata/models/early_warning_model.pkl",
                "12%",
                "100%",
            ],
            [
                "Dương Văn Ninh\n(50%)",
                "Cài đặt Khai phá Luật kết hợp Apriori / FP-Growth trên hồ sơ bệnh nhân ẩn danh (40 luật) và Phát hiện bất thường lịch sử đa chiều Isolation Forest (1.130 tuần dị thường).",
                "airflow/dags/patient_association_rules.py\nairflow/dags/covid_anomaly_detection.py",
                "10%",
                "100%",
            ],
            [
                "Dương Văn Ninh\n(50%)",
                "Tự động hóa khởi tạo & Việt hóa 17 Datasets, 28 biểu đồ trên 4 Cụm Dashboard Apache Superset qua REST API; xây dựng Cổng Tương tác AI Streamlit (:8501) với 4 Tab suy luận What-If.",
                "scripts/init_superset_dashboards.py\nportal/app.py, portal/Dockerfile",
                "10%",
                "100%",
            ],
            [
                "Dương Văn Ninh\n(50%)",
                "Tích hợp tổng thể kiến trúc, xây dựng 17/17 ML Unit Tests, vẽ sơ đồ kiến trúc, tổng hợp và chuẩn hóa Báo cáo cuối kỳ, Slide thuyết trình và bộ tài liệu hướng dẫn demo.",
                "airflow/tests/*, baocao/baocao-datamining.docx\nbaocao/slide-datamining.pptx",
                "6%",
                "100%",
            ],
            # Lương Trung Kiên - 25% (8 + 9 + 8 = 25%)
            [
                "Lương Trung Kiên\n(25%)",
                "Khảo sát, thu thập và chuẩn hóa dữ liệu nguồn ban đầu (OWID 393.903 dòng, WHO 21.870 dòng); thiết lập vùng hạ cánh dữ liệu thô bất biến MinIO S3 Data Lake.",
                "data/raw/*, docker-compose.yml (minio)\nBucket s3://covid19-landing-zone",
                "8%",
                "100%",
            ],
            [
                "Lương Trung Kiên\n(25%)",
                "Thiết kế và khởi tạo lược đồ Kho dữ liệu Snowflake trên PostgreSQL 15 (bảng chiều địa lý, bảng lịch tất định YYYYMMDD, bảng sự kiện dịch tễ) và cơ chế migration tự động.",
                "scripts/sql/init-dwh.sql\nscripts/sql/upgrade-dwh.sql",
                "9%",
                "100%",
            ],
            [
                "Lương Trung Kiên\n(25%)",
                "Cài đặt và vận hành đường ống Batch ETL trên Apache Airflow (trích xuất song song 3 nguồn, đẩy MinIO, làm sạch và nạp lũy đẳng ACID vào DWH), kiểm thử luồng Batch & viết Chương 3–4 báo cáo.",
                "airflow/dags/health_data_pipeline.py\ndocker-compose.yml (airflow, postgres-dwh)",
                "8%",
                "100%",
            ],
            # Phạm Thế Hiệp - 25% (8 + 10 + 7 = 25%)
            [
                "Phạm Thế Hiệp\n(25%)",
                "Thiết kế CSDL giao dịch nội bộ MySQL 8.0 bật Binlog ROW/FULL (3 bảng vaccination_centers, patients, vaccination_records) và xây dựng kịch bản sinh dữ liệu hạt giống bệnh nhân – tiêm chủng.",
                "scripts/sql/init-oltp.sql\nscripts/seed_oltp_data.py",
                "8%",
                "100%",
            ],
            [
                "Phạm Thế Hiệp\n(25%)",
                "Triển khai cụm Streaming CDC (Zookeeper, Kafka, Debezium Connect v2) và lập trình Python CDC Consumer: ẩn danh PII, Placeholder Dimension, Manual Kafka Offset & bộ dò ổ dịch 300s (Z-Score).",
                "cdc/consumer.py, cdc/Dockerfile\nconfig/debezium/register-mysql-connector.json",
                "10%",
                "100%",
            ],
            [
                "Phạm Thế Hiệp\n(25%)",
                "Xây dựng kịch bản demo đồng bộ CDC & mô phỏng bùng phát ổ dịch dưới 3 giây, viết 11/11 CDC Unit Tests và hoàn thiện nội dung Chương 5 báo cáo.",
                "cdc/test_consumer.py\nscripts/demo_cdc.ps1, demo_realtime_outbreak.ps1",
                "7%",
                "100%",
            ],
            ["TỔNG CỘNG", "Hoàn thành toàn bộ 11 nhóm công việc cốt lõi của đồ án.", "11 Containers • 5 Mô hình ML • 28/28 Tests", "100%", "100%"],
        ],
        widths_cm=[2.8, 6.8, 4.4, 1.4, 1.4],
        center_cols={3, 4},
        bold_last_row=True,
    )

    # MỤC 3: KẾ HOẠCH PHỐI HỢP THEO GIAI ĐOẠN
    add_section_title(doc, "3. Tiến độ phối hợp triển khai giữa các thành viên")
    add_styled_table(
        doc,
        headers=["Giai đoạn", "Nội dung trọng tâm", "Thành viên chủ trì & phối hợp"],
        rows=[
            ["Giai đoạn 1\n(Tuần 1–2)", "Khảo sát nguồn OWID/WHO, dựng Docker Compose, MinIO Data Lake, Snowflake DWH và MySQL OLTP.", "Lương Trung Kiên (Batch/DWH), Phạm Thế Hiệp (OLTP), Dương Văn Ninh (Kiến trúc tổng thể)."],
            ["Giai đoạn 2\n(Tuần 3–4)", "Hoàn thiện DAG Batch ETL Airflow và đường ống Streaming CDC (Debezium v2, Kafka, ẩn danh PII, Placeholder).", "Lương Trung Kiên (Airflow Batch), Phạm Thế Hiệp (Debezium/Kafka CDC)."],
            ["Giai đoạn 3\n(Tuần 5–6)", "Xây dựng 5 mô hình Data Mining (K-Means/PCA, Markov, XGBoost + TreeSHAP, Apriori, Isolation Forest) & dò ổ dịch Kafka.", "Dương Văn Ninh (5 mô hình ML & TreeSHAP), Phạm Thế Hiệp (Streaming Outbreak Detector)."],
            ["Giai đoạn 4\n(Tuần 7–8)", "Tự động hóa 4 Dashboard Superset (28 biểu đồ), Cổng AI Streamlit (:8501), 28/28 Unit Tests, báo cáo & slide bảo vệ.", "Dương Văn Ninh (Chủ trì BI, AI Portal & Báo cáo), cả nhóm kiểm thử tích hợp & tập duyệt demo."],
        ],
        widths_cm=[2.6, 7.6, 6.6],
        center_cols={0},
    )

    # KHUNG XÁC NHẬN CHỮ KÝ 3 THÀNH VIÊN
    p_note = doc.add_paragraph()
    p_note.paragraph_format.space_before = Pt(8)
    p_note.paragraph_format.space_after = Pt(10)
    r = p_note.add_run(
        "Cả ba thành viên nhóm KNH thống nhất bảng phân công công việc và tỷ trọng đóng góp nêu trên (Dương Văn Ninh: 50%, Lương Trung Kiên: 25%, Phạm Thế Hiệp: 25%)."
    )
    set_font(r, size_pt=11.0, italic=True, color=SLATE)

    sig_tbl = doc.add_table(rows=2, cols=3)
    sig_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    sig_tbl._tbl.tblPr.append(
        parse_xml(
            f"""
            <w:tblBorders {nsdecls("w")}>
                <w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>
                <w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>
            </w:tblBorders>
            """
        )
    )
    members = [
        ("NHÓM TRƯỞNG (50%)", "Dương Văn Ninh\n(B23DCCC126)"),
        ("THÀNH VIÊN (25%)", "Lương Trung Kiên\n(B23DCCC090)"),
        ("THÀNH VIÊN (25%)", "Phạm Thế Hiệp\n(B23DCCC062)"),
    ]
    for idx, (role, name) in enumerate(members):
        c0 = sig_tbl.rows[0].cells[idx]
        c0.width = Cm(5.6)
        p0 = c0.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p0.paragraph_format.space_after = Pt(34)
        r0 = p0.add_run(role)
        set_font(r0, size_pt=10.5, bold=True, color=NAVY)

        c1 = sig_tbl.rows[1].cells[idx]
        c1.width = Cm(5.6)
        p1 = c1.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r1 = p1.add_run(name)
        set_font(r1, size_pt=11.0, bold=True, color=DARK)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    print(f"[+] ĐÃ XUẤT BẢNG PHÂN CÔNG CÔNG VIỆC: {output_path} ({output_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_assignment_doc(OUTPUT_PATH)
