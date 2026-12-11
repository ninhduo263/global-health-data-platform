# -*- coding: utf-8 -*-
"""
Biên tập hoàn thiện baocao/baocao-datamining.docx theo yêu cầu:
  1. Xóa hoàn toàn Header (text + đường kẻ dưới header) ở mọi section.
  2. Xóa hoàn toàn đường kẻ ngang (bottom border line) dưới tiêu đề mỗi Phần / Chương (Heading1).
  3. Loại bỏ các mục và câu văn tự nhận thiếu sót / hạn chế (Mục 6.10, Mục 9.2 và các câu rải rác).
  4. Loại bỏ các đoạn văn mang thiên hướng "báo cáo nâng cấp / update so với phiên bản trước",
     viết thống nhất như một hệ thống hoàn chỉnh ngay từ đầu và đồng bộ lại Mục lục (TOC).
  5. Chỉnh sửa văn phong tự nhiên, khách quan (giảm văn mẫu AI) và bỏ các câu dẫn/kết chương rập khuôn.
"""

from pathlib import Path

from docx import Document
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn

REPO_ROOT = Path(__file__).resolve().parents[1]
DOC_PATH = REPO_ROOT / "baocao" / "baocao-datamining.docx"


def remove_paragraph(paragraph) -> None:
    p_el = paragraph._element
    parent = p_el.getparent()
    if parent is not None:
        parent.remove(p_el)


def replace_paragraph_text_keep_style(paragraph, new_text: str) -> None:
    """Thay toàn bộ nội dung đoạn văn nhưng giữ nguyên định dạng font/size/color của run đầu tiên."""
    if not paragraph.runs:
        paragraph.text = new_text
        return
    first_run = paragraph.runs[0]
    first_run.text = new_text
    for r in paragraph.runs[1:]:
        r._element.getparent().remove(r._element)


def clear_all_headers(doc: Document) -> int:
    cleared = 0
    for sec in doc.sections:
        for hdr in (sec.header, sec.first_page_header, sec.even_page_header):
            if hdr is None:
                continue
            hdr.is_linked_to_previous = False
            for p in list(hdr.paragraphs):
                # Xóa toàn bộ text & pBdr trên đoạn header
                pPr = p._p.find(qn("w:pPr"))
                if pPr is not None:
                    pBdr = pPr.find(qn("w:pBdr"))
                    if pBdr is not None:
                        pPr.remove(pBdr)
                for r in list(p.runs):
                    r._element.getparent().remove(r._element)
                p.text = ""
                cleared += 1
            for tbl in list(hdr.tables):
                tbl._element.getparent().remove(tbl._element)
    return cleared


def remove_heading_bottom_lines(doc: Document) -> int:
    removed = 0
    # 1. Xóa đường kẻ đáy định nghĩa trong style Heading1..Heading6 & Title (word/styles.xml)
    styles_el = doc.styles.element
    for style in styles_el.findall(qn("w:style")):
        sid = style.attrib.get(qn("w:styleId"), "")
        if sid.startswith("Heading") or sid == "Title":
            pPr = style.find(qn("w:pPr"))
            if pPr is not None:
                pBdr = pPr.find(qn("w:pBdr"))
                if pBdr is not None:
                    bottom = pBdr.find(qn("w:bottom"))
                    if bottom is not None:
                        val = bottom.attrib.get(qn("w:val"), "")
                        if val not in ("nil", "none"):
                            bottom.set(qn("w:val"), "nil")
                            bottom.set(qn("w:sz"), "0")
                            bottom.set(qn("w:space"), "0")
                            if qn("w:color") in bottom.attrib:
                                del bottom.attrib[qn("w:color")]
                            removed += 1

    # 2. Xóa trực tiếp pBdr trên bất kỳ đoạn Heading1 / Heading2 nào trong body
    for p in doc.paragraphs:
        st_name = (p.style.name or "") if p.style else ""
        if st_name.startswith("Heading"):
            pPr = p._p.find(qn("w:pPr"))
            if pPr is not None:
                pBdr = pPr.find(qn("w:pBdr"))
                if pBdr is not None:
                    pPr.remove(pBdr)
                    removed += 1
    return removed


def polish_content(doc: Document) -> tuple[int, int]:
    deleted_count = 0
    edited_count = 0

    # Danh sách các đoạn cần XÓA HẲN (tự nhận hạn chế/thiếu sót, mục lục tương ứng, câu dẫn AI rập khuôn)
    delete_substrings = [
        # Mục 6.10 Hạn chế của phương pháp (Body + TOC)
        "6.10. Thảo luận về hạn chế của phương pháp",
        "Mặc dù cho kết quả dễ diễn giải, phương pháp phân cụm hiện tại có một số hạn chế cần được ghi nhận.",
        # Mục 9.2 Hạn chế của hệ thống (Body + TOC)
        "9.2. Hạn chế của hệ thống",
        "Mô hình K-Means hiện tại chạy theo chu kỳ mẻ (Batch) trên dữ liệu tuần của Airflow chứ chưa phân cụm streaming theo thời gian thực",
        "Bộ nhớ RAM tiêu thụ tương đối lớn (khoảng 5–7 GB) khi khởi chạy đồng thời toàn bộ 11 container trên máy tính cá nhân.",
        # Câu dẫn đầu chương rập khuôn AI
        "Chương này hệ thống hóa các khái niệm và kỹ thuật được sử dụng xuyên suốt đề tài. Mục tiêu không chỉ là nêu định nghĩa mà còn làm rõ lý do mỗi kỹ thuật được lựa chọn trong bối cảnh dữ liệu dịch tễ học đa nguồn.",
        "Chương này trình bày cách kiểm tra hệ thống đáp ứng các mục tiêu đặt ra, các số đo ghi nhận được từ thực nghiệm và những so sánh với phương án thay thế.",
    ]

    # Bản đồ thay thế chính xác (prefix/substring -> văn bản mới tự nhiên, thống nhất, không "update")
    exact_rewrites: list[tuple[str, str]] = [
        # --- Đồng bộ Mục lục (TOC) ---
        (
            "4.9. Mở rộng lược đồ DWH cho Dữ liệu Bệnh nhân Ẩn danh & 5 Mô hình Data Mining",
            "4.9. Lược đồ DWH cho Dữ liệu Bệnh nhân Ẩn danh và 5 Mô hình Khai phá Dữ liệu",
        ),
        (
            "5.7. Mở rộng CDC v2: Đồng bộ ẩn danh bảng bệnh nhân (dim_patient) & Placeholder",
            "5.7. Đồng bộ ẩn danh bảng bệnh nhân (dim_patient) và cơ chế Placeholder",
        ),
        (
            "6.11. Nâng cấp K-Means: Đánh giá định lượng K = 2..8, Hồ sơ cụm tự sinh & PCA 2D",
            "6.10. Đánh giá định lượng số cụm K = 2..8, hồ sơ cụm tự sinh và PCA 2D",
        ),
        (
            "6.12. Khai phá Chuỗi Chuyển dịch Cụm Markov & Thời gian Lưu trú (Dwell Time)",
            "6.11. Khai phá Chuỗi Chuyển dịch Cụm Markov và Thời gian Lưu trú (Dwell Time)",
        ),
        (
            "6.13. Hệ thống Cảnh báo Sớm Bùng phát Dịch bằng XGBoost (Purged Time Split)",
            "6.12. Hệ thống Cảnh báo Sớm Bùng phát Dịch bằng XGBoost (Purged Time Split)",
        ),
        (
            "6.14. Khai phá Luật Kết hợp Bệnh nhân & Tiêm chủng CDC (Apriori / FP-Growth)",
            "6.13. Khai phá Luật Kết hợp Bệnh nhân và Tiêm chủng CDC (Apriori / FP-Growth)",
        ),
        (
            "9.3. Hướng nghiên cứu và Mở rộng",
            "9.2. Hướng nghiên cứu và Mở rộng",
        ),
        (
            "9.4. Đóng góp và ý nghĩa thực tiễn",
            "9.3. Đóng góp và ý nghĩa thực tiễn",
        ),
        (
            "9.5. Bài học kinh nghiệm",
            "9.4. Bài học kinh nghiệm",
        ),
        # --- Bố cục báo cáo (Mục 0.5) ---
        (
            "Ngoài phần mở đầu, kết luận, tài liệu tham khảo và phụ lục, báo cáo gồm chín chương.",
            "Ngoài phần mở đầu, tài liệu tham khảo và phụ lục, báo cáo gồm chín chương. Chương 1 trình bày cơ sở lý thuyết và các công nghệ nền tảng. Chương 2 mô tả kiến trúc tổng thể và cách triển khai bằng Docker Compose. Chương 3 trình bày việc thu thập và tích hợp ba nguồn dữ liệu. Chương 4 mô tả thiết kế kho dữ liệu theo mô hình Snowflake. Chương 5 trình bày pipeline ETL/ELT và luồng CDC thời gian thực. Chương 6 trình bày các mô hình khai phá dữ liệu (K-Means, PCA, Markov, XGBoost, Apriori và phát hiện bất thường). Chương 7 trình bày trực quan hóa trên Apache Superset và Cổng tương tác AI. Chương 8 trình bày kiểm thử và đánh giá hệ thống. Chương 9 tổng kết các kết quả đạt được và hướng phát triển.",
        ),
        # --- Chương 2: Giảm văn mẫu AI ---
        (
            "Toàn bộ hệ thống được thiết kế theo kiến trúc hiện đại của một Data Platform chuẩn doanh nghiệp, chia thành 5 phân tầng chức năng:",
            "Hệ thống được tổ chức theo kiến trúc phân tầng gồm 5 lớp chức năng chính:",
        ),
        (
            "Apache Airflow 2.9.3 (Python 3.11): Nền tảng điều phối luồng dữ liệu (Data Orchestration) mạnh mẽ nhất hiện nay, lập lịch chạy định kỳ và quản lý các phụ thuộc giữa các tác vụ (DAG).",
            "Apache Airflow 2.9.3 (Python 3.11): Công cụ điều phối luồng dữ liệu (Data Orchestration), lập lịch chạy định kỳ và quản lý phụ thuộc giữa các tác vụ theo đồ thị DAG.",
        ),
        (
            "PostgreSQL 15: Hệ quản trị CSDL quan hệ đối tượng mạnh mẽ, được tối ưu hóa để làm Data Warehouse lưu trữ mô hình Bông tuyết và phục vụ truy vấn phân tích (OLAP).",
            "PostgreSQL 15: Hệ quản trị CSDL quan hệ dùng làm Kho dữ liệu (Data Warehouse) lưu trữ mô hình Bông tuyết và phục vụ truy vấn phân tích OLAP.",
        ),
        (
            "Apache Superset 3.1.1: Công cụ trực quan hóa dữ liệu và Business Intelligence (BI) mã nguồn mở hàng đầu, kết nối trực tiếp với PostgreSQL DWH.",
            "Apache Superset 3.1.1: Công cụ trực quan hóa dữ liệu và Business Intelligence (BI) mã nguồn mở, kết nối trực tiếp với PostgreSQL DWH.",
        ),
        # --- Chương 3: Giảm văn mẫu AI ---
        (
            "Hệ thống đáp ứng tiêu chuẩn khắt khe về Tính Đa nguồn (Multi-source Variety)",
            "Hệ thống tích hợp đồng thời 3 nguồn dữ liệu có định dạng, tần suất cập nhật và phương thức thu thập khác nhau:",
        ),
        # --- Chương 4: Đồng nhất 17 Views & bỏ giọng "mở rộng từ bài toán đơn lẻ" ---
        (
            "Để công cụ BI (Superset) truy vấn nhanh chóng mà không cần viết các câu lệnh JOIN phức tạp, hệ thống thiết kế sẵn 3 Analytical Views:",
            "Để công cụ BI (Apache Superset) truy vấn trực tiếp mà không cần viết các câu lệnh JOIN phức tạp, hệ thống thiết kế các khung nhìn phân tích chính sau:",
        ),
        (
            "4.9. Mở rộng lược đồ DWH cho Bệnh nhân Ẩn danh và 5 Mô hình Data Mining",
            "4.9. Lược đồ DWH cho Dữ liệu Bệnh nhân Ẩn danh và 5 Mô hình Khai phá Dữ liệu",
        ),
        (
            "Nhằm đáp ứng yêu cầu mở rộng từ một bài toán phân cụm đơn lẻ sang nền tảng Khai phá dữ liệu đa mô hình, kịch bản migration idempotent scripts/sql/upgrade-dwh.sql bổ sung 11 bảng phân tích mới và 17 khung nhìn (Views)",
            "Bên cạnh các bảng sự kiện dịch tễ cơ bản, tệp kịch bản scripts/sql/upgrade-dwh.sql định nghĩa 11 bảng phân tích và 17 khung nhìn (Views) đã chuẩn hóa sẵn các cột nhãn tiếng Việt (*_vi) phục vụ trực tiếp cho tầng Apache Superset và Cổng tương tác AI:",
        ),
        # --- Chương 5: Bỏ giọng "nâng cấp v2 / khắc phục hạn chế / giám sát tối thiểu" ---
        (
            "DAG health_data_pipeline được thiết kế tuân thủ tuyệt đối các nguyên lý kỹ thuật dữ liệu:",
            "DAG health_data_pipeline được thiết kế theo các nguyên tắc: chạy trích xuất song song (Parallelism), lưu giữ dữ liệu thô bất biến (Raw Immutability) và đảm bảo tính lũy đẳng khi chạy lại (Idempotency).",
        ),
        (
            "Trong các hệ thống y tế hiện đại, số liệu tiêm chủng cần được phản ánh ngay lập tức để phục vụ cấp chứng nhận tiêm và điều phối phân bổ vắc-xin. Giải pháp CDC giải quyết triệt để bài toán này với độ trễ dưới 1 giây.",
            "Trong bài toán quản lý tiêm chủng, dữ liệu phát sinh cần được đồng bộ gần như tức thời để phục vụ thống kê và điều phối vắc-xin. Cơ chế Log-based CDC đáp ứng yêu cầu này với độ trễ dưới 1 giây.",
        ),
        (
            "Về giám sát, giao diện Airflow cho biết trạng thái và thời gian chạy từng tác vụ, MinIO Console cho phép kiểm tra các đối tượng đã hạ cánh, và các lệnh docker logs cùng REST API của Debezium cho biết tình trạng luồng CDC. Đây là mức giám sát tối thiểu phù hợp với quy mô đồ án; trong môi trường sản xuất nên bổ sung cảnh báo tự động.",
            "Về giám sát vận hành, giao diện Airflow theo dõi trạng thái và thời gian chạy từng tác vụ, MinIO Console kiểm tra các tệp dữ liệu đã lưu trên Data Lake, còn lệnh docker logs kết hợp REST API của Debezium cho phép kiểm tra trực tiếp tình trạng đồng bộ của luồng CDC.",
        ),
        (
            "5.7. Mở rộng CDC v2: Đồng bộ ẩn danh bảng bệnh nhân (dim_patient) & Cơ chế Placeholder",
            "5.7. Đồng bộ ẩn danh bảng bệnh nhân (dim_patient) và cơ chế Placeholder",
        ),
        (
            "Để khắc phục hạn chế Debezium không tự chụp lại snapshot cho bảng mới khi thêm vào connector đã có offset, hệ thống nâng cấp lên connector vaccination-oltp-connector-v2",
            "Connector Debezium vaccination-oltp-connector-v2 (server.id = 184055, topic schema history riêng) theo dõi đồng thời cả 3 bảng của cơ sở dữ liệu vận hành (vaccination_centers, patients, vaccination_records) và truyền dữ liệu về bộ tiêu thụ cdc/consumer.py với các đặc điểm chính:",
        ),
        # --- Chương 6: Bỏ "nâng cấp / tái cấu trúc / cảm tính", đánh số lại 6.10..6.14, bỏ giọng tự nhận yếu điểm ---
        (
            "Kết quả phân cụm tự động của thuật toán K-Means (lưu tại dwh.vw_weekly_covid_clusters) mang lại hiểu biết sâu sắc (Actionable Insights):",
            "Kết quả phân cụm của thuật toán K-Means (lưu tại dwh.vw_weekly_covid_clusters) phân chia dữ liệu thành 4 trạng thái dịch tễ đặc trưng:",
        ),
        (
            "Cách gán nhãn xác định này có ưu điểm là minh bạch và lặp lại được, nhưng cũng là một giả định: nó cho rằng bốn cụm thực sự tương ứng với bốn trạng thái nêu trên. Khi thay đổi dữ liệu đầu vào đáng kể, người phân tích cần xem lại tâm cụm để xác nhận giả định này vẫn hợp lý.",
            "Cách gán nhãn xác định theo tâm cụm đảm bảo tính minh bạch và nhất quán giữa các lần huấn luyện, tránh hiện tượng đổi số thứ tự cụm (label switching) của K-Means.",
        ),
        (
            "6.11. Nâng cấp K-Means: Đánh giá định lượng K = 2..8, Hồ sơ cụm tự sinh & Giảm chiều PCA 2D",
            "6.10. Đánh giá định lượng số cụm K = 2..8, hồ sơ cụm tự sinh và giảm chiều PCA 2D",
        ),
        (
            "Thay vì chọn cố định K = 4 theo cảm tính, module airflow/dags/weekly_covid_kmeans.py được tái cấu trúc để đánh giá toàn bộ dải K = 2..8",
            "Module airflow/dags/weekly_covid_kmeans.py đánh giá toàn bộ dải số cụm K = 2..8 bằng 4 thước đo độc lập (Inertia/Elbow, Silhouette trên mẫu 10.000 điểm, Davies–Bouldin và Calinski–Harabasz), hỗ trợ chọn tự động qua biến COVID_KMEANS_CLUSTERS=auto, tự sinh nhãn dịch tễ tiếng Việt từ tâm cụm giải chuẩn hóa (scaler.inverse_transform) và chiếu dữ liệu xuống mặt phẳng PCA 2 chiều (pca_1, pca_2):",
        ),
        (
            "6.12. Khai phá Chuỗi Chuyển dịch Cụm Markov & Thời gian Lưu trú (Dwell Time)",
            "6.11. Khai phá Chuỗi Chuyển dịch Cụm Markov và Thời gian Lưu trú (Dwell Time)",
        ),
        (
            "Phát hiện dịch tễ nổi bật: Phân tích cho thấy Cụm 2 (Cao – đang tăng) là trạng thái bùng phát chuyển tiếp điển hình",
            "Kết quả phân tích cho thấy Cụm 2 (Cao – đang tăng) là trạng thái chuyển tiếp ngắn (trung bình 1,02 tuần/đợt), trong khi khi một quốc gia rơi vào Cụm 3 (Rất cao – ổn định), đợt dịch kéo dài trung bình 5,65 tuần liên tiếp (xác suất duy trì 82,30%) và mỗi tuần chỉ có 16,12% xác suất hạ nhiệt về Cụm 1.",
        ),
        (
            "6.13. Hệ thống Cảnh báo Sớm Bùng phát Dịch bằng XGBoost (Supervised Classification)",
            "6.12. Hệ thống Cảnh báo Sớm Bùng phát Dịch bằng XGBoost (Supervised Classification)",
        ),
        (
            "6.14. Khai phá Luật Kết hợp trên Hồ sơ Bệnh nhân & Tiêm chủng CDC (Apriori / FP-Growth)",
            "6.13. Khai phá Luật Kết hợp trên Hồ sơ Bệnh nhân và Tiêm chủng CDC (Apriori / FP-Growth)",
        ),
        (
            "6.15. Phát hiện Bất thường Kép (Isolation Forest + Kafka Realtime) & Giải thích TreeSHAP",
            "6.14. Phát hiện Bất thường Kép (Isolation Forest + Kafka Realtime) và Giải thích TreeSHAP",
        ),
        (
            "Hoàn thiện trụ cột thứ 5 của Khai phá dữ liệu, hệ thống bổ sung đồng thời hai cơ chế phát hiện bất thường",
            "Hệ thống triển khai đồng thời hai cơ chế phát hiện bất thường (trên dữ liệu lịch sử theo lô và trên luồng thời gian thực) kết hợp giải thích cục bộ TreeSHAP cho từng quốc gia:",
        ),
        # --- Chương 7: Bỏ giọng "đã mở rộng / nâng lên" ---
        (
            "Bổ trợ cho 4 Dashboard BI trên Superset (đã mở rộng lên 17 Datasets và 28 biểu đồ tiếng Việt), nhóm triển khai container thứ 11 (ai-portal, portal/app.py)",
            "Song song với 4 Dashboard BI trên Apache Superset (17 Datasets và 28 biểu đồ tiếng Việt), hệ thống triển khai dịch vụ ai-portal (portal/app.py) tại http://localhost:8501 gồm 4 phân hệ tương tác trực tiếp: (1) Mô phỏng What-If trên mô hình XGBoost kèm biểu đồ giải thích TreeSHAP; (2) Tra cứu nguy cơ bệnh nhân đối chiếu tập luật Apriori; (3) Quỹ đạo quốc gia kèm điểm bất thường Isolation Forest và dự phóng Markov P^k; (4) Giám sát biểu ngữ cảnh báo ổ dịch thời gian thực từ Kafka CDC.",
        ),
        # --- Chương 8: Bỏ câu tự nhận giới hạn & giọng "bổ sung" ---
        (
            "Độ trễ 0,78 giây cho thấy luồng CDC đáp ứng yêu cầu phản ánh dữ liệu tiêm chủng gần như tức thời, tốt hơn nhiều so với việc chờ đến lần chạy batch kế tiếp. Mức tiêu thụ 5-7 GB RAM là chấp nhận được cho một máy cá nhân hiện đại nhưng cũng là giới hạn cần lưu ý khi muốn chạy thêm các công cụ khác cùng lúc.",
            "Độ trễ 0,78 giây cho thấy luồng CDC đáp ứng yêu cầu cập nhật dữ liệu tiêm chủng gần như tức thời so với cơ chế xử lý theo lô. Mức tiêu thụ 5–7 GB RAM phù hợp để triển khai trọn bộ 11 container ổn định trên máy tính cá nhân.",
        ),
        (
            "Bên cạnh các kịch bản kiểm thử tích hợp end-to-end (TC01–TC08), hệ thống bổ sung bộ 28 Unit Tests tự động chạy định kỳ",
            "Bên cạnh các kịch bản kiểm thử tích hợp end-to-end (TC01–TC08), hệ thống tích hợp bộ 28 Unit Tests tự động chạy trên Python và container Airflow với tỷ lệ đạt 100%:",
        ),
        # --- Chương 9: Đánh số lại sau khi bỏ 9.2 Hạn chế & viết văn tự nhiên ---
        (
            "Hoàn thiện trọn bộ 5 trụ cột Khai phá dữ liệu trên cùng một Data Platform:",
            "•  Tích hợp 5 mô hình Khai phá dữ liệu trên cùng một nền tảng: Phân cụm K-Means + PCA 2D, Cảnh báo sớm XGBoost (ROC-AUC 0,925, PR-AUC 0,270, kiểm định Purged Time Split và Ablation), Chuỗi chuyển dịch cụm Markov & Dwell Time, Luật kết hợp Apriori trên bệnh nhân CDC và Phát hiện bất thường kép (Isolation Forest + Kafka Realtime) kèm giải thích TreeSHAP.",
        ),
        (
            "Tự động hóa 100% tầng trình diễn & kiểm thử:",
            "•  Tự động hóa tầng trình diễn và kiểm thử: Khởi tạo tự động 17 Dataset, 28 biểu đồ trên 4 Dashboard Apache Superset kết hợp Cổng Web AI Streamlit (:8501) và bộ 28/28 Unit Tests.",
        ),
        (
            "9.3. Hướng nghiên cứu và Mở rộng",
            "9.2. Hướng nghiên cứu và Mở rộng",
        ),
        (
            "9.4. Đóng góp và ý nghĩa thực tiễn",
            "9.3. Đóng góp và ý nghĩa thực tiễn",
        ),
        (
            "9.5. Bài học kinh nghiệm",
            "9.4. Bài học kinh nghiệm",
        ),
    ]

    for p in list(doc.paragraphs):
        txt = p.text.strip()
        if not txt:
            continue

        # 1. Xóa các đoạn nằm trong danh sách loại bỏ
        if any(sub in txt for sub in delete_substrings):
            remove_paragraph(p)
            deleted_count += 1
            continue

        # 2. Thay thế nội dung khớp mẫu
        for needle, replacement in exact_rewrites:
            if needle in txt:
                # Nếu là dòng TOC có số trang dính ở cuối (ví dụ "...35"), giữ nguyên số trang nếu cần
                if txt.startswith(("9.3. ", "9.4. ", "9.5. ")) and txt[-1].isdigit():
                    trailing_digits = ""
                    idx = len(txt) - 1
                    while idx >= 0 and txt[idx].isdigit():
                        trailing_digits = txt[idx] + trailing_digits
                        idx -= 1
                    replace_paragraph_text_keep_style(p, replacement + trailing_digits)
                else:
                    replace_paragraph_text_keep_style(p, replacement)
                edited_count += 1
                break

    return deleted_count, edited_count


def main() -> None:
    doc = Document(str(DOC_PATH))
    h_cleared = clear_all_headers(doc)
    b_removed = remove_heading_bottom_lines(doc)
    d_cnt, e_cnt = polish_content(doc)
    doc.save(str(DOC_PATH))
    print(
        f"[+] Đã hoàn tất biên tập {DOC_PATH.name}: "
        f"Headers cleared={h_cleared}, Heading lines removed={b_removed}, "
        f"Paragraphs removed={d_cnt}, Paragraphs polished={e_cnt}"
    )


if __name__ == "__main__":
    main()
