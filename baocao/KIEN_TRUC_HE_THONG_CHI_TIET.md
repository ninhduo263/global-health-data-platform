# TÀI LIỆU MÔ TẢ KIẾN TRÚC HỆ THỐNG CHI TIẾT
## Nền tảng Dữ liệu Đa nguồn, Đồng bộ Thời gian thực CDC & Khai phá Dịch tễ COVID-19

> **Học phần:** Kho dữ liệu & Khai phá dữ liệu (INT1422 — Học viện Công nghệ Bưu chính Viễn thông PTIT)  
> **Phiên bản hạ tầng:** Docker Compose (11 Containers thường trực + 2 Init Jobs, mạng `health_data_network`)  
> **Bản Word đầy đủ định dạng in ấn:** [`baocao/KIEN_TRUC_HE_THONG_CHI_TIET.docx`](./KIEN_TRUC_HE_THONG_CHI_TIET.docx)

---

## 1. Sơ đồ Kiến trúc Tổng thể 5 Tầng (Hybrid Batch ETL + Streaming CDC)

Hệ thống áp dụng **Kiến trúc Lai (Hybrid Batch + Streaming)** để xử lý song song hai đặc thù dữ liệu của y tế công cộng:
1. **Nhánh Batch ETL (Theo lịch):** Thu thập dữ liệu dịch tễ vĩ mô quốc tế từ nguồn bên thứ ba (**OWID CSV** & **WHO Public REST API**) qua **Apache Airflow**, lưu nguyên bản bất biến trên **MinIO S3 Data Lake** rồi làm sạch nạp vào **PostgreSQL DWH** và huấn luyện **5 mô hình Khai phá dữ liệu**.
2. **Nhánh Streaming Log-based CDC (< 3 giây):** Bắt trực tiếp nhật ký nhị phân **MySQL 8.0 Binlog (`ROW`)** qua **Debezium Connect 2.5 → Apache Kafka → Python CDC Consumer**, tự động cắt bỏ dữ liệu định danh cá nhân (**Privacy-by-Design**), đồng bộ vào Kho dữ liệu và chạy bộ dò ổ dịch trực tuyến (`StreamingOutbreakDetector`).

![Sơ đồ Kiến trúc Tổng thể 5 Tầng](./diagrams/01_kien_truc_tong_the_he_thong.png)

### Tóm tắt 5 Tầng Kiến trúc

| Tầng kiến trúc | Công nghệ chủ đạo | Vai trò cốt lõi | Mã nguồn / Cấu hình chính |
| :--- | :--- | :--- | :--- |
| **1. Nguồn Dữ liệu** | OWID CSV, WHO API, MySQL 8.0 OLTP (`:3307`) | Cung cấp ~393.903 bản ghi dịch tễ toàn cầu (ISO-3), đối chiếu WHO (ISO-2) và 3 bảng giao dịch bệnh nhân/tiêm chủng nội bộ bật Binlog `ROW`. | `scripts/sql/init-oltp.sql`, `scripts/seed_oltp_data.py` |
| **2. Thu thập & Điều phối** | Apache Airflow 2.9.3 (`:8081`), MinIO S3 (`:9000/:9001`), Debezium (`:8083`), Kafka (`:9092`), `cdc-consumer` | Điều phối DAG Batch theo lịch vào Data Lake S3 và đồng bộ Streaming CDC thời gian thực kèm cắt PII & dò ổ dịch 300s. | `airflow/dags/health_data_pipeline.py`, `cdc/consumer.py` |
| **3. Kho Dữ liệu & Ngữ nghĩa** | PostgreSQL 15 Alpine (`:5433`, `health_dwh`) | Lược đồ **Snowflake Schema** lưu dữ liệu cốt lõi, kết quả 5 mô hình ML và tầng ngữ nghĩa **17 Views `dwh.vw_*`** Việt hóa 100%. | `scripts/sql/init-dwh.sql`, `scripts/sql/upgrade-dwh.sql` |
| **4. Khai phá Dữ liệu (5 ML)** | `scikit-learn`, `xgboost` (TreeSHAP), Apriori, Isolation Forest | K-Means + PCA 2D, Chuỗi Markov + Dwell Time, XGBoost H=2 tuần + TreeSHAP, Apriori (40 luật) và Isolation Forest (1.130 tuần). | `airflow/dags/weekly_covid_kmeans.py`, `covid_cluster_transitions.py`, `covid_early_warning.py`, `patient_association_rules.py`, `covid_anomaly_detection.py` |
| **5. Phục vụ & Tương tác** | Apache Superset 3.1.1 (`:8089`), Streamlit AI Portal (`:8501`) | 4 Cụm Dashboard BI (28 biểu đồ khởi tạo qua REST API) kết hợp Cổng AI 4 Tab mô phỏng What-If trên model `.pkl` thật. | `scripts/init_superset_dashboards.py`, `portal/app.py` |

---

## 2. Cơ chế Phân tách Chủ quyền Ghi (Single-Writer) & Chống Xung đột ETL vs. CDC

Khi cả **Apache Airflow** và **Python CDC Consumer** cùng ghi vào chung một Kho dữ liệu PostgreSQL 15, hệ thống ngăn chặn tuyệt đối xung đột ghi đè, lỗi khóa ngoại và deadlock bằng **5 lớp phòng vệ**:

![Sơ đồ Cơ chế Phân tách Chủ quyền Ghi & Chống Xung đột ETL vs. CDC](./diagrams/02_luong_du_lieu_va_chong_xung_dot.png)

1. **Nguyên tắc Single-Writer Ownership:** Tập bảng ghi của Airflow (`dim_region`, `dim_country`, `dim_indicator`, `fact_cases`, `fact_who_covid_daily` + các bảng ML) và tập bảng ghi của CDC (`dim_patient`, `dim_vaccination_center`, `fact_vaccination`, `fact_realtime_anomalies`) hoàn toàn rời nhau. Task `extract_mysql_oltp` trên Airflow chỉ chụp CSV backup lên MinIO S3, **không ghi bảng OLTP vào DWH**.
2. **Tách khóa ngoại chéo miền:** `dim_patient.country_code` lưu `VARCHAR(10)` độc lập thay vì khóa ngoại cứng sang `dim_country(id)`, tránh khóa bảng khi Airflow cập nhật chiều quốc gia.
3. **Bảng dùng chung duy nhất `dwh.dim_date`:** Sử dụng khóa tự nhiên tất định `date_id = YYYYMMDD` (không dùng `SERIAL`), cả hai luồng chỉ chạy `INSERT ... ON CONFLICT (date_id) DO NOTHING`, tuyệt đối không `DELETE/TRUNCATE`.
4. **Xử lý lệch thứ tự Kafka bằng Placeholder Dimension & Manual Offset:** Nếu sự kiện `vaccination_records` đến trước `patients`, Consumer tạo trước dòng tạm `dim_patient(is_placeholder = TRUE)` rồi `UPSERT` điền đầy đủ khi tin bệnh nhân đến sau; chỉ gọi `consumer.commit()` trên Kafka sau khi `connection.commit()` trên PostgreSQL thành công.
5. **PostgreSQL MVCC (`READ COMMITTED`):** Luồng đọc từ Superset (`:8089`), AI Portal (`:8501`) và task Apriori chạy song song với luồng ghi mà không chặn khóa nhau và không bao giờ thấy bảng trống 0 dòng.

---

## 3. Kiến trúc Triển khai Hạ tầng Docker Compose (11 Containers + 2 Init Jobs)

Toàn bộ hệ thống vận hành trên mạng bridge nội bộ `health_data_network` với 7 Persistent Volumes và thư mục chia sẻ `./data/models/early_warning_model.pkl` nối trực tiếp kết quả huấn luyện từ Airflow sang Streamlit AI Portal.

![Sơ đồ Triển khai Hạ tầng Docker Compose](./diagrams/03_ha_tang_docker_11_containers.png)

### Quy hoạch 11 Containers & Cổng truy cập

| STT | Container | Image / Build | Cổng Host → Internal | Vai trò vận hành |
| :---: | :--- | :--- | :---: | :--- |
| 1 | `mysql-oltp` | `mysql:8.0` | `3307 → 3306` | CSDL OLTP tiêm chủng nội bộ (bật `binlog_format=ROW`) |
| 2 | `minio` | `elestio/minio:latest` | `9000` (API) / `9001` (UI) | Data Lake chuẩn S3 (`covid19-landing-zone`) |
| 3 | `postgres-dwh` | `postgres:15-alpine` | `5433 → 5432` | Kho dữ liệu Snowflake (`health_dwh`) + Airflow Metadata |
| 4 | `zookeeper` | `quay.io/debezium/zookeeper:2.5` | `2181` | Điều phối trạng thái cụm Kafka |
| 5 | `kafka` | `quay.io/debezium/kafka:2.5` | `9092 → 9092` | Message Broker lưu 3 topics `health_cdc.vaccination_oltp.*` |
| 6 | `debezium` | `quay.io/debezium/connect:2.5` | `8083 → 8083` | Đọc Binlog MySQL qua `vaccination-oltp-connector-v2` |
| 7 | `cdc-consumer` | `./cdc/Dockerfile` | Internal | Cắt PII, Placeholder Dim, UPSERT DWH & `StreamingOutbreakDetector` |
| 8 | `airflow-webserver` | `apache/airflow:2.9.3-python3.11` | `8081 → 8080` | Giao diện quản trị DAG (`admin/admin`) |
| 9 | `airflow-scheduler` | `apache/airflow:2.9.3-python3.11` | Internal | Lập lịch và thực thi Batch ETL + 5 mô hình Data Mining |
| 10 | `superset` | `apache/superset:3.1.1` | `8089 → 8088` | 4 Cụm Dashboard BI — 17 Datasets — 28 Biểu đồ (`admin/admin`) |
| 11 | `ai-portal` | `./portal/Dockerfile` | `8501 → 8501` | Cổng Tương tác AI Streamlit (4 Tab What-If & Cảnh báo Kafka) |

*(Kèm 2 tác vụ khởi tạo tự động một lần: `dwh-migrate` chạy `scripts/sql/upgrade-dwh.sql` và `airflow-init` migrate metadata DB, tạo tài khoản admin và khởi tạo bucket MinIO.)*

---

## 4. Định hướng Mở rộng lên Quy mô Sản xuất (Production Scalability)

- **Tách tầng Big Data Storage & Compute:** Nhờ tuân thủ chuẩn S3 (`boto3`) và hàng đợi Kafka, có thể chuyển MinIO sang AWS S3/GCS, nâng cấp tầng biến đổi Pandas sang Apache Spark/dbt và chuyển PostgreSQL sang ClickHouse/BigQuery khi dữ liệu đạt quy mô hàng trăm triệu bản ghi.
- **Mở rộng đa nguồn CDC & Đa Consumer:** Có thể đăng ký thêm các Debezium Connector cho nhiều CSDL bệnh viện (PostgreSQL, Oracle, SQL Server) đẩy chung vào Kafka, tăng số partition và chạy song song nhiều bản sao `cdc-consumer` trong cùng Consumer Group để nhân tuyến tính thông lượng.
