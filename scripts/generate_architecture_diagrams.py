# -*- coding: utf-8 -*-
"""
Vẽ và xuất 3 Sơ đồ Kiến trúc Hệ thống độ phân giải cao (2x Retina PNG)
cho Đồ án Kho dữ liệu & Khai phá dữ liệu COVID-19 (PTIT):
  1. baocao/diagrams/01_kien_truc_tong_the_he_thong.png
  2. baocao/diagrams/02_luong_du_lieu_va_chong_xung_dot.png
  3. baocao/diagrams/03_ha_tang_docker_11_containers.png

Thiết kế gọn chữ, trực quan, chuẩn báo cáo kỹ thuật (Clean Architectural Diagrams).
"""

from pathlib import Path
from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = REPO_ROOT / "baocao" / "diagrams"


def wrap_svg_html(svg_body: str, width: int, height: int) -> str:
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8"/>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: {width}px;
    height: {height}px;
    background: #FFFFFF;
    font-family: "Noto Sans", "Liberation Sans", Arial, sans-serif;
    overflow: hidden;
  }}
  svg {{ display: block; width: {width}px; height: {height}px; }}
  text {{ font-family: "Noto Sans", "Liberation Sans", Arial, sans-serif; }}
</style>
</head>
<body>
{svg_body}
</body>
</html>
"""


def build_diagram_1_overall() -> tuple[str, int, int]:
    """Sơ đồ 1: Kiến trúc Tổng thể 5 Tầng (Hybrid Batch ETL + Streaming CDC + 5 ML Models + Serving)."""
    W, H = 1600, 940
    svg = f"""
<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <filter id="shadow" x="-4%" y="-4%" width="108%" height="112%">
      <feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#0F172A" flood-opacity="0.08"/>
    </filter>
    <marker id="arr-navy" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1E3A8A"/>
    </marker>
    <marker id="arr-teal" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#0F766E"/>
    </marker>
    <marker id="arr-amber" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#D97706"/>
    </marker>
    <marker id="arr-purple" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#6D28D9"/>
    </marker>
    <linearGradient id="hdr-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#1E3A8A"/>
      <stop offset="100%" stop-color="#0F766E"/>
    </linearGradient>
  </defs>

  <!-- Background -->
  <rect width="{W}" height="{H}" fill="#F8FAFC"/>

  <!-- Header Banner -->
  <rect x="28" y="20" width="1544" height="72" rx="12" fill="url(#hdr-grad)" filter="url(#shadow)"/>
  <text x="800" y="52" text-anchor="middle" fill="#FFFFFF" font-size="22" font-weight="800" letter-spacing="0.4">
    KIẾN TRÚC TỔNG THỂ NỀN TẢNG DỮ LIỆU &amp; KHAI PHÁ DỊCH TỄ COVID-19 (HYBRID BATCH + STREAMING CDC)
  </text>
  <text x="800" y="76" text-anchor="middle" fill="#D1FAE5" font-size="13.5" font-weight="500">
    Docker Compose (11 Containers)  •  Batch ETL (Airflow + MinIO)  •  Realtime CDC (Debezium + Kafka)  •  Snowflake DWH  •  5 Mô hình Data Mining  •  Superset &amp; AI Portal
  </text>

  <!-- ==================== COLUMN 1: DATA SOURCES ==================== -->
  <rect x="28" y="114" width="236" height="748" rx="12" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5" filter="url(#shadow)"/>
  <rect x="28" y="114" width="236" height="42" rx="12" fill="#1E3A8A"/>
  <rect x="28" y="144" width="236" height="12" fill="#1E3A8A"/>
  <text x="146" y="140" text-anchor="middle" fill="#FFFFFF" font-size="14" font-weight="700">1. NGUỒN DỮ LIỆU</text>

  <!-- Source 1: OWID -->
  <rect x="46" y="182" width="200" height="130" rx="10" fill="#EFF6FF" stroke="#93C5FD" stroke-width="1.5"/>
  <text x="146" y="210" text-anchor="middle" fill="#1E3A8A" font-size="14.5" font-weight="800">OWID COVID-19</text>
  <text x="146" y="232" text-anchor="middle" fill="#334155" font-size="12">CSV Toàn cầu (ISO-3)</text>
  <text x="146" y="254" text-anchor="middle" fill="#475569" font-size="11.5">200+ Quốc gia • 2020–2024</text>
  <rect x="66" y="270" width="160" height="26" rx="6" fill="#DBEAFE"/>
  <text x="146" y="287" text-anchor="middle" fill="#1D4ED8" font-size="11.5" font-weight="700">~393.903 bản ghi ngày</text>

  <!-- Source 2: WHO -->
  <rect x="46" y="346" width="200" height="130" rx="10" fill="#EFF6FF" stroke="#93C5FD" stroke-width="1.5"/>
  <text x="146" y="374" text-anchor="middle" fill="#1E3A8A" font-size="14.5" font-weight="800">WHO Public API</text>
  <text x="146" y="396" text-anchor="middle" fill="#334155" font-size="12">REST API / CSV (ISO-2)</text>
  <text x="146" y="418" text-anchor="middle" fill="#475569" font-size="11.5">15 Quốc gia trọng điểm</text>
  <rect x="66" y="434" width="160" height="26" rx="6" fill="#DBEAFE"/>
  <text x="146" y="451" text-anchor="middle" fill="#1D4ED8" font-size="11.5" font-weight="700">Chuẩn hóa WHO Region</text>

  <!-- Source 3: MySQL OLTP -->
  <rect x="46" y="544" width="200" height="288" rx="10" fill="#ECFDF5" stroke="#6EE7B7" stroke-width="1.8"/>
  <text x="146" y="574" text-anchor="middle" fill="#0F766E" font-size="15" font-weight="800">MySQL 8.0 OLTP</text>
  <text x="146" y="594" text-anchor="middle" fill="#047857" font-size="11.5" font-weight="700">Port :3307 (Internal :3306)</text>
  <line x1="64" y1="608" x2="228" y2="608" stroke="#A7F3D0" stroke-width="1.2"/>
  <text x="146" y="630" text-anchor="middle" fill="#1E293B" font-size="12" font-weight="700">vaccination_oltp</text>
  <rect x="62" y="644" width="168" height="32" rx="6" fill="#FFFFFF" stroke="#A7F3D0"/>
  <text x="146" y="665" text-anchor="middle" fill="#334155" font-size="11.5">patients (PII + Bệnh nền)</text>
  <rect x="62" y="684" width="168" height="32" rx="6" fill="#FFFFFF" stroke="#A7F3D0"/>
  <text x="146" y="705" text-anchor="middle" fill="#334155" font-size="11.5">vaccination_records</text>
  <rect x="62" y="724" width="168" height="32" rx="6" fill="#FFFFFF" stroke="#A7F3D0"/>
  <text x="146" y="745" text-anchor="middle" fill="#334155" font-size="11.5">vaccination_centers</text>
  <rect x="62" y="772" width="168" height="40" rx="6" fill="#D1FAE5"/>
  <text x="146" y="790" text-anchor="middle" fill="#065F46" font-size="11.5" font-weight="800">binlog_format = ROW</text>
  <text x="146" y="805" text-anchor="middle" fill="#065F46" font-size="10.5">binlog_row_image = FULL</text>

  <!-- ==================== COLUMN 2: INGESTION & STREAMING ==================== -->
  <rect x="304" y="114" width="320" height="748" rx="12" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5" filter="url(#shadow)"/>
  <rect x="304" y="114" width="320" height="42" rx="12" fill="#0369A1"/>
  <rect x="304" y="144" width="320" height="12" fill="#0369A1"/>
  <text x="464" y="140" text-anchor="middle" fill="#FFFFFF" font-size="14" font-weight="700">2. THU THẬP &amp; ĐIỀU PHỐI KÉP</text>

  <!-- Batch Branch Box -->
  <rect x="322" y="176" width="284" height="304" rx="10" fill="#F0F9FF" stroke="#7DD3FC" stroke-width="1.5"/>
  <text x="464" y="200" text-anchor="middle" fill="#0369A1" font-size="13.5" font-weight="800">NHÁNH BATCH ETL (THEO LỊCH)</text>

  <rect x="340" y="216" width="248" height="106" rx="8" fill="#FFFFFF" stroke="#38BDF8" stroke-width="1.5"/>
  <text x="464" y="242" text-anchor="middle" fill="#0C4A6E" font-size="14" font-weight="800">Apache Airflow 2.9.3</text>
  <text x="464" y="262" text-anchor="middle" fill="#0284C7" font-size="11.5" font-weight="700">Port :8081 • LocalExecutor</text>
  <text x="464" y="284" text-anchor="middle" fill="#334155" font-size="11.5">DAG: health_data_pipeline</text>
  <text x="464" y="304" text-anchor="middle" fill="#475569" font-size="11">Extract → Clean → Load → 5 ML Tasks</text>

  <line x1="464" y1="322" x2="464" y2="356" stroke="#1E3A8A" stroke-width="2.2" marker-end="url(#arr-navy)"/>
  <text x="530" y="344" fill="#1E3A8A" font-size="10.5" font-weight="700">S3 boto3</text>

  <rect x="340" y="360" width="248" height="104" rx="8" fill="#FFFBEB" stroke="#FCD34D" stroke-width="1.5"/>
  <text x="464" y="386" text-anchor="middle" fill="#B45309" font-size="14" font-weight="800">MinIO Data Lake (S3)</text>
  <text x="464" y="406" text-anchor="middle" fill="#D97706" font-size="11.5" font-weight="700">API :9000 • Console :9001</text>
  <text x="464" y="428" text-anchor="middle" fill="#334155" font-size="11.5">Bucket: covid19-landing-zone</text>
  <text x="464" y="448" text-anchor="middle" fill="#78350F" font-size="10.8">raw/owid/ • raw/who/ • raw/oltp/</text>

  <!-- Streaming CDC Branch Box -->
  <rect x="322" y="502" width="284" height="342" rx="10" fill="#F0FDFA" stroke="#5EEAD4" stroke-width="1.8"/>
  <text x="464" y="526" text-anchor="middle" fill="#0F766E" font-size="13.5" font-weight="800">NHÁNH STREAMING CDC (&lt; 3 GIÂY)</text>

  <rect x="340" y="542" width="248" height="62" rx="8" fill="#FFFFFF" stroke="#2DD4BF" stroke-width="1.5"/>
  <text x="464" y="566" text-anchor="middle" fill="#115E59" font-size="13.5" font-weight="800">Debezium Connect 2.5</text>
  <text x="464" y="588" text-anchor="middle" fill="#0F766E" font-size="11.2">Port :8083 • Connector v2 (3 bảng)</text>

  <line x1="464" y1="604" x2="464" y2="632" stroke="#0F766E" stroke-width="2.2" marker-end="url(#arr-teal)"/>

  <rect x="340" y="636" width="248" height="66" rx="8" fill="#FFFFFF" stroke="#2DD4BF" stroke-width="1.5"/>
  <text x="464" y="660" text-anchor="middle" fill="#115E59" font-size="13.5" font-weight="800">Apache Kafka + Zookeeper</text>
  <text x="464" y="682" text-anchor="middle" fill="#0F766E" font-size="11.2">:9092 / :2181 • 3 Topics health_cdc.*</text>

  <line x1="464" y1="702" x2="464" y2="730" stroke="#0F766E" stroke-width="2.2" marker-end="url(#arr-teal)"/>

  <rect x="340" y="734" width="248" height="94" rx="8" fill="#CCFBF1" stroke="#0D9488" stroke-width="1.6"/>
  <text x="464" y="758" text-anchor="middle" fill="#134E4A" font-size="13.5" font-weight="800">Python CDC Consumer</text>
  <text x="464" y="778" text-anchor="middle" fill="#0F766E" font-size="11.2">• Cắt PII (full_name, citizen_hash)</text>
  <text x="464" y="796" text-anchor="middle" fill="#0F766E" font-size="11.2">• Placeholder Dim &amp; Manual Offset</text>
  <text x="464" y="814" text-anchor="middle" fill="#B91C1C" font-size="11.2" font-weight="700">• Outbreak Detector (300s, Z-Score)</text>

  <!-- ==================== COLUMN 3: DWH & SEMANTIC LAYER ==================== -->
  <rect x="664" y="114" width="290" height="748" rx="12" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5" filter="url(#shadow)"/>
  <rect x="664" y="114" width="290" height="42" rx="12" fill="#4338CA"/>
  <rect x="664" y="144" width="290" height="12" fill="#4338CA"/>
  <text x="809" y="140" text-anchor="middle" fill="#FFFFFF" font-size="14" font-weight="700">3. KHO DỮ LIỆU (POSTGRESQL)</text>

  <text x="809" y="178" text-anchor="middle" fill="#312E81" font-size="13" font-weight="800">PostgreSQL 15 • Port :5433</text>
  <text x="809" y="196" text-anchor="middle" fill="#6366F1" font-size="11.5" font-weight="700">Snowflake Schema (health_dwh)</text>

  <!-- Core Dim & Fact -->
  <rect x="682" y="212" width="254" height="184" rx="10" fill="#EEF2FF" stroke="#A5B4FC" stroke-width="1.5"/>
  <text x="809" y="236" text-anchor="middle" fill="#3730A3" font-size="13" font-weight="800">Bảng Chiều &amp; Sự kiện Cốt lõi</text>
  <text x="698" y="260" fill="#1E293B" font-size="11.5" font-weight="700">Batch (Airflow):</text>
  <text x="698" y="278" fill="#334155" font-size="11">dim_region, dim_country, dim_indicator</text>
  <text x="698" y="294" fill="#334155" font-size="11">fact_cases, fact_who_covid_daily</text>
  <text x="698" y="318" fill="#0F766E" font-size="11.5" font-weight="700">Realtime (CDC):</text>
  <text x="698" y="336" fill="#334155" font-size="11">dim_patient (ẩn danh), dim_vax_center</text>
  <text x="698" y="352" fill="#334155" font-size="11">fact_vaccination, fact_realtime_anomalies</text>
  <rect x="698" y="364" width="222" height="22" rx="5" fill="#E0E7FF"/>
  <text x="809" y="379" text-anchor="middle" fill="#3730A3" font-size="10.8" font-weight="700">Chung: dim_date (YYYYMMDD)</text>

  <!-- ML Result Tables -->
  <rect x="682" y="416" width="254" height="194" rx="10" fill="#F5F3FF" stroke="#C4B5FD" stroke-width="1.5"/>
  <text x="809" y="440" text-anchor="middle" fill="#5B21B6" font-size="13" font-weight="800">Bảng Kết quả Khai phá (ML)</text>
  <text x="698" y="464" fill="#334155" font-size="11">• fact_weekly_covid_clusters</text>
  <text x="698" y="484" fill="#334155" font-size="11">• fact_kmeans_evaluation / _profile</text>
  <text x="698" y="504" fill="#334155" font-size="11">• fact_cluster_transition / _dwell_time</text>
  <text x="698" y="524" fill="#334155" font-size="11">• fact_early_warning (+ TreeSHAP)</text>
  <text x="698" y="544" fill="#334155" font-size="11">• fact_early_warning_evaluation / _fi</text>
  <text x="698" y="564" fill="#334155" font-size="11">• fact_patient_association_rules</text>
  <text x="698" y="584" fill="#334155" font-size="11">• fact_covid_anomalies (1.130 tuần)</text>

  <!-- Semantic Views -->
  <rect x="682" y="630" width="254" height="214" rx="10" fill="#EFF6FF" stroke="#60A5FA" stroke-width="1.8"/>
  <text x="809" y="656" text-anchor="middle" fill="#1E3A8A" font-size="13.5" font-weight="800">Tầng Ngữ nghĩa (17 Views)</text>
  <text x="809" y="676" text-anchor="middle" fill="#1D4ED8" font-size="11.5" font-weight="700">dwh.vw_* (Việt hóa 100%)</text>
  <text x="698" y="700" fill="#334155" font-size="11">• vw_weekly_covid_clusters, _eval</text>
  <text x="698" y="720" fill="#334155" font-size="11">• vw_cluster_transition, _dwell_time</text>
  <text x="698" y="740" fill="#334155" font-size="11">• vw_early_warning_latest, _eval, _fi</text>
  <text x="698" y="760" fill="#334155" font-size="11">• vw_dashboard_patients, _vaccinations</text>
  <text x="698" y="780" fill="#334155" font-size="11">• vw_patient_association_rules</text>
  <text x="698" y="800" fill="#334155" font-size="11">• vw_covid_anomalies, _realtime_*</text>
  <rect x="698" y="812" width="222" height="22" rx="5" fill="#DBEAFE"/>
  <text x="809" y="827" text-anchor="middle" fill="#1E40AF" font-size="10.8" font-weight="700">PostgreSQL MVCC • Zero Read Lock</text>

  <!-- ==================== COLUMN 4: DATA MINING ENGINE ==================== -->
  <rect x="994" y="114" width="256" height="748" rx="12" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5" filter="url(#shadow)"/>
  <rect x="994" y="114" width="256" height="42" rx="12" fill="#6D28D9"/>
  <rect x="994" y="144" width="256" height="12" fill="#6D28D9"/>
  <text x="1122" y="140" text-anchor="middle" fill="#FFFFFF" font-size="14" font-weight="700">4. KHAI PHÁ DỮ LIỆU (5 ML)</text>

  <!-- Model 1 -->
  <rect x="1012" y="178" width="220" height="106" rx="9" fill="#F5F3FF" stroke="#A78BFA" stroke-width="1.5"/>
  <text x="1122" y="202" text-anchor="middle" fill="#5B21B6" font-size="13.5" font-weight="800">1. K-Means &amp; PCA 2D</text>
  <text x="1122" y="222" text-anchor="middle" fill="#334155" font-size="11.5">Kiểm định K = 2..8 • K = 4</text>
  <text x="1122" y="242" text-anchor="middle" fill="#475569" font-size="11">Sil = 0,548 • 56.477 tuần–QG</text>
  <text x="1122" y="262" text-anchor="middle" fill="#6D28D9" font-size="10.8" font-weight="700">Tự sinh nhãn tiếng Việt</text>

  <!-- Model 2 -->
  <rect x="1012" y="302" width="220" height="102" rx="9" fill="#F5F3FF" stroke="#A78BFA" stroke-width="1.5"/>
  <text x="1122" y="326" text-anchor="middle" fill="#5B21B6" font-size="13.5" font-weight="800">2. Chuỗi Markov</text>
  <text x="1122" y="346" text-anchor="middle" fill="#334155" font-size="11.5">Ma trận chuyển cụm P (4×4)</text>
  <text x="1122" y="366" text-anchor="middle" fill="#475569" font-size="11">Dwell Time: Cụm 2 (1,02w)</text>
  <text x="1122" y="386" text-anchor="middle" fill="#475569" font-size="11">Cụm 3 đỉnh dịch (5,65w)</text>

  <!-- Model 3 -->
  <rect x="1012" y="422" width="220" height="122" rx="9" fill="#EFF6FF" stroke="#60A5FA" stroke-width="1.8"/>
  <text x="1122" y="446" text-anchor="middle" fill="#1E3A8A" font-size="13.5" font-weight="800">3. XGBoost + TreeSHAP</text>
  <text x="1122" y="466" text-anchor="middle" fill="#334155" font-size="11.5">Cảnh báo sớm H = 2 tuần</text>
  <text x="1122" y="486" text-anchor="middle" fill="#1D4ED8" font-size="11.2" font-weight="700">ROC-AUC 0,925 • PR 0,270</text>
  <text x="1122" y="506" text-anchor="middle" fill="#475569" font-size="10.8">Purged Time Split (2w gap)</text>
  <rect x="1026" y="514" width="192" height="22" rx="5" fill="#DBEAFE"/>
  <text x="1122" y="529" text-anchor="middle" fill="#1E40AF" font-size="10.5" font-weight="700">Xuất early_warning_model.pkl</text>

  <!-- Model 4 -->
  <rect x="1012" y="562" width="220" height="102" rx="9" fill="#ECFDF5" stroke="#6EE7B7" stroke-width="1.5"/>
  <text x="1122" y="586" text-anchor="middle" fill="#0F766E" font-size="13.5" font-weight="800">4. Apriori / FP-Growth</text>
  <text x="1122" y="606" text-anchor="middle" fill="#334155" font-size="11.5">40 Luật dịch tễ bệnh nhân</text>
  <text x="1122" y="626" text-anchor="middle" fill="#047857" font-size="11.2" font-weight="700">Top Lift = 2,96x (Conf 82,8%)</text>
  <text x="1122" y="646" text-anchor="middle" fill="#475569" font-size="10.8">Giỏ 5 chiều (Tuổi–Bệnh–Mũi)</text>

  <!-- Model 5 -->
  <rect x="1012" y="682" width="220" height="104" rx="9" fill="#FEF2F2" stroke="#FCA5A5" stroke-width="1.5"/>
  <text x="1122" y="706" text-anchor="middle" fill="#B91C1C" font-size="13.5" font-weight="800">5. Isolation Forest</text>
  <text x="1122" y="726" text-anchor="middle" fill="#334155" font-size="11.5">Cô lập 1.130 tuần dị thường</text>
  <text x="1122" y="746" text-anchor="middle" fill="#475569" font-size="11">570 Nhiễu • 532 Tử vong</text>
  <text x="1122" y="766" text-anchor="middle" fill="#475569" font-size="11">28 Đột biến ca cục bộ</text>

  <!-- Shared Volume Note -->
  <rect x="1012" y="804" width="220" height="40" rx="8" fill="#FEF3C7" stroke="#F59E0B" stroke-width="1.3"/>
  <text x="1122" y="822" text-anchor="middle" fill="#92400E" font-size="11" font-weight="800">Shared Volume: ./data/models/</text>
  <text x="1122" y="837" text-anchor="middle" fill="#92400E" font-size="10.5">Airflow (Ghi) → AI Portal (Đọc)</text>

  <!-- ==================== COLUMN 5: SERVING LAYER ==================== -->
  <rect x="1290" y="114" width="282" height="748" rx="12" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5" filter="url(#shadow)"/>
  <rect x="1290" y="114" width="282" height="42" rx="12" fill="#0F766E"/>
  <rect x="1290" y="144" width="282" height="12" fill="#0F766E"/>
  <text x="1431" y="140" text-anchor="middle" fill="#FFFFFF" font-size="14" font-weight="700">5. PHỤC VỤ &amp; TƯƠNG TÁC</text>

  <!-- Apache Superset -->
  <rect x="1308" y="178" width="246" height="314" rx="10" fill="#EFF6FF" stroke="#3B82F6" stroke-width="1.8"/>
  <text x="1431" y="206" text-anchor="middle" fill="#1E3A8A" font-size="15" font-weight="800">Apache Superset 3.1</text>
  <text x="1431" y="226" text-anchor="middle" fill="#1D4ED8" font-size="11.5" font-weight="700">Port :8089 • 4 Cụm • 28 Biểu đồ</text>
  <line x1="1324" y1="240" x2="1538" y2="240" stroke="#BFDBFE" stroke-width="1.2"/>

  <rect x="1322" y="252" width="218" height="48" rx="7" fill="#FFFFFF" stroke="#93C5FD"/>
  <text x="1431" y="272" text-anchor="middle" fill="#1E3A8A" font-size="11.8" font-weight="700">Dashboard 1 (4 biểu đồ)</text>
  <text x="1431" y="290" text-anchor="middle" fill="#475569" font-size="10.8">Tổng quan 4 Nhóm K-Means</text>

  <rect x="1322" y="310" width="218" height="48" rx="7" fill="#FFFFFF" stroke="#93C5FD"/>
  <text x="1431" y="330" text-anchor="middle" fill="#1E3A8A" font-size="11.8" font-weight="700">Dashboard 2 (8 biểu đồ)</text>
  <text x="1431" y="348" text-anchor="middle" fill="#475569" font-size="10.8">Kiểm định K, PCA 2D &amp; Markov</text>

  <rect x="1322" y="368" width="218" height="48" rx="7" fill="#FFFFFF" stroke="#93C5FD"/>
  <text x="1431" y="388" text-anchor="middle" fill="#1E3A8A" font-size="11.8" font-weight="700">Dashboard 3 (7 biểu đồ)</text>
  <text x="1431" y="406" text-anchor="middle" fill="#475569" font-size="10.8">XGBoost + TreeSHAP &amp; IF</text>

  <rect x="1322" y="426" width="218" height="48" rx="7" fill="#FFFFFF" stroke="#93C5FD"/>
  <text x="1431" y="446" text-anchor="middle" fill="#1E3A8A" font-size="11.8" font-weight="700">Dashboard 4 (9 biểu đồ)</text>
  <text x="1431" y="464" text-anchor="middle" fill="#475569" font-size="10.8">CDC Ẩn danh, Apriori &amp; Kafka</text>

  <!-- Streamlit AI Portal -->
  <rect x="1308" y="514" width="246" height="330" rx="10" fill="#F0FDFA" stroke="#0D9488" stroke-width="1.8"/>
  <text x="1431" y="542" text-anchor="middle" fill="#0F766E" font-size="15" font-weight="800">Streamlit AI Portal</text>
  <text x="1431" y="562" text-anchor="middle" fill="#047857" font-size="11.5" font-weight="700">Port :8501 • 4 Tab Suy luận Động</text>
  <line x1="1324" y1="576" x2="1538" y2="576" stroke="#99F6E4" stroke-width="1.2"/>

  <rect x="1322" y="586" width="218" height="32" rx="6" fill="#FEE2E2" stroke="#F87171"/>
  <text x="1431" y="607" text-anchor="middle" fill="#B91C1C" font-size="11" font-weight="800">Banner Báo động Đỏ Kafka CDC</text>

  <rect x="1322" y="628" width="218" height="44" rx="7" fill="#FFFFFF" stroke="#5EEAD4"/>
  <text x="1431" y="646" text-anchor="middle" fill="#0F766E" font-size="11.5" font-weight="700">Tab 1: Mô phỏng What-If</text>
  <text x="1431" y="663" text-anchor="middle" fill="#475569" font-size="10.5">Gọi trực tiếp .pkl + TreeSHAP</text>

  <rect x="1322" y="680" width="218" height="44" rx="7" fill="#FFFFFF" stroke="#5EEAD4"/>
  <text x="1431" y="698" text-anchor="middle" fill="#0F766E" font-size="11.5" font-weight="700">Tab 2: Tra cứu Apriori</text>
  <text x="1431" y="715" text-anchor="middle" fill="#475569" font-size="10.5">Khớp hồ sơ bệnh nhân 5 chiều</text>

  <rect x="1322" y="732" width="218" height="44" rx="7" fill="#FFFFFF" stroke="#5EEAD4"/>
  <text x="1431" y="750" text-anchor="middle" fill="#0F766E" font-size="11.5" font-weight="700">Tab 3: Quỹ đạo &amp; Markov Pᵏ</text>
  <text x="1431" y="767" text-anchor="middle" fill="#475569" font-size="10.5">Lịch sử 235 QG + Dự phóng k tuần</text>

  <rect x="1322" y="784" width="218" height="44" rx="7" fill="#FFFFFF" stroke="#5EEAD4"/>
  <text x="1431" y="802" text-anchor="middle" fill="#0F766E" font-size="11.5" font-weight="700">Tab 4: Bất thường Kép</text>
  <text x="1431" y="819" text-anchor="middle" fill="#475569" font-size="10.5">Kafka (Giờ VN) + Isolation Forest</text>

  <!-- ==================== ARROWS BETWEEN COLUMNS ==================== -->
  <!-- OWID & WHO -> Airflow -->
  <path d="M 246 247 L 336 247" fill="none" stroke="#1E3A8A" stroke-width="2.4" marker-end="url(#arr-navy)"/>
  <path d="M 246 411 L 284 411 L 284 282 L 336 282" fill="none" stroke="#1E3A8A" stroke-width="2.4" marker-end="url(#arr-navy)"/>
  <!-- MySQL -> Debezium (Binlog) -->
  <path d="M 246 573 L 336 573" fill="none" stroke="#0F766E" stroke-width="2.8" marker-end="url(#arr-teal)"/>
  <text x="291" y="563" text-anchor="middle" fill="#0F766E" font-size="10.5" font-weight="800">Binlog</text>

  <!-- Airflow/MinIO -> PostgreSQL DWH -->
  <path d="M 588 269 L 678 269" fill="none" stroke="#1E3A8A" stroke-width="2.5" marker-end="url(#arr-navy)"/>
  <text x="633" y="258" text-anchor="middle" fill="#1E3A8A" font-size="10.2" font-weight="700">Batch</text>

  <!-- CDC Consumer -> PostgreSQL DWH -->
  <path d="M 588 780 L 638 780 L 638 345 L 678 345" fill="none" stroke="#0F766E" stroke-width="2.8" marker-end="url(#arr-teal)"/>
  <text x="633" y="545" text-anchor="middle" fill="#0F766E" font-size="10.2" font-weight="800" transform="rotate(-90 633 545)">UPSERT (&lt; 2s)</text>

  <!-- DWH <-> Data Mining Engine -->
  <path d="M 936 300 L 990 300" fill="none" stroke="#6D28D9" stroke-width="2.4" marker-end="url(#arr-purple)"/>
  <path d="M 990 500 L 940 500" fill="none" stroke="#6D28D9" stroke-width="2.4" marker-end="url(#arr-purple)"/>
  <text x="964" y="289" text-anchor="middle" fill="#6D28D9" font-size="10" font-weight="700">Đọc</text>
  <text x="964" y="489" text-anchor="middle" fill="#6D28D9" font-size="10" font-weight="700">Ghi ML</text>

  <!-- Semantic Views -> Superset & AI Portal -->
  <path d="M 936 738 L 972 738 L 972 886 L 1270 886 L 1270 340 L 1304 340" fill="none" stroke="#1E3A8A" stroke-width="2.4" marker-end="url(#arr-navy)"/>
  <path d="M 1270 700 L 1304 700" fill="none" stroke="#0F766E" stroke-width="2.4" marker-end="url(#arr-teal)"/>

  <!-- Shared .pkl -> AI Portal -->
  <path d="M 1232 824 L 1258 824 L 1258 650 L 1304 650" fill="none" stroke="#D97706" stroke-width="2.4" stroke-dasharray="6,4" marker-end="url(#arr-amber)"/>

  <!-- Footer Legend -->
  <rect x="28" y="882" width="1544" height="40" rx="8" fill="#FFFFFF" stroke="#E2E8F0"/>
  <line x1="56" y1="902" x2="96" y2="902" stroke="#1E3A8A" stroke-width="3"/>
  <text x="106" y="907" fill="#334155" font-size="12" font-weight="600">Luồng Batch ETL &amp; OLAP BI</text>

  <line x1="330" y1="902" x2="370" y2="902" stroke="#0F766E" stroke-width="3"/>
  <text x="380" y="907" fill="#334155" font-size="12" font-weight="600">Luồng Streaming CDC Realtime (&lt; 3 giây)</text>

  <line x1="680" y1="902" x2="720" y2="902" stroke="#6D28D9" stroke-width="3"/>
  <text x="730" y="907" fill="#334155" font-size="12" font-weight="600">Huấn luyện &amp; Lưu trữ 5 Mô hình Data Mining</text>

  <line x1="1060" y1="902" x2="1100" y2="902" stroke="#D97706" stroke-width="3" stroke-dasharray="6,4"/>
  <text x="1110" y="907" fill="#334155" font-size="12" font-weight="600">Chia sẻ Artifact Model (.pkl) cho Suy luận What-If</text>
</svg>
"""
    return svg, W, H


def build_diagram_2_concurrency() -> tuple[str, int, int]:
    """Sơ đồ 2: Cơ chế Phân tách Chủ quyền Ghi (Single-Writer) & Chống Xung đột ETL vs CDC."""
    W, H = 1520, 760
    svg = f"""
<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <filter id="sh2" x="-4%" y="-4%" width="108%" height="112%">
      <feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#0F172A" flood-opacity="0.08"/>
    </filter>
    <marker id="a-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1D4ED8"/>
    </marker>
    <marker id="a-teal" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#0F766E"/>
    </marker>
    <marker id="a-amber" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#D97706"/>
    </marker>
  </defs>

  <rect width="{W}" height="{H}" fill="#F8FAFC"/>

  <!-- Header -->
  <rect x="28" y="20" width="1464" height="68" rx="12" fill="#1E3A8A" filter="url(#sh2)"/>
  <text x="760" y="50" text-anchor="middle" fill="#FFFFFF" font-size="21" font-weight="800">
    CƠ CHẾ PHÂN TÁCH CHỦ QUYỀN GHI (SINGLE-WRITER) &amp; CHỐNG XUNG ĐỘT ETL VS. CDC
  </text>
  <text x="760" y="73" text-anchor="middle" fill="#BFDBFE" font-size="13">
    Đảm bảo tính nguyên tử ACID, lũy đẳng (Idempotency) và Đọc – Ghi đồng thời không khóa nhau (PostgreSQL MVCC)
  </text>

  <!-- LEFT: TWO WRITER LANES -->
  <!-- Lane A: Airflow -->
  <rect x="28" y="114" width="380" height="270" rx="12" fill="#EFF6FF" stroke="#3B82F6" stroke-width="2" filter="url(#sh2)"/>
  <rect x="28" y="114" width="380" height="40" rx="12" fill="#1D4ED8"/>
  <rect x="28" y="142" width="380" height="12" fill="#1D4ED8"/>
  <text x="218" y="139" text-anchor="middle" fill="#FFFFFF" font-size="14" font-weight="800">LUỒNG GHI A: APACHE AIRFLOW (BATCH)</text>
  <text x="52" y="182" fill="#1E3A8A" font-size="13" font-weight="700">• max_active_runs = 1 (Chống chạy chồng)</text>
  <text x="52" y="210" fill="#334155" font-size="12.5">• 1 Transaction ACID duy nhất cho mỗi lô</text>
  <text x="52" y="238" fill="#334155" font-size="12.5">• ON CONFLICT DO UPDATE (Lũy đẳng 100%)</text>
  <text x="52" y="266" fill="#334155" font-size="12.5">• Task extract_mysql_oltp chỉ backup MinIO,</text>
  <text x="64" y="286" fill="#1D4ED8" font-size="12.5" font-weight="700">KHÔNG ghi bảng OLTP vào DWH</text>
  <rect x="48" y="310" width="340" height="54" rx="8" fill="#FFFFFF" stroke="#93C5FD"/>
  <text x="218" y="333" text-anchor="middle" fill="#1E40AF" font-size="12" font-weight="800">Task Apriori đọc dim_patient &amp; fact_vaccination</text>
  <text x="218" y="353" text-anchor="middle" fill="#475569" font-size="11.5">→ Chỉ SELECT (Snapshot Isolation MVCC)</text>

  <!-- Lane B: CDC -->
  <rect x="28" y="420" width="380" height="310" rx="12" fill="#F0FDFA" stroke="#0D9488" stroke-width="2" filter="url(#sh2)"/>
  <rect x="28" y="420" width="380" height="40" rx="12" fill="#0F766E"/>
  <rect x="28" y="448" width="380" height="12" fill="#0F766E"/>
  <text x="218" y="445" text-anchor="middle" fill="#FFFFFF" font-size="14" font-weight="800">LUỒNG GHI B: PYTHON CDC CONSUMER</text>
  <text x="52" y="488" fill="#115E59" font-size="13" font-weight="700">• Độc quyền ghi miền Bệnh nhân &amp; Tiêm chủng</text>
  <text x="52" y="516" fill="#334155" font-size="12.5">• enable_auto_commit = False (Manual Offset)</text>
  <text x="52" y="544" fill="#334155" font-size="12.5">• Commit PG trước → Commit Kafka sau</text>
  <text x="52" y="572" fill="#334155" font-size="12.5">• Tách khóa ngoại chéo: country_code VARCHAR</text>
  <rect x="48" y="594" width="340" height="114" rx="8" fill="#FFFFFF" stroke="#5EEAD4"/>
  <text x="218" y="618" text-anchor="middle" fill="#0F766E" font-size="12.5" font-weight="800">Xử lý lệch thứ tự Topic (Placeholder Dim)</text>
  <text x="218" y="640" text-anchor="middle" fill="#334155" font-size="11.5">1. Mũi tiêm đến trước → Tạo dim_patient tạm</text>
  <text x="218" y="658" text-anchor="middle" fill="#047857" font-size="11.5" font-weight="700">(is_placeholder = TRUE)</text>
  <text x="218" y="680" text-anchor="middle" fill="#334155" font-size="11.5">2. Hồ sơ bệnh nhân đến sau → UPSERT điền đủ</text>
  <text x="218" y="698" text-anchor="middle" fill="#047857" font-size="11.5" font-weight="700">(is_placeholder = FALSE)</text>

  <!-- CENTER: POSTGRESQL DWH PARTITIONED OWNERSHIP -->
  <rect x="498" y="114" width="580" height="616" rx="14" fill="#FFFFFF" stroke="#4338CA" stroke-width="2.2" filter="url(#sh2)"/>
  <rect x="498" y="114" width="580" height="44" rx="14" fill="#3730A3"/>
  <rect x="498" y="144" width="580" height="14" fill="#3730A3"/>
  <text x="788" y="142" text-anchor="middle" fill="#FFFFFF" font-size="15" font-weight="800">POSTGRESQL 15 DATA WAREHOUSE (health_dwh)</text>

  <!-- Zone 1: Airflow Exclusive -->
  <rect x="524" y="178" width="528" height="180" rx="10" fill="#EFF6FF" stroke="#93C5FD" stroke-width="1.6"/>
  <text x="788" y="204" text-anchor="middle" fill="#1E3A8A" font-size="13.5" font-weight="800">VÙNG ĐỘC QUYỀN GHI CỦA AIRFLOW (SINGLE-WRITER A)</text>
  <rect x="544" y="220" width="236" height="120" rx="8" fill="#FFFFFF" stroke="#BFDBFE"/>
  <text x="662" y="244" text-anchor="middle" fill="#1D4ED8" font-size="12.5" font-weight="800">Bảng Dịch tễ Vĩ mô</text>
  <text x="662" y="268" text-anchor="middle" fill="#334155" font-size="11.5">dim_region • dim_country</text>
  <text x="662" y="288" text-anchor="middle" fill="#334155" font-size="11.5">dim_indicator</text>
  <text x="662" y="308" text-anchor="middle" fill="#334155" font-size="11.5">fact_cases (UNIQUE country,date)</text>
  <text x="662" y="328" text-anchor="middle" fill="#334155" font-size="11.5">fact_who_covid_daily</text>

  <rect x="796" y="220" width="236" height="120" rx="8" fill="#FFFFFF" stroke="#BFDBFE"/>
  <text x="914" y="244" text-anchor="middle" fill="#6D28D9" font-size="12.5" font-weight="800">Bảng Kết quả 5 Mô hình ML</text>
  <text x="914" y="268" text-anchor="middle" fill="#334155" font-size="11.5">fact_weekly_covid_clusters</text>
  <text x="914" y="288" text-anchor="middle" fill="#334155" font-size="11.5">fact_cluster_transition / dwell</text>
  <text x="914" y="308" text-anchor="middle" fill="#334155" font-size="11.5">fact_early_warning (+SHAP)</text>
  <text x="914" y="328" text-anchor="middle" fill="#334155" font-size="11.5">fact_patient_association_rules</text>

  <!-- Zone 2: Shared dim_date -->
  <rect x="524" y="378" width="528" height="106" rx="10" fill="#FFFBEB" stroke="#F59E0B" stroke-width="2"/>
  <text x="788" y="404" text-anchor="middle" fill="#B45309" font-size="13.5" font-weight="800">BẢNG DÙNG CHUNG DUY NHẤT: dwh.dim_date</text>
  <text x="788" y="428" text-anchor="middle" fill="#78350F" font-size="12" font-weight="700">Khóa tự nhiên tất định: date_id = YYYYMMDD (Không dùng SERIAL)</text>
  <text x="788" y="450" text-anchor="middle" fill="#334155" font-size="11.8">Cả 2 luồng chỉ chạy: INSERT INTO dwh.dim_date ... ON CONFLICT (date_id) DO NOTHING</text>
  <text x="788" y="470" text-anchor="middle" fill="#047857" font-size="11.5" font-weight="700">→ Tuyệt đối KHÔNG DELETE/TRUNCATE • Không thể lệch mã hay deadlock</text>

  <!-- Zone 3: CDC Exclusive -->
  <rect x="524" y="504" width="528" height="202" rx="10" fill="#ECFDF5" stroke="#34D399" stroke-width="1.6"/>
  <text x="788" y="530" text-anchor="middle" fill="#065F46" font-size="13.5" font-weight="800">VÙNG ĐỘC QUYỀN GHI CỦA CDC CONSUMER (SINGLE-WRITER B)</text>
  <rect x="544" y="546" width="236" height="140" rx="8" fill="#FFFFFF" stroke="#A7F3D0"/>
  <text x="662" y="572" text-anchor="middle" fill="#0F766E" font-size="12.5" font-weight="800">Chiều Vận hành Ẩn danh</text>
  <text x="662" y="598" text-anchor="middle" fill="#334155" font-size="11.5">dim_patient (PK: patient_id)</text>
  <text x="662" y="618" text-anchor="middle" fill="#B91C1C" font-size="11" font-weight="700">Đã cắt full_name &amp; citizen_hash</text>
  <text x="662" y="644" text-anchor="middle" fill="#334155" font-size="11.5">dim_vaccination_center</text>
  <text x="662" y="664" text-anchor="middle" fill="#475569" font-size="11">(PK: center_id)</text>

  <rect x="796" y="546" width="236" height="140" rx="8" fill="#FFFFFF" stroke="#A7F3D0"/>
  <text x="914" y="572" text-anchor="middle" fill="#0F766E" font-size="12.5" font-weight="800">Sự kiện Realtime &amp; Cảnh báo</text>
  <text x="914" y="600" text-anchor="middle" fill="#334155" font-size="11.5">fact_vaccination</text>
  <text x="914" y="620" text-anchor="middle" fill="#475569" font-size="11">(PK: record_id, FK: patient_id)</text>
  <text x="914" y="648" text-anchor="middle" fill="#B91C1C" font-size="11.5" font-weight="700">fact_realtime_anomalies</text>
  <text x="914" y="668" text-anchor="middle" fill="#475569" font-size="11">(Ổ dịch cửa sổ 300s, Z-Score)</text>

  <!-- RIGHT: READERS (MVCC) -->
  <rect x="1166" y="114" width="326" height="616" rx="12" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5" filter="url(#sh2)"/>
  <rect x="1166" y="114" width="326" height="44" rx="12" fill="#0F766E"/>
  <rect x="1166" y="144" width="326" height="14" fill="#0F766E"/>
  <text x="1329" y="142" text-anchor="middle" fill="#FFFFFF" font-size="14" font-weight="800">LUỒNG ĐỌC (READ-ONLY MVCC)</text>

  <rect x="1188" y="190" width="282" height="130" rx="10" fill="#EFF6FF" stroke="#60A5FA" stroke-width="1.5"/>
  <text x="1329" y="220" text-anchor="middle" fill="#1E3A8A" font-size="14" font-weight="800">Apache Superset (:8089)</text>
  <text x="1329" y="246" text-anchor="middle" fill="#334155" font-size="12">Truy vấn 17 Views dwh.vw_*</text>
  <text x="1329" y="270" text-anchor="middle" fill="#1D4ED8" font-size="11.5" font-weight="700">4 Dashboards • 28 Biểu đồ</text>
  <text x="1329" y="296" text-anchor="middle" fill="#475569" font-size="11">Không bao giờ thấy bảng trống 0 dòng</text>

  <rect x="1188" y="356" width="282" height="130" rx="10" fill="#F0FDFA" stroke="#2DD4BF" stroke-width="1.5"/>
  <text x="1329" y="386" text-anchor="middle" fill="#0F766E" font-size="14" font-weight="800">Streamlit AI Portal (:8501)</text>
  <text x="1329" y="412" text-anchor="middle" fill="#334155" font-size="12">SELECT trực tiếp + Cache 20s</text>
  <text x="1329" y="436" text-anchor="middle" fill="#047857" font-size="11.5" font-weight="700">Banner Kafka + 4 Tab AI</text>
  <text x="1329" y="462" text-anchor="middle" fill="#475569" font-size="11">Đọc song song khi CDC đang ghi</text>

  <rect x="1188" y="522" width="282" height="176" rx="10" fill="#F8FAFC" stroke="#94A3B8" stroke-width="1.5"/>
  <text x="1329" y="552" text-anchor="middle" fill="#0F172A" font-size="13.5" font-weight="800">Bảo chứng PostgreSQL MVCC</text>
  <text x="1206" y="582" fill="#334155" font-size="11.8">✓ Đọc không chặn Ghi</text>
  <text x="1206" y="608" fill="#334155" font-size="11.8">✓ Ghi không chặn Đọc</text>
  <text x="1206" y="634" fill="#334155" font-size="11.8">✓ Snapshot nhất quán (READ</text>
  <text x="1220" y="654" fill="#334155" font-size="11.8">COMMITTED) cho tới mili-giây</text>
  <text x="1220" y="674" fill="#1E3A8A" font-size="11.8" font-weight="700">conn.commit() hoàn tất</text>

  <!-- ARROWS -->
  <!-- Airflow -> Zone 1 -->
  <path d="M 408 240 L 520 240" fill="none" stroke="#1D4ED8" stroke-width="2.8" marker-end="url(#a-blue)"/>
  <!-- Airflow -> dim_date -->
  <path d="M 408 320 L 454 320 L 454 415 L 520 415" fill="none" stroke="#D97706" stroke-width="2.2" stroke-dasharray="5,4" marker-end="url(#a-amber)"/>
  <!-- CDC -> dim_date -->
  <path d="M 408 500 L 454 500 L 454 448 L 520 448" fill="none" stroke="#D97706" stroke-width="2.2" stroke-dasharray="5,4" marker-end="url(#a-amber)"/>
  <!-- CDC -> Zone 3 -->
  <path d="M 408 600 L 520 600" fill="none" stroke="#0F766E" stroke-width="2.8" marker-end="url(#a-teal)"/>

  <!-- DWH -> Readers -->
  <path d="M 1078 255 L 1184 255" fill="none" stroke="#1D4ED8" stroke-width="2.6" marker-end="url(#a-blue)"/>
  <path d="M 1078 421 L 1184 421" fill="none" stroke="#0F766E" stroke-width="2.6" marker-end="url(#a-teal)"/>
  <text x="1126" y="244" text-anchor="middle" fill="#1D4ED8" font-size="11" font-weight="700">SELECT</text>
  <text x="1126" y="410" text-anchor="middle" fill="#0F766E" font-size="11" font-weight="700">SELECT</text>
</svg>
"""
    return svg, W, H


def build_diagram_3_docker() -> tuple[str, int, int]:
    """Sơ đồ 3: Hạ tầng Triển khai Docker Compose (11 Containers, Cổng, Mạng & 7 Volumes)."""
    W, H = 1540, 820
    svg = f"""
<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <filter id="sh3" x="-4%" y="-4%" width="108%" height="112%">
      <feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#0F172A" flood-opacity="0.08"/>
    </filter>
  </defs>

  <rect width="{W}" height="{H}" fill="#F8FAFC"/>

  <!-- Header -->
  <rect x="28" y="20" width="1484" height="68" rx="12" fill="#0F172A" filter="url(#sh3)"/>
  <text x="770" y="50" text-anchor="middle" fill="#FFFFFF" font-size="21" font-weight="800">
    SƠ ĐỒ TRIỂN KHAI HẠ TẦNG DOCKER COMPOSE (11 CONTAINERS + 2 INIT JOBS)
  </text>
  <text x="770" y="73" text-anchor="middle" fill="#94A3B8" font-size="13">
    Mạng nội bộ Bridge: health_data_network  •  Tối ưu cho Windows Docker Desktop (WSL2)  •  7 Persistent Volumes
  </text>

  <!-- Outer Docker Network Frame -->
  <rect x="28" y="106" width="1484" height="584" rx="14" fill="#FFFFFF" stroke="#3B82F6" stroke-width="2" stroke-dasharray="10,6" filter="url(#sh3)"/>
  <rect x="48" y="94" width="330" height="26" rx="6" fill="#1E3A8A"/>
  <text x="213" y="112" text-anchor="middle" fill="#FFFFFF" font-size="12.5" font-weight="800">Docker Network: health_data_network</text>

  <!-- ROW 1: DATA STORES (3 containers) -->
  <text x="54" y="150" fill="#1E3A8A" font-size="13.5" font-weight="800">A. TẦNG LƯU TRỮ &amp; CSDL (3 CONTAINERS + 1 MIGRATION JOB)</text>

  <!-- mysql-oltp -->
  <rect x="54" y="164" width="340" height="122" rx="10" fill="#ECFDF5" stroke="#10B981" stroke-width="1.8"/>
  <text x="224" y="190" text-anchor="middle" fill="#065F46" font-size="14.5" font-weight="800">1. mysql-oltp</text>
  <text x="224" y="210" text-anchor="middle" fill="#334155" font-size="12">Image: mysql:8.0</text>
  <text x="224" y="232" text-anchor="middle" fill="#047857" font-size="12" font-weight="700">Host :3307 → Container :3306</text>
  <text x="224" y="254" text-anchor="middle" fill="#475569" font-size="11.2">Binlog ROW • Vol: mysql_oltp_data</text>
  <text x="224" y="274" text-anchor="middle" fill="#64748B" font-size="10.8">Init: scripts/sql/init-oltp.sql</text>

  <!-- minio -->
  <rect x="422" y="164" width="340" height="122" rx="10" fill="#FFFBEB" stroke="#F59E0B" stroke-width="1.8"/>
  <text x="592" y="190" text-anchor="middle" fill="#B45309" font-size="14.5" font-weight="800">2. minio (Data Lake S3)</text>
  <text x="592" y="210" text-anchor="middle" fill="#334155" font-size="12">Image: elestio/minio:latest</text>
  <text x="592" y="232" text-anchor="middle" fill="#D97706" font-size="12" font-weight="700">API :9000 • Web Console :9001</text>
  <text x="592" y="254" text-anchor="middle" fill="#475569" font-size="11.2">Bucket: covid19-landing-zone</text>
  <text x="592" y="274" text-anchor="middle" fill="#64748B" font-size="10.8">Vol: minio_data</text>

  <!-- postgres-dwh -->
  <rect x="790" y="164" width="380" height="122" rx="10" fill="#EEF2FF" stroke="#4F46E5" stroke-width="2"/>
  <text x="980" y="190" text-anchor="middle" fill="#312E81" font-size="14.5" font-weight="800">3. postgres-dwh (Snowflake DWH)</text>
  <text x="980" y="210" text-anchor="middle" fill="#334155" font-size="12">Image: postgres:15-alpine</text>
  <text x="980" y="232" text-anchor="middle" fill="#4338CA" font-size="12" font-weight="700">Host :5433 → Container :5432</text>
  <text x="980" y="254" text-anchor="middle" fill="#475569" font-size="11.2">Vol: postgres_dwh_data • 17 Views</text>
  <text x="980" y="274" text-anchor="middle" fill="#64748B" font-size="10.8">Chứa cả Airflow Metadata + health_dwh</text>

  <!-- dwh-migrate -->
  <rect x="1196" y="164" width="290" height="122" rx="10" fill="#F1F5F9" stroke="#94A3B8" stroke-width="1.5" stroke-dasharray="5,4"/>
  <text x="1341" y="192" text-anchor="middle" fill="#334155" font-size="13.5" font-weight="800">Init Job: dwh-migrate</text>
  <text x="1341" y="216" text-anchor="middle" fill="#475569" font-size="11.5">postgres:15-alpine (One-shot)</text>
  <text x="1341" y="240" text-anchor="middle" fill="#1E3A8A" font-size="11.5" font-weight="700">Chạy scripts/sql/upgrade-dwh.sql</text>
  <text x="1341" y="264" text-anchor="middle" fill="#64748B" font-size="11">Cập nhật idempotent mọi bảng/view</text>

  <!-- ROW 2: STREAMING CDC CLUSTER (4 containers) -->
  <text x="54" y="324" fill="#0F766E" font-size="13.5" font-weight="800">B. CỤM STREAMING CDC THỜI GIAN THỰC (4 CONTAINERS)</text>

  <!-- zookeeper -->
  <rect x="54" y="338" width="335" height="116" rx="10" fill="#F0FDFA" stroke="#2DD4BF" stroke-width="1.6"/>
  <text x="221" y="364" text-anchor="middle" fill="#115E59" font-size="14" font-weight="800">4. zookeeper</text>
  <text x="221" y="386" text-anchor="middle" fill="#334155" font-size="11.8">quay.io/debezium/zookeeper:2.5</text>
  <text x="221" y="408" text-anchor="middle" fill="#0F766E" font-size="11.8" font-weight="700">Port :2181 (Cluster Coord)</text>
  <text x="221" y="432" text-anchor="middle" fill="#64748B" font-size="10.8">Vol: zookeeper_data, zookeeper_txns</text>

  <!-- kafka -->
  <rect x="415" y="338" width="335" height="116" rx="10" fill="#F0FDFA" stroke="#2DD4BF" stroke-width="1.6"/>
  <text x="582" y="364" text-anchor="middle" fill="#115E59" font-size="14" font-weight="800">5. kafka (Message Broker)</text>
  <text x="582" y="386" text-anchor="middle" fill="#334155" font-size="11.8">quay.io/debezium/kafka:2.5</text>
  <text x="582" y="408" text-anchor="middle" fill="#0F766E" font-size="11.8" font-weight="700">Port :9092 (PLAINTEXT)</text>
  <text x="582" y="432" text-anchor="middle" fill="#64748B" font-size="10.8">Vol: kafka_data • 3 CDC Topics</text>

  <!-- debezium -->
  <rect x="776" y="338" width="335" height="116" rx="10" fill="#F0FDFA" stroke="#2DD4BF" stroke-width="1.6"/>
  <text x="943" y="364" text-anchor="middle" fill="#115E59" font-size="14" font-weight="800">6. debezium (Kafka Connect)</text>
  <text x="943" y="386" text-anchor="middle" fill="#334155" font-size="11.8">quay.io/debezium/connect:2.5</text>
  <text x="943" y="408" text-anchor="middle" fill="#0F766E" font-size="11.8" font-weight="700">REST API :8083</text>
  <text x="943" y="432" text-anchor="middle" fill="#64748B" font-size="10.8">Connector: vaccination-oltp-connector-v2</text>

  <!-- cdc-consumer -->
  <rect x="1137" y="338" width="349" height="116" rx="10" fill="#CCFBF1" stroke="#0D9488" stroke-width="1.8"/>
  <text x="1311" y="364" text-anchor="middle" fill="#134E4A" font-size="14" font-weight="800">7. cdc-consumer (Custom Python)</text>
  <text x="1311" y="386" text-anchor="middle" fill="#334155" font-size="11.8">Build: ./cdc/Dockerfile (consumer.py)</text>
  <text x="1311" y="408" text-anchor="middle" fill="#0F766E" font-size="11.8" font-weight="700">Ẩn danh PII + Placeholder + UPSERT</text>
  <text x="1311" y="432" text-anchor="middle" fill="#B91C1C" font-size="11.2" font-weight="700">StreamingOutbreakDetector (300s)</text>

  <!-- ROW 3: ORCHESTRATION, BI & AI PORTAL (4 containers + 1 init) -->
  <text x="54" y="492" fill="#5B21B6" font-size="13.5" font-weight="800">C. ĐIỀU PHỐI BATCH ETL, BI DASHBOARD &amp; CỔNG AI (4 CONTAINERS + 1 INIT JOB)</text>

  <!-- airflow-webserver + scheduler -->
  <rect x="54" y="506" width="440" height="152" rx="10" fill="#F5F3FF" stroke="#8B5CF6" stroke-width="1.8"/>
  <text x="274" y="532" text-anchor="middle" fill="#5B21B6" font-size="14.5" font-weight="800">8. airflow-webserver  &amp;  9. airflow-scheduler</text>
  <text x="274" y="554" text-anchor="middle" fill="#334155" font-size="12">Image: apache/airflow:2.9.3-python3.11 (LocalExecutor)</text>
  <text x="274" y="576" text-anchor="middle" fill="#6D28D9" font-size="12" font-weight="700">Web UI: Host :8081 → Container :8080 (admin/admin)</text>
  <text x="274" y="598" text-anchor="middle" fill="#475569" font-size="11.2">Mount: ./airflow/dags, ./airflow/logs, ./data (Ghi model .pkl)</text>
  <rect x="84" y="612" width="380" height="32" rx="6" fill="#EDE9FE"/>
  <text x="274" y="633" text-anchor="middle" fill="#5B21B6" font-size="11.2" font-weight="700">+ Init Job: airflow-init (Migrate DB, tạo user &amp; MinIO bucket)</text>

  <!-- superset -->
  <rect x="522" y="506" width="470" height="152" rx="10" fill="#EFF6FF" stroke="#2563EB" stroke-width="1.8"/>
  <text x="757" y="532" text-anchor="middle" fill="#1E3A8A" font-size="14.5" font-weight="800">10. superset (Apache Superset BI)</text>
  <text x="757" y="554" text-anchor="middle" fill="#334155" font-size="12">Image: apache/superset:3.1.1</text>
  <text x="757" y="576" text-anchor="middle" fill="#1D4ED8" font-size="12" font-weight="700">Web UI: Host :8089 → Container :8088 (admin/admin)</text>
  <text x="757" y="598" text-anchor="middle" fill="#475569" font-size="11.2">Vol: superset_home • Mount: superset_config.py</text>
  <rect x="548" y="612" width="418" height="32" rx="6" fill="#DBEAFE"/>
  <text x="757" y="633" text-anchor="middle" fill="#1E40AF" font-size="11.2" font-weight="700">4 Cụm Dashboard • 17 Datasets • 28 Biểu đồ (Auto REST API)</text>

  <!-- ai-portal -->
  <rect x="1020" y="506" width="466" height="152" rx="10" fill="#ECFDF5" stroke="#0F766E" stroke-width="2"/>
  <text x="1253" y="532" text-anchor="middle" fill="#0F766E" font-size="14.5" font-weight="800">11. ai-portal (Streamlit Interactive AI)</text>
  <text x="1253" y="554" text-anchor="middle" fill="#334155" font-size="12">Build: ./portal/Dockerfile (Python 3.11 + XGBoost + Plotly)</text>
  <text x="1253" y="576" text-anchor="middle" fill="#047857" font-size="12" font-weight="700">Web App: Host :8501 → Container :8501</text>
  <text x="1253" y="598" text-anchor="middle" fill="#475569" font-size="11.2">Mount: ./data:/app/data:ro (Đọc early_warning_model.pkl)</text>
  <rect x="1046" y="612" width="414" height="32" rx="6" fill="#D1FAE5"/>
  <text x="1253" y="633" text-anchor="middle" fill="#065F46" font-size="11.2" font-weight="700">4 Tab AI Động (What-If, Apriori, Markov Pᵏ, Kafka Alerts)</text>

  <!-- BOTTOM: PERSISTENT VOLUMES STRIP -->
  <rect x="28" y="712" width="1484" height="84" rx="12" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5" filter="url(#sh3)"/>
  <text x="770" y="738" text-anchor="middle" fill="#0F172A" font-size="13.5" font-weight="800">
    7 DOCKER PERSISTENT VOLUMES &amp; BIND MOUNTS CHIA SẺ TRÊN WINDOWS HOST
  </text>
  <rect x="52" y="752" width="194" height="30" rx="6" fill="#ECFDF5" stroke="#6EE7B7"/>
  <text x="149" y="772" text-anchor="middle" fill="#065F46" font-size="11.2" font-weight="700">mysql_oltp_data</text>

  <rect x="260" y="752" width="194" height="30" rx="6" fill="#EEF2FF" stroke="#A5B4FC"/>
  <text x="357" y="772" text-anchor="middle" fill="#312E81" font-size="11.2" font-weight="700">postgres_dwh_data</text>

  <rect x="468" y="752" width="166" height="30" rx="6" fill="#FFFBEB" stroke="#FCD34D"/>
  <text x="551" y="772" text-anchor="middle" fill="#B45309" font-size="11.2" font-weight="700">minio_data</text>

  <rect x="648" y="752" width="214" height="30" rx="6" fill="#F0FDFA" stroke="#5EEAD4"/>
  <text x="755" y="772" text-anchor="middle" fill="#115E59" font-size="11.2" font-weight="700">kafka_data + zookeeper_*</text>

  <rect x="876" y="752" width="194" height="30" rx="6" fill="#EFF6FF" stroke="#93C5FD"/>
  <text x="973" y="772" text-anchor="middle" fill="#1E3A8A" font-size="11.2" font-weight="700">superset_home</text>

  <rect x="1084" y="752" width="404" height="30" rx="6" fill="#FEF3C7" stroke="#F59E0B"/>
  <text x="1286" y="772" text-anchor="middle" fill="#92400E" font-size="11.2" font-weight="700">Host Bind: ./data/models/early_warning_model.pkl (Airflow ↔ AI Portal)</text>
</svg>
"""
    return svg, W, H


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    diagrams = [
        ("01_kien_truc_tong_the_he_thong.png", build_diagram_1_overall),
        ("02_luong_du_lieu_va_chong_xung_dot.png", build_diagram_2_concurrency),
        ("03_ha_tang_docker_11_containers.png", build_diagram_3_docker),
    ]

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=["--no-sandbox", "--disable-dev-shm-usage", "--font-render-hinting=none"],
        )
        for filename, builder in diagrams:
            svg_code, width, height = builder()
            context = browser.new_context(
                viewport={"width": width, "height": height},
                device_scale_factor=2,
                locale="vi-VN",
            )
            page = context.new_page()
            html = wrap_svg_html(svg_code, width, height)
            page.set_content(html, wait_until="load")
            out_path = OUT_DIR / filename
            page.screenshot(path=str(out_path), type="png")
            context.close()
            print(f"[+] Đã xuất sơ đồ Retina: {out_path} ({out_path.stat().st_size:,} bytes)")
        browser.close()


if __name__ == "__main__":
    main()
