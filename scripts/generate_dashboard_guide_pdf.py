# -*- coding: utf-8 -*-
"""
Chụp ảnh trực tiếp độ phân giải cao (2x Retina) toàn bộ:
  - 4 Cụm Dashboard Tiếng Việt trên Apache Superset (28 biểu đồ)
  - 4 Phân hệ (Tabs) trên Cổng Tương tác AI & Giám sát Dịch tễ COVID-19 (Streamlit Portal)
và kết xuất thành tài liệu PDF giới thiệu trực quan chuyên nghiệp:
  baocao/GIOI_THIEU_DASHBOARD_VA_AI_PORTAL.pdf
"""

import base64
import os
import sys
import time
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

REPO_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PDF = REPO_ROOT / "baocao" / "GIOI_THIEU_DASHBOARD_VA_AI_PORTAL.pdf"
SCREENSHOT_DIR = Path(os.getenv("SCREENSHOT_TMP_DIR", "/tmp/dashboard_guide_shots"))

SUPERSET_BASE = os.getenv("SUPERSET_INTERNAL_URL", "http://superset:8088").rstrip("/")
PORTAL_BASE = os.getenv("PORTAL_INTERNAL_URL", "http://ai-portal:8501").rstrip("/")
SUPERSET_USER = os.getenv("SUPERSET_ADMIN_USER", "admin")
SUPERSET_PASS = os.getenv("SUPERSET_ADMIN_PASSWORD", "admin")


def img_to_data_uri(path: Path) -> str:
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def login_superset(page: Page) -> None:
    print(f"[1/4] Đăng nhập Apache Superset tại {SUPERSET_BASE}/login/ ...")
    page.goto(f"{SUPERSET_BASE}/login/", wait_until="domcontentloaded", timeout=60000)
    page.wait_for_selector('input[name="username"]', timeout=30000)
    page.fill('input[name="username"]', SUPERSET_USER)
    page.fill('input[name="password"]', SUPERSET_PASS)
    with page.expect_navigation(wait_until="domcontentloaded", timeout=60000):
        page.click('input[type="submit"], button[type="submit"]')
    time.sleep(1.5)
    print("      -> Đăng nhập Superset thành công.")


def wait_and_prepare_superset_dashboard(page: Page, slug: str) -> list[dict]:
    url = f"{SUPERSET_BASE}/superset/dashboard/{slug}/?standalone=1"
    print(f"      -> Đang mở Dashboard '{slug}' ({url}) ...")
    # Đặt chiều cao viewport 2800px để toàn bộ 100% hàng biểu đồ nằm trọn trong khung nhìn cùng lúc,
    # ngăn Superset LazyLoad ẩn/gỡ các biểu đồ ở Phần 3 phía dưới!
    page.set_viewport_size({"width": 1660, "height": 2800})
    page.goto(url, wait_until="domcontentloaded", timeout=90000)
    page.wait_for_selector(".dashboard-grid, .grid-container, [data-test='grid-container']", timeout=60000)

    # Ẩn các thanh thông báo nổi / nút thừa và mở khóa chiều cao khung cuộn để chụp trọn vẹn mọi hàng biểu đồ
    page.add_style_tag(
        content="""
        .ant-alert, .toast-presenter, [data-test="filter-bar__expand-button"],
        .filter-Status, .dashboard-header .button-container {
            display: none !important;
        }
        html, body, #app, .dashboard, .dashboard-content {
            height: auto !important;
            max-height: none !important;
            overflow: visible !important;
            background: #F8FAFC !important;
        }
        """
    )
    time.sleep(1.5)

    # Cuộn tuần tự từ trên xuống dưới để kích hoạt IntersectionObserver cho mọi biểu đồ
    total_h = page.evaluate("() => Math.max(document.body.scrollHeight, document.documentElement.scrollHeight)")
    y = 0
    while y <= total_h + 600:
        page.evaluate(f"window.scrollTo(0, {y})")
        time.sleep(0.65)
        total_h = page.evaluate("() => Math.max(document.body.scrollHeight, document.documentElement.scrollHeight)")
        y += 550

    page.evaluate("window.scrollTo(0, 0)")
    time.sleep(1.0)

    # Đợi cho tới khi toàn bộ biểu đồ tải xong dữ liệu (không còn spinner loading)
    deadline = time.time() + 55
    while time.time() < deadline:
        pending = page.evaluate(
            """
            () => {
                const spinners = document.querySelectorAll(
                    '.dashboard .loading, .dashboard img[alt*="Loading"], .dashboard .ant-spin-spinning, .dashboard .ant-skeleton'
                );
                let visibleSpinners = 0;
                spinners.forEach(el => {
                    const r = el.getBoundingClientRect();
                    if (r.width > 0 && r.height > 0) visibleSpinners++;
                });
                return visibleSpinners;
            }
            """
        )
        if pending == 0:
            break
        time.sleep(0.8)

    # Cuộn thêm 1 lượt chậm để chắc chắn ECharts / SVG hoàn tất hiệu ứng vẽ
    total_h = page.evaluate("() => Math.max(document.body.scrollHeight, document.documentElement.scrollHeight)")
    for pos in range(0, int(total_h) + 400, 700):
        page.evaluate(f"window.scrollTo(0, {pos})")
        time.sleep(0.35)
    page.evaluate("window.scrollTo(0, 0)")
    time.sleep(2.2)

    # Đo tọa độ Y chính xác của Header và từng hàng (.dragdroppable-row) trong lưới
    layout_info = page.evaluate(
        """
        () => {
            const hdr = document.querySelector('.header-with-actions') || document.querySelector('[data-test="dashboard-header-container"]');
            const grid = document.querySelector('[data-test="grid-content"]') || document.querySelector('.grid-content');
            const rows = Array.from(document.querySelectorAll('.grid-content > .dragdroppable-row, [data-test="grid-content"] > .dragdroppable-row'));
            const rowList = (rows.length ? rows : Array.from(document.querySelectorAll('.dragdroppable-row'))).map((el, idx) => {
                const r = el.getBoundingClientRect();
                return {
                    index: idx,
                    top: Math.max(0, Math.round(r.top + window.scrollY)),
                    bottom: Math.round(r.bottom + window.scrollY),
                    left: Math.max(0, Math.round(r.left + window.scrollX)),
                    right: Math.round(r.right + window.scrollX),
                    text: (el.innerText || '').slice(0, 80)
                };
            });
            let hdrBox = null;
            if (hdr) {
                const hr = hdr.getBoundingClientRect();
                hdrBox = {
                    top: Math.max(0, Math.round(hr.top + window.scrollY)),
                    bottom: Math.round(hr.bottom + window.scrollY)
                };
            }
            return {
                docWidth: document.documentElement.clientWidth,
                docHeight: Math.max(document.body.scrollHeight, document.documentElement.scrollHeight),
                header: hdrBox,
                rows: rowList
            };
        }
        """
    )
    return layout_info


def clip_rows_screenshot(page: Page, layout_info: dict, start_row: int, end_row: int, out_path: Path, include_header: bool = False) -> Path:
    rows = layout_info["rows"]
    doc_w = layout_info["docWidth"]
    doc_h = layout_info["docHeight"]

    if not rows:
        page.screenshot(path=str(out_path), full_page=True)
        return out_path

    s_idx = max(0, min(start_row, len(rows) - 1))
    e_idx = max(s_idx, min(end_row, len(rows) - 1))

    y_top = rows[s_idx]["top"] - 10
    if include_header and layout_info.get("header"):
        y_top = max(0, layout_info["header"]["top"] - 6)
    elif include_header:
        y_top = 0

    y_bottom = min(doc_h, rows[e_idx]["bottom"] + 14)
    x_left = max(0, min(r["left"] for r in rows[s_idx : e_idx + 1]) - 14)
    x_right = min(doc_w, max(r["right"] for r in rows[s_idx : e_idx + 1]) + 14)
    if x_right - x_left < 1000:
        x_left, x_right = 0, doc_w

    clip = {
        "x": float(max(0, x_left)),
        "y": float(max(0, y_top)),
        "width": float(max(400, x_right - x_left)),
        "height": float(max(200, y_bottom - max(0, y_top))),
    }
    page.screenshot(path=str(out_path), full_page=True, clip=clip)
    print(f"         [+] Đã chụp {out_path.name} (y={int(clip['y'])}..{int(clip['y']+clip['height'])}, {out_path.stat().st_size // 1024} KB)")
    return out_path


def capture_all_superset_dashboards(page: Page) -> dict[str, Path]:
    print("[2/4] Chụp ảnh độ phân giải cao 4 Cụm Dashboard trên Apache Superset ...")
    shots = {}

    # Dashboard 1: 3 hàng (ROW-0..2) -> 1 ảnh trọn vẹn
    info1 = wait_and_prepare_superset_dashboard(page, "covid19-kmeans-clusters")
    shots["d1_full"] = clip_rows_screenshot(page, info1, 0, len(info1["rows"]) - 1, SCREENSHOT_DIR / "d1_full.png", include_header=True)

    # Dashboard 2: 7 hàng (ROW-0..6) -> 2 ảnh sắc nét: Phần 1+2 (0..4) và Phần 3 Markov (5..6)
    info2 = wait_and_prepare_superset_dashboard(page, "covid19-kmeans-mining")
    n2 = len(info2["rows"])
    split2 = min(4, n2 - 1)
    shots["d2_part12"] = clip_rows_screenshot(page, info2, 0, split2, SCREENSHOT_DIR / "d2_part12.png", include_header=True)
    shots["d2_part3"] = clip_rows_screenshot(page, info2, min(5, n2 - 1), n2 - 1, SCREENSHOT_DIR / "d2_part3.png", include_header=False)

    # Dashboard 3: 7 hàng (ROW-0..6) -> 2 ảnh sắc nét: Phần 1+2 biểu đồ (0..3) và Bảng QG TreeSHAP + Phần 3 Isolation Forest (4..6)
    info3 = wait_and_prepare_superset_dashboard(page, "covid19-early-warning")
    n3 = len(info3["rows"])
    split3 = min(3, n3 - 1)
    shots["d3_part12"] = clip_rows_screenshot(page, info3, 0, split3, SCREENSHOT_DIR / "d3_part12.png", include_header=True)
    shots["d3_part3"] = clip_rows_screenshot(page, info3, min(4, n3 - 1), n3 - 1, SCREENSHOT_DIR / "d3_part3.png", include_header=False)

    # Dashboard 4: 8 hàng (ROW-0..7) -> 2 ảnh sắc nét: Phần 1 CDC Nhân khẩu học/Tiêm chủng (0..3) và Phần 2 Apriori + Phần 3 Ổ dịch Kafka (4..7)
    info4 = wait_and_prepare_superset_dashboard(page, "covid19-cdc-patients-vaccination")
    n4 = len(info4["rows"])
    split4 = min(3, n4 - 1)
    shots["d4_part1"] = clip_rows_screenshot(page, info4, 0, split4, SCREENSHOT_DIR / "d4_part1.png", include_header=True)
    shots["d4_part23"] = clip_rows_screenshot(page, info4, min(4, n4 - 1), n4 - 1, SCREENSHOT_DIR / "d4_part23.png", include_header=False)

    return shots


def capture_streamlit_portal(page: Page) -> dict[str, Path]:
    print(f"[3/4] Chụp ảnh độ phân giải cao 4 Tab Cổng Tương tác AI Streamlit tại {PORTAL_BASE} ...")
    shots = {}
    page.set_viewport_size({"width": 1760, "height": 2200})
    page.goto(PORTAL_BASE, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_selector('[role="tab"]', timeout=45000)
    time.sleep(3.5)

    # Ẩn thanh công cụ Deploy mặc định ở góc phải trên của Streamlit và mở khóa chiều cao cuộn nội bộ
    page.add_style_tag(
        content="""
        header[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"], footer {
            display: none !important;
        }
        html, body, [data-testid="stApp"], [data-testid="stAppViewContainer"],
        section[data-testid="stMain"], .main {
            height: auto !important;
            min-height: 0 !important;
            max-height: none !important;
            overflow: visible !important;
        }
        .block-container {
            padding-top: 1.0rem !important;
            padding-bottom: 1.2rem !important;
        }
        """
    )
    time.sleep(1.0)

    for idx, key in enumerate(("ai_tab1", "ai_tab2", "ai_tab3", "ai_tab4")):
        tabs = page.locator('[role="tab"]')
        tabs.nth(idx).click()
        time.sleep(1.2)

        # Đợi Streamlit xử lý xong (không còn widget trạng thái Running...)
        deadline = time.time() + 25
        while time.time() < deadline:
            running = page.locator('[data-testid="stStatusWidget"]').count()
            if running == 0:
                break
            time.sleep(0.5)

        # Ở các Tab 2, 3, 4 đóng bớt sidebar (nếu đang mở) ở lần chuyển đầu tiên để khung biểu đồ & bảng rộng tối đa,
        # riêng Tab 1 giữ nguyên sidebar để giới thiệu thanh Điều khiển nhanh & Liên kết hệ thống!
        if idx == 1:
            collapse_btn = page.locator('[data-testid="stSidebarCollapseButton"] button, [data-testid="collapsedControl"] button')
            try:
                if page.locator('[data-testid="stSidebar"][aria-expanded="true"]').count() > 0:
                    sb_btn = page.locator('[data-testid="stSidebar"] button[kind="header"], [data-testid="stSidebarCollapseButton"] button')
                    if sb_btn.count() > 0:
                        sb_btn.first.click()
                        time.sleep(0.8)
            except Exception:
                pass

        # Cuộn xuống kích hoạt Plotly/DataFrame rồi cuộn về đầu trang
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        time.sleep(1.2)
        page.evaluate("window.scrollTo(0, 0)")
        time.sleep(1.6)

        # Đo chiều cao nội dung thực tế của trang Streamlit để cắt gọn không dính khoảng trắng thừa dưới đáy
        box = page.evaluate(
            """
            () => {
                const mainBlock = document.querySelector('.block-container');
                const docW = document.documentElement.clientWidth;
                if (!mainBlock) {
                    return { x: 0, y: 0, width: docW, height: 1050 };
                }
                const r = mainBlock.getBoundingClientRect();
                const bottom = Math.min(2200, Math.max(760, Math.round(r.bottom + window.scrollY + 18)));
                return { x: 0, y: 0, width: docW, height: bottom };
            }
            """
        )
        out_p = SCREENSHOT_DIR / f"{key}.png"
        page.screenshot(
            path=str(out_p),
            full_page=True,
            clip={
                "x": float(box["x"]),
                "y": float(box["y"]),
                "width": float(box["width"]),
                "height": float(box["height"]),
            },
        )
        shots[key] = out_p
        print(f"      [+] Đã chụp {out_p.name} (height={int(box['height'])}px, {out_p.stat().st_size // 1024} KB)")

    return shots


def build_pdf_html(shots: dict[str, Path]) -> str:
    u = {k: img_to_data_uri(v) for k, v in shots.items()}
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8"/>
<title>Giới thiệu 4 Cụm Dashboard BI & Cổng Tương tác AI Giám sát Dịch tễ COVID-19</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 15mm 13mm 16mm 13mm;
  }}
  * {{
    box-sizing: border-box;
  }}
  body {{
    font-family: "Noto Sans", "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
    color: #0F172A;
    font-size: 10.2pt;
    line-height: 1.48;
    margin: 0;
    padding: 0;
    background: #FFFFFF;
  }}
  .page-break {{
    page-break-before: always;
    break-before: page;
  }}
  .avoid-break {{
    break-inside: avoid;
    page-break-inside: avoid;
  }}

  /* COVER / HERO PAGE */
  .cover-banner {{
    background: linear-gradient(135deg, #1E3A8A 0%, #0F766E 100%);
    color: #FFFFFF;
    padding: 26px 28px;
    border-radius: 14px;
    margin-bottom: 18px;
  }}
  .cover-org {{
    font-size: 9.5pt;
    font-weight: 700;
    letter-spacing: 0.8px;
    text-transform: uppercase;
    color: #A7F3D0;
    margin-bottom: 8px;
  }}
  .cover-title {{
    font-size: 17.2pt;
    font-weight: 800;
    line-height: 1.3;
    margin: 0 0 10px 0;
  }}
  .cover-sub {{
    font-size: 10.5pt;
    color: #E2E8F0;
    margin: 0;
    line-height: 1.5;
  }}

  .kpi-strip {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    margin-bottom: 16px;
  }}
  .kpi-box {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-top: 4px solid #1E3A8A;
    border-radius: 10px;
    padding: 10px 12px;
    text-align: center;
  }}
  .kpi-box.teal {{
    border-top-color: #0F766E;
  }}
  .kpi-num {{
    font-size: 16pt;
    font-weight: 800;
    color: #1E3A8A;
    line-height: 1.2;
  }}
  .kpi-box.teal .kpi-num {{
    color: #0F766E;
  }}
  .kpi-lbl {{
    font-size: 8.8pt;
    color: #475569;
    margin-top: 3px;
    font-weight: 600;
  }}

  h2.sec-title {{
    font-size: 13.8pt;
    font-weight: 800;
    color: #1E3A8A;
    margin: 0 0 6px 0;
    padding-bottom: 5px;
    border-bottom: 2.5px solid #1E3A8A;
  }}
  h2.sec-title.teal {{
    color: #0F766E;
    border-bottom-color: #0F766E;
  }}
  .meta-bar {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin: 6px 0 10px 0;
  }}
  .badge {{
    display: inline-block;
    background: #EFF6FF;
    color: #1D4ED8;
    border: 1px solid #BFDBFE;
    border-radius: 6px;
    padding: 2px 9px;
    font-size: 8.6pt;
    font-weight: 700;
  }}
  .badge.teal {{
    background: #ECFDF5;
    color: #047857;
    border-color: #A7F3D0;
  }}
  .badge.slate {{
    background: #F1F5F9;
    color: #334155;
    border-color: #CBD5E1;
    font-family: "Liberation Mono", Consolas, monospace;
    font-weight: 600;
  }}

  p.lead {{
    margin: 0 0 10px 0;
    text-align: justify;
    color: #1E293B;
  }}

  .shot-card {{
    background: #FFFFFF;
    border: 1.5px solid #CBD5E1;
    border-radius: 10px;
    padding: 7px;
    margin: 8px 0 10px 0;
    box-shadow: 0 3px 10px rgba(15, 23, 42, 0.06);
  }}
  .shot-card img {{
    width: 100%;
    height: auto;
    display: block;
    border-radius: 6px;
  }}
  .shot-cap {{
    font-size: 8.8pt;
    color: #475569;
    font-style: italic;
    text-align: center;
    margin-top: 6px;
  }}

  .explain-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin-top: 8px;
  }}
  .explain-box {{
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-left: 4px solid #1E3A8A;
    border-radius: 8px;
    padding: 9px 12px;
  }}
  .explain-box.teal {{
    border-left-color: #0F766E;
  }}
  .explain-box h4 {{
    margin: 0 0 4px 0;
    font-size: 9.8pt;
    color: #0F172A;
  }}
  .explain-box ul {{
    margin: 0;
    padding-left: 16px;
  }}
  .explain-box li {{
    margin-bottom: 3px;
    font-size: 9.2pt;
    color: #334155;
    text-align: justify;
  }}

  table.summary-tbl {{
    width: 100%;
    border-collapse: collapse;
    margin: 10px 0 14px 0;
    font-size: 9.1pt;
  }}
  table.summary-tbl th {{
    background: #1E3A8A;
    color: #FFFFFF;
    text-align: left;
    padding: 7px 9px;
    font-weight: 700;
  }}
  table.summary-tbl td {{
    padding: 6.5px 9px;
    border-bottom: 1px solid #CBD5E1;
    vertical-align: top;
  }}
  table.summary-tbl tr:nth-child(even) td {{
    background: #F8FAFC;
  }}

  .callout {{
    background: #EFF6FF;
    border: 1px solid #BFDBFE;
    border-left: 4px solid #1D4ED8;
    border-radius: 8px;
    padding: 9px 12px;
    font-size: 9.3pt;
    color: #1E293B;
    margin-top: 8px;
  }}
  .callout.teal {{
    background: #F0FDFA;
    border-color: #99F6E4;
    border-left-color: #0F766E;
  }}
</style>
</head>
<body>

<!-- ==================== TRANG 1: BÌA & TỔNG QUAN KIẾN TRÚC GIAO DIỆN + DASHBOARD 1 ==================== -->
<div class="cover-banner">
  <div class="cover-org">Học viện Công nghệ Bưu chính Viễn thông (PTIT) • Kho dữ liệu &amp; Khai phá dữ liệu (INT1422)</div>
  <h1 class="cover-title">TÀI LIỆU GIỚI THIỆU HỆ THỐNG TRỰC QUAN HÓA<br/>4 CỤM DASHBOARD BI &amp; CỔNG TƯƠNG TÁC AI GIÁM SÁT DỊCH TỄ COVID-19</h1>
  <p class="cover-sub">
    Minh họa trực quan từ hệ thống vận hành thực tế trên Docker Compose (11 containers): Kết hợp phân tích mô tả – chẩn đoán đa chiều trên
    <strong>Apache Superset (:8089)</strong> và phân tích mô phỏng kịch bản “What-If” thời gian thực trên <strong>Streamlit AI Portal (:8501)</strong>.
  </p>
</div>

<div class="kpi-strip">
  <div class="kpi-box">
    <div class="kpi-num">4 Cụm BI</div>
    <div class="kpi-lbl">Bảng điều khiển Superset</div>
  </div>
  <div class="kpi-box">
    <div class="kpi-num">28 Biểu đồ</div>
    <div class="kpi-lbl">17 DWH Views Việt hóa 100%</div>
  </div>
  <div class="kpi-box teal">
    <div class="kpi-num">4 Tab AI</div>
    <div class="kpi-lbl">Cổng tương tác Streamlit (:8501)</div>
  </div>
  <div class="kpi-box teal">
    <div class="kpi-num">5 Mô hình</div>
    <div class="kpi-lbl">K-Means • Markov • XGB • Apriori • IF</div>
  </div>
</div>

<table class="summary-tbl">
  <thead>
    <tr>
      <th style="width:27%;">Phân hệ Trực quan hóa</th>
      <th style="width:28%;">Đường dẫn truy cập</th>
      <th style="width:13%;">Quy mô</th>
      <th style="width:32%;">Trọng tâm Khai phá Dữ liệu &amp; Nghiệp vụ</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Cụm Dashboard 1</strong><br/>Tổng quan Phân cụm Toàn cầu</td>
      <td><code>/superset/dashboard/covid19-kmeans-clusters/</code></td>
      <td><strong>4 biểu đồ</strong></td>
      <td>Bức tranh vĩ mô 4 nhóm xu hướng dịch tễ K-Means trên 56.477 quan sát tuần – quốc gia.</td>
    </tr>
    <tr>
      <td><strong>Cụm Dashboard 2</strong><br/>Đánh giá K, PCA &amp; Markov</td>
      <td><code>/superset/dashboard/covid19-kmeans-mining/</code></td>
      <td><strong>8 biểu đồ</strong></td>
      <td>Kiểm định K = 2..8 (Elbow, Silhouette), không gian PCA 2D, hồ sơ cụm, Ma trận Markov &amp; Dwell Time.</td>
    </tr>
    <tr>
      <td><strong>Cụm Dashboard 3</strong><br/>Cảnh báo Sớm &amp; Bất thường</td>
      <td><code>/superset/dashboard/covid19-early-warning/</code></td>
      <td><strong>7 biểu đồ</strong></td>
      <td>Dự báo bùng phát trước 2 tuần bằng XGBoost + lý do TreeSHAP &amp; 1.130 tuần dị thường Isolation Forest.</td>
    </tr>
    <tr>
      <td><strong>Cụm Dashboard 4</strong><br/>CDC Ẩn danh, Apriori &amp; Kafka</td>
      <td><code>/superset/dashboard/covid19-cdc-patients-vaccination/</code></td>
      <td><strong>9 biểu đồ</strong></td>
      <td>Đồng bộ bệnh nhân ẩn danh PII, tiêm chủng, Luật kết hợp Apriori &amp; Cảnh báo ổ dịch Kafka (&lt; 3 giây).</td>
    </tr>
    <tr>
      <td><strong>Cổng Tương tác AI</strong><br/>Giám sát Dịch tễ COVID-19</td>
      <td><code>http://localhost:8501</code></td>
      <td><strong>4 Tab động</strong></td>
      <td>Mô phỏng What-If gọi trực tiếp model XGBoost (.pkl) + TreeSHAP, tra cứu Apriori, dự phóng Markov P<sup>k</sup>.</td>
    </tr>
  </tbody>
</table>

<div class="callout">
  <strong>Điểm nhấn kỹ thuật:</strong> Toàn bộ 17 Datasets và 28 Biểu đồ trên Apache Superset được khởi tạo và Việt hóa tự động qua REST API
  (<code>scripts/init_superset_dashboards.py</code>), đảm bảo tính tái lập 100% khi triển khai sang máy mới mà không cần dựng tay trên giao diện.
</div>

<!-- ==================== CỤM DASHBOARD 1 ==================== -->
<div class="page-break"></div>
<h2 class="sec-title">1. Cụm Dashboard 1: Tổng quan Phân cụm Dịch tễ COVID-19 Toàn cầu (4 Nhóm Xu hướng)</h2>
<div class="meta-bar">
  <span class="badge">Apache Superset • Port 8089</span>
  <span class="badge">4 Biểu đồ</span>
  <span class="badge slate">Slug: covid19-kmeans-clusters</span>
  <span class="badge slate">View: dwh.vw_weekly_covid_clusters</span>
</div>
<p class="lead">
  Cụm Dashboard đầu tiên đóng vai trò trang tổng quan điều hành (Executive Summary), tóm lược kết quả phân nhóm không giám sát
  <strong>56.477 quan sát tuần – quốc gia</strong> (giai đoạn 2020–2024 từ nguồn OWID) thành 4 vùng mức độ dịch chuẩn hóa theo quy mô 100.000 dân.
</p>

<div class="shot-card avoid-break">
  <img src="{u['d1_full']}" alt="Cụm Dashboard 1 - Tổng quan Phân cụm K-Means"/>
  <div class="shot-cap">Hình 1. Giao diện thực tế Cụm Dashboard 1 — Tổng quan 4 Nhóm Xu hướng Dịch tễ COVID-19 Toàn cầu.</div>
</div>

<div class="explain-grid avoid-break">
  <div class="explain-box">
    <h4>Cấu trúc 4 Biểu đồ thành phần</h4>
    <ul>
      <li><strong>Biểu đồ Bong bóng (Bubble Chart):</strong> Trục hoành biểu diễn ca mắc TB / 100k dân, trục tung biểu diễn tử vong TB / 100k dân, kích thước bong bóng tỷ lệ với quy mô dân số từng quốc gia.</li>
      <li><strong>Biểu đồ Vòng (Donut Chart):</strong> Cơ cấu tỷ trọng 4 nhóm dịch tễ trên toàn cầu — làm nổi bật trạng thái nền <em>Thấp – ổn định</em> chiếm đa số (62,4%).</li>
      <li><strong>Biểu đồ Cột ghép &amp; Bảng tổng hợp:</strong> Đối sánh trực tiếp ca mắc, tử vong (nhân hệ số 50 để cùng thang quan sát) và tốc độ tăng trưởng ca trung bình của từng cụm.</li>
    </ul>
  </div>
  <div class="explain-box teal">
    <h4>Ý nghĩa Dịch tễ học rút ra</h4>
    <ul>
      <li><strong>Cụm 0 — Thấp – ổn định (62,4%):</strong> Vùng xanh kiểm soát tốt (0,9 ca và 0,02 tử vong / 100k dân).</li>
      <li><strong>Cụm 1 — Trung bình – ổn định (26,4%):</strong> Lây nhiễm cộng đồng mức vừa (~136,4 ca/100k), áp lực tử vong thấp (0,36/100k).</li>
      <li><strong>Cụm 2 — Cao – đang tăng (1,4%):</strong> Bắt chính xác các tuần chớm bùng phát tăng vọt đột biến (+705%/tuần).</li>
      <li><strong>Cụm 3 — Rất cao – ổn định (9,9%):</strong> Đỉnh dịch kéo dài với gánh nặng tử vong rất lớn (4,14 ca tử vong / 100k dân).</li>
    </ul>
  </div>
</div>

<!-- ==================== CỤM DASHBOARD 2 ==================== -->
<div class="page-break"></div>
<h2 class="sec-title">2. Cụm Dashboard 2: Phân tích Chuyên sâu K-Means — Đánh giá K, PCA 2D &amp; Chuỗi Markov</h2>
<div class="meta-bar">
  <span class="badge">Apache Superset • Port 8089</span>
  <span class="badge">8 Biểu đồ (3 Phân khu)</span>
  <span class="badge slate">Slug: covid19-kmeans-mining</span>
  <span class="badge slate">Views: vw_kmeans_evaluation, vw_kmeans_cluster_profile, vw_cluster_transition, vw_cluster_dwell_time</span>
</div>
<p class="lead">
  Nếu Cụm Dashboard 1 trả lời câu hỏi <em>“Thế giới có những nhóm mức dịch nào?”</em> thì Cụm Dashboard 2 đi sâu giải trình cơ sở toán học
  <strong>“Vì sao chọn K = 4?”</strong>, hình thái phân tách cụm trên mặt phẳng giảm chiều <strong>PCA 2D</strong> và quy luật vận động giữa các vùng dịch qua các tuần bằng <strong>Chuỗi Markov</strong>.
</p>

<div class="shot-card avoid-break">
  <img src="{u['d2_part12']}" alt="Cụm Dashboard 2 - Phần 1 và Phần 2"/>
  <div class="shot-cap">Hình 2a. Cụm Dashboard 2 (Phần 1 &amp; Phần 2) — Kiểm định số cụm K = 2..8, Bản đồ PCA 2 chiều, Hồ sơ cụm tự sinh và Diễn biến theo năm.</div>
</div>

<div class="page-break"></div>
<div class="shot-card avoid-break">
  <img src="{u['d2_part3']}" alt="Cụm Dashboard 2 - Phần 3 Chuỗi Markov & Dwell Time"/>
  <div class="shot-cap">Hình 2b. Cụm Dashboard 2 (Phần 3) — Ma trận Xác suất Chuyển dịch Cụm sang tuần kế tiếp (Markov %) &amp; Bảng Thời gian Lưu trú Liên tục (Dwell Time).</div>
</div>

<div class="explain-grid avoid-break">
  <div class="explain-box">
    <h4>Phần 1 &amp; Phần 2: Kiểm định K &amp; Không gian PCA 2D</h4>
    <ul>
      <li><strong>Phương pháp Khuỷu tay (Inertia) &amp; Độ tách cụm:</strong> Thử nghiệm K từ 2 đến 8 cho thấy độ phân tán giảm mạnh đến K = 4–5 (K = 5 đạt đỉnh Silhouette 0,582; K = 4 đạt 0,548 với Davies–Bouldin thấp 0,691 và khớp đúng 4 cấp độ dịch tễ).</li>
      <li><strong>Mặt phẳng PCA 2 chiều:</strong> Chiếu 3 đặc trưng chuẩn hóa (log ca mắc, log tử vong, biến động log) xuống 2 trục trực giao, thể hiện ranh giới tách biệt rõ rệt giữa 4 màu cụm.</li>
      <li><strong>Chuỗi thời gian theo cụm:</strong> Tái hiện rõ các làn sóng Alpha, Delta (2021) và đỉnh Omicron đầu năm 2022.</li>
    </ul>
  </div>
  <div class="explain-box teal">
    <h4>Phần 3: Động học Chuyển cụm Markov &amp; Dwell Time</h4>
    <ul>
      <li><strong>Trạng thái quá độ ngắn (Cụm 2):</strong> Thời gian lưu trú trung bình chỉ <strong>1,02 tuần/đợt</strong> (xác suất giữ cụm 1,95%) — xác nhận đây là pha bùng phát chuyển tiếp cực nhanh.</li>
      <li><strong>Độ bền của vùng khủng hoảng (Cụm 3):</strong> Khi một quốc gia rơi vào vùng Đỏ (<em>Rất cao</em>), đợt dịch kéo dài trung bình <strong>5,65 tuần liên tiếp</strong> (xác suất duy trì cụm 82,30%), giúp ngành y tế dự trù oxy và giường ICU tối thiểu 5–6 tuần.</li>
      <li><strong>Vùng an toàn bền vững (Cụm 0):</strong> Lưu trú trung bình <strong>17,15 tuần/đợt</strong> (giữ cụm 94,77%).</li>
    </ul>
  </div>
</div>

<!-- ==================== CỤM DASHBOARD 3 ==================== -->
<div class="page-break"></div>
<h2 class="sec-title">3. Cụm Dashboard 3: Cảnh báo Sớm Bùng phát (XGBoost + TreeSHAP) &amp; Bất thường (Isolation Forest)</h2>
<div class="meta-bar">
  <span class="badge">Apache Superset • Port 8089</span>
  <span class="badge">7 Biểu đồ (3 Phân khu)</span>
  <span class="badge slate">Slug: covid19-early-warning</span>
  <span class="badge slate">Views: vw_early_warning_latest, vw_early_warning_evaluation, vw_covid_anomalies</span>
</div>
<p class="lead">
  Chuyển từ phân tích hiện trạng sang <strong>dự báo chủ động trước H = 2 tuần</strong> bằng mô hình học có giám sát <strong>XGBoost</strong> (huấn luyện trên 18 đặc trưng nhân quả, chia tập thời gian có khoảng trống chống rò rỉ <em>Purged Time Split</em>), kết hợp giải thích bạch hóa <strong>TreeSHAP</strong> và phát hiện dị thường lịch sử bằng <strong>Isolation Forest</strong>.
</p>

<div class="shot-card avoid-break">
  <img src="{u['d3_part12']}" alt="Cụm Dashboard 3 - Bản đồ cảnh báo sớm và kiểm định mô hình"/>
  <div class="shot-cap">Hình 3a. Cụm Dashboard 3 (Phần 1 &amp; Phần 2) — Bản đồ Thế giới dự báo 2 tuần tới, Phân bố mức cảnh báo, Đối sánh 3 mô hình &amp; Top 10 đặc trưng.</div>
</div>

<div class="page-break"></div>
<div class="shot-card avoid-break">
  <img src="{u['d3_part3']}" alt="Cụm Dashboard 3 - Bảng xếp hạng TreeSHAP và Bất thường Isolation Forest"/>
  <div class="shot-cap">Hình 3b. Cụm Dashboard 3 (Bảng Xếp hạng Quốc gia kèm lý do TreeSHAP &amp; Phần 3 Phát hiện 1.130 tuần bất thường bằng Isolation Forest).</div>
</div>

<div class="explain-grid avoid-break">
  <div class="explain-box">
    <h4>Cảnh báo Sớm XGBoost &amp; Giải thích TreeSHAP</h4>
    <ul>
      <li><strong>Bản đồ Thế giới &amp; Tỷ lệ Cảnh báo:</strong> Tô màu nguy cơ theo xác suất ca mắc tăng ≥ 1,5 lần sau 2 tuần (và ≥ 10 ca/100k dân), chia 3 mức: <em>Nguy cơ cao</em>, <em>Cần theo dõi</em>, <em>Nguy cơ thấp</em>.</li>
      <li><strong>Ưu thế kiểm định độc lập (11.006 mẫu Test):</strong> XGBoost đạt <strong>ROC-AUC = 0,925</strong> và <strong>PR-AUC = 0,270</strong> (gấp gần 4 lần Luật cơ sở 0,070 và vượt xa Hồi quy Logistic 0,165).</li>
      <li><strong>Cột Giải thích TreeSHAP:</strong> Chỉ rõ 3 nguyên nhân hàng đầu đẩy tăng hoặc kéo giảm rủi ro riêng cho từng quốc gia ngay trên bảng xếp hạng.</li>
    </ul>
  </div>
  <div class="explain-box teal">
    <h4>Phát hiện Bất thường Đa chiều Isolation Forest</h4>
    <ul>
      <li>Quét toàn bộ 56.477 quan sát tuần – quốc gia trên 5 chiều đặc trưng để cô lập <strong>1.130 tuần dị thường</strong> (2%).</li>
      <li><strong>Tách bạch 3 nhóm nguyên nhân:</strong> <em>Nhiễu dồn / hiệu chỉnh báo cáo</em> (570 tuần — do xả số liệu cộng dồn sau kỳ nghỉ), <em>Tử vong tăng dị thường</em> (532 tuần) và <em>Đột biến ca mắc cục bộ</em> (28 tuần).</li>
      <li>Bảng chi tiết bên phải liệt kê rõ điểm bất thường (Anomaly Score), Z-score nội quốc gia và câu diễn giải tiếng Việt tự động.</li>
    </ul>
  </div>
</div>

<!-- ==================== CỤM DASHBOARD 4 ==================== -->
<div class="page-break"></div>
<h2 class="sec-title">4. Cụm Dashboard 4: Giám sát Thời gian thực CDC, Luật Kết hợp Apriori &amp; Cảnh báo Ổ dịch Kafka</h2>
<div class="meta-bar">
  <span class="badge">Apache Superset • Port 8089</span>
  <span class="badge">9 Biểu đồ (3 Phân khu)</span>
  <span class="badge slate">Slug: covid19-cdc-patients-vaccination</span>
  <span class="badge slate">Views: vw_dashboard_patients, vw_patient_association_rules, vw_realtime_anomalies</span>
</div>
<p class="lead">
  Cụm Dashboard thứ tư kết nối trực tiếp với luồng dữ liệu vận hành nội bộ thời gian thực (<strong>MySQL OLTP → Debezium Binlog → Apache Kafka → Python Consumer → PostgreSQL DWH</strong>) với cơ chế ẩn danh hóa hoàn toàn thông tin định danh cá nhân (lược bỏ <code>full_name</code> và <code>citizen_hash</code>).
</p>

<div class="shot-card avoid-break">
  <img src="{u['d4_part1']}" alt="Cụm Dashboard 4 - Phần 1 Đồng bộ CDC bệnh nhân và tiêm chủng"/>
  <div class="shot-cap">Hình 4a. Cụm Dashboard 4 (Phần 1) — KPI Thời gian thực, Tình trạng sức khỏe theo nhóm tuổi, Cơ cấu bệnh nền, Lượt tiêm theo vắc-xin &amp; Thống kê Tỉnh / Thành phố.</div>
</div>

<div class="page-break"></div>
<div class="shot-card avoid-break">
  <img src="{u['d4_part23']}" alt="Cụm Dashboard 4 - Phần 2 Luật kết hợp Apriori và Phần 3 Cảnh báo ổ dịch Kafka"/>
  <div class="shot-cap">Hình 4b. Cụm Dashboard 4 (Phần 2 &amp; Phần 3) — Top 10 &amp; Bảng Luật kết hợp Apriori / FP-Growth cùng Bảng Cảnh báo Ổ dịch Thời gian thực trên Kafka CDC.</div>
</div>

<div class="explain-grid avoid-break">
  <div class="explain-box">
    <h4>Phần 1 &amp; Phần 2: Giám sát CDC &amp; Luật kết hợp Apriori</h4>
    <ul>
      <li><strong>Đồng bộ tức thì &lt; 2 giây:</strong> Toàn bộ <strong>1.520 hồ sơ bệnh nhân ẩn danh</strong> và <strong>2.910 mũi tiêm</strong> từ MySQL OLTP tự động đồng bộ qua Debezium/Kafka sang 2 thẻ Big Number KPI và các biểu đồ cơ cấu tuổi, bệnh nền, tỉnh/thành.</li>
      <li><strong>Khai phá Luật kết hợp (Apriori):</strong> Phát hiện các tổ hợp nguy cơ cao vượt trội như <em>[Tiểu đường + Chưa tiêm 0 mũi] ⇒ Dương tính</em> (<strong>Confidence = 82,8%, Lift = 2,96x</strong>) và <em>[Tăng huyết áp + Mới tiêm 1 mũi] ⇒ Dương tính</em> (<strong>Confidence = 73,8%, Lift = 2,64x</strong>).</li>
    </ul>
  </div>
  <div class="explain-box teal">
    <h4>Phần 3: Cảnh báo Ổ dịch Trực tuyến (Kafka Streaming)</h4>
    <ul>
      <li>Bộ dò <code>StreamingOutbreakDetector</code> giám sát cửa sổ trượt <strong>300 giây</strong> các ca <code>CONFIRMED_COVID</code> theo từng Tỉnh / Thành phố ngay trên dòng sự kiện Kafka.</li>
      <li>Khi phát hiện cụm ca dương tính tăng đột biến (ví dụ kịch bản tại <strong>Hà Nội</strong> vượt ngưỡng với <strong>Z-Score = 4,95</strong>, mức <code>CẢNH BÁO CAO</code>), cảnh báo được ghi thẳng vào DWH trong chưa đầy 3 giây.</li>
    </ul>
  </div>
</div>

<!-- ==================== CỔNG TƯƠNG TÁC AI STREAMLIT - TAB 1 & TAB 2 ==================== -->
<div class="page-break"></div>
<h2 class="sec-title teal">5. Cổng Tương tác AI &amp; Giám sát Dịch tễ COVID-19 (Streamlit Portal — Cổng 8501)</h2>
<div class="meta-bar">
  <span class="badge teal">Streamlit Interactive Web App • Port 8501</span>
  <span class="badge teal">Container: ai-portal (portal/app.py)</span>
  <span class="badge slate">Model: early_warning_model.pkl + Live PostgreSQL DWH</span>
</div>
<p class="lead">
  Bổ trợ cho 4 Cụm Dashboard BI trên Apache Superset (vốn chuyên về tổng hợp dữ liệu đã tính sẵn), <strong>Cổng Tương tác AI &amp; Giám sát Dịch tễ COVID-19</strong> cho phép bác sĩ, nhà quản lý và hội đồng chấm thi <strong>thay đổi tham số giả định để chạy suy luận trực tiếp trên mô hình học máy thật</strong> thông qua 4 phân hệ (Tabs) tiếng Việt:
</p>

<div class="shot-card avoid-break">
  <img src="{u['ai_tab1']}" alt="Cổng AI Streamlit - Tab 1 Mô phỏng What-If XGBoost và TreeSHAP" style="max-height: 126mm; width: auto; max-width: 100%; margin: 0 auto;"/>
  <div class="shot-cap">Hình 5a. Cổng AI (:8501) — Biểu ngữ báo động đỏ Realtime từ Kafka ở đầu trang, Thanh điều khiển nhanh &amp; Tab 1: Mô phỏng Kịch bản “What-If” trên mô hình XGBoost + Biểu đồ phân rã TreeSHAP.</div>
</div>

<div class="callout teal avoid-break">
  <strong>Tab 1 — Mô phỏng Kịch bản “What-If” (XGBoost &amp; TreeSHAP):</strong> Người dùng kéo 7 thanh trượt ở cột trái (số ca mắc hiện tại, tốc độ tăng 1–2 tuần, tử vong, độ phủ tiêm chủng đầy đủ, xu hướng toàn cầu, cụm K-Means hiện tại). Hệ thống lập tức gọi <code>estimator.predict_proba()</code> và <code>pred_contribs=True</code> từ tệp mô hình <code>early_warning_model.pkl</code> để cập nhật thẻ <strong>Xác suất bùng phát sau 2 tuần</strong> kèm biểu đồ ngang <strong>Top 8 đặc trưng TreeSHAP</strong> (màu đỏ đẩy nguy cơ tăng, màu xanh kéo nguy cơ giảm) và bảng xếp hạng 15 quốc gia nguy cơ cao nhất bên dưới.
</div>

<!-- ==================== CỔNG TƯƠNG TÁC AI STREAMLIT - TAB 2 ==================== -->
<div class="page-break"></div>
<div class="shot-card avoid-break">
  <img src="{u['ai_tab2']}" alt="Cổng AI Streamlit - Tab 2 Tra cứu nguy cơ bệnh nhân theo luật kết hợp Apriori"/>
  <div class="shot-cap">Hình 5b. Cổng AI (:8501) — Tab 2: Tra cứu Nguy cơ Cá nhân theo Luật Kết hợp Dịch tễ (Apriori / FP-Growth).</div>
</div>

<div class="explain-grid avoid-break">
  <div class="explain-box">
    <h4>Tab 2: Cơ chế Khớp Tập giao dịch Apriori Trực tuyến</h4>
    <ul>
      <li><strong>Nhập hồ sơ 5 chiều:</strong> Bác sĩ hoặc cán bộ dịch tễ chọn Nhóm tuổi, Giới tính, Bệnh nền mạn tính, Trạng thái tiêm chủng và Loại vắc-xin chính trên bố cục lưới 2 hàng trực quan.</li>
      <li><strong>Đối sánh tập tiền đề (Antecedent Matching):</strong> Ứng dụng chuyển hồ sơ thành tập hạng mục (itemset) và truy vấn toàn bộ các luật kết hợp trong <code>dwh.vw_patient_association_rules</code> có vế trái là tập con của hồ sơ bệnh nhân.</li>
      <li><strong>Xếp hạng độ mạnh quy luật:</strong> Bảng kết quả bên dưới sắp xếp các luật khớp theo độ nâng <strong>Lift</strong> và độ tin cậy <strong>Confidence</strong> giảm dần để làm căn cứ sàng lọc minh bạch.</li>
    </ul>
  </div>
  <div class="explain-box teal">
    <h4>Cảnh báo Lâm sàng &amp; Khuyến nghị Y tế Dự phòng</h4>
    <ul>
      <li><strong>Phát hiện tổ hợp nguy cơ cao:</strong> Khi bệnh nhân khớp các luật dẫn tới đích <em>Dương tính COVID-19</em> (ví dụ: <em>Cao tuổi ≥ 60 + Tăng huyết áp + Mới tiêm 1 mũi</em> khớp 7 luật với <strong>Confidence tới 73,8%</strong>, <strong>Lift = 2,64x</strong>), hộp cảnh báo đỏ tự động kích hoạt.</li>
      <li><strong>Hỗ trợ quyết định phân luồng:</strong> Đưa ra khuyến nghị cụ thể về ưu tiên xét nghiệm khẳng định sớm, theo dõi sát chỉ số SpO<sub>2</sub> đối với nhóm bệnh nền và tư vấn tiêm bổ sung mũi nhắc lại.</li>
    </ul>
  </div>
</div>

<!-- ==================== CỔNG TƯƠNG TÁC AI STREAMLIT - TAB 3 ==================== -->
<div class="page-break"></div>
<div class="shot-card avoid-break">
  <img src="{u['ai_tab3']}" alt="Cổng AI Streamlit - Tab 3 Quỹ đạo quốc gia và dự phóng chuỗi Markov"/>
  <div class="shot-cap">Hình 5c. Cổng AI (:8501) — Tab 3: Quỹ đạo Phân cụm Lịch sử Quốc gia (kèm điểm bất thường Isolation Forest) &amp; Dự phóng Chuỗi Markov P<sup>k</sup>.</div>
</div>

<div class="explain-grid avoid-break">
  <div class="explain-box teal">
    <h4>Tab 3 (Phần trên): Quỹ đạo Cụm &amp; Dấu vết Bất thường</h4>
    <ul>
      <li><strong>Lịch sử dịch tễ 235 quốc gia (2020–2024):</strong> Cho phép chọn bất kỳ quốc gia nào (mặc định <strong>Vietnam — VNM</strong>) để quan sát đường biểu diễn ca mắc hàng tuần / 100k dân được tô màu trực tiếp theo 4 cụm K-Means.</li>
      <li><strong>Tích hợp Isolation Forest trên trục thời gian:</strong> Các tuần lễ có biến động đa chiều dị thường được đánh dấu nổi bật bằng ký hiệu chữ <strong>X</strong> ngay trên đồ thị đường, giúp đối chiếu tức thì các mốc cao điểm như đợt bùng phát Omicron đầu năm 2022.</li>
    </ul>
  </div>
  <div class="explain-box">
    <h4>Tab 3 (Phần dưới): Dự phóng Ma trận Markov P<sup>k</sup></h4>
    <ul>
      <li><strong>Nhân lũy thừa ma trận thời gian thực:</strong> Từ trạng thái cụm hiện tại của quốc gia đang chọn (vector trạng thái <em>π<sub>0</sub></em>) và ma trận chuyển trạng thái thực nghiệm 4×4 <em>P</em>, hệ thống tính trực tiếp phân phối xác suất <em>π<sub>k</sub> = π<sub>0</sub> · P<sup>k</sup></em>.</li>
      <li><strong>Thanh trượt tầm nhìn k = 1..16 tuần:</strong> Biểu đồ cột bên phải cập nhật tức thì xác suất quốc gia rơi vào từng mức độ dịch sau <em>k</em> tuần và hội tụ dần về phân phối dừng dài hạn.</li>
    </ul>
  </div>
</div>

<!-- ==================== CỔNG TƯƠNG TÁC AI STREAMLIT - TAB 4 & TỔNG KẾT ==================== -->
<div class="page-break"></div>
<div class="shot-card avoid-break">
  <img src="{u['ai_tab4']}" alt="Cổng AI Streamlit - Tab 4 Phát hiện bất thường Isolation Forest và Kafka CDC" style="max-height: 126mm; width: auto; max-width: 100%; margin: 0 auto;"/>
  <div class="shot-cap">Hình 5d. Cổng AI (:8501) — Tab 4: Giám sát Cảnh báo Ổ dịch Thời gian thực từ Luồng Kafka CDC (Giờ VN) &amp; Khảo sát các Tuần Bất thường Toàn cầu (Isolation Forest).</div>
</div>

<div class="explain-grid avoid-break">
  <div class="explain-box">
    <h4>Tab 4 (Tầng Streaming): Cảnh báo Ổ dịch Kafka CDC</h4>
    <ul>
      <li>Hiển thị trực tiếp các cảnh báo từ bảng <code>dwh.realtime_outbreak_anomalies</code> chuẩn hóa sang múi giờ Việt Nam (<code>UTC+7</code>), kèm số ca dương tính trong cửa sổ trượt <strong>300 giây</strong>, trung bình nền các tỉnh khác và điểm lệch chuẩn <code>Z-Score</code>.</li>
      <li>Liên kết đồng bộ với biểu ngữ báo động đỏ ở đầu Cổng AI, đảm bảo độ trễ phát hiện ổ dịch nội địa dưới <strong>3 giây</strong> kể từ khi bệnh viện nhập ca bệnh vào MySQL OLTP.</li>
    </ul>
  </div>
  <div class="explain-box teal">
    <h4>Tab 4 (Tầng Lịch sử): Khảo sát Dị thường Isolation Forest</h4>
    <ul>
      <li>Cung cấp 3 thẻ KPI tổng hợp (<strong>1.130 tuần bất thường</strong> toàn cầu) và bộ lọc đa chọn theo 3 nhóm nguyên nhân: <em>Đột biến ca mắc cục bộ</em>, <em>Tử vong tăng dị thường</em> và <em>Nhiễu dồn / hiệu chỉnh báo cáo</em>.</li>
      <li>Bảng dữ liệu tương tác liệt kê 200 tuần dị thường có <code>Anomaly Score</code> nghiêm trọng nhất thế giới kèm câu diễn giải tiếng Việt tự động.</li>
    </ul>
  </div>
</div>

<div class="callout teal avoid-break" style="margin-top: 10px;">
  <strong>Tổng kết giá trị hệ thống:</strong> Sự kết hợp giữa <strong>4 Cụm Dashboard BI trên Apache Superset (:8089)</strong> và
  <strong>Cổng Tương tác AI trên Streamlit (:8501)</strong> tạo nên chu trình phân tích khép kín từ <em>Giám sát dữ liệu đa nguồn (Batch + CDC) →
  Mô tả &amp; Phân tầng dịch tễ (K-Means, PCA, Markov) → Cảnh báo sớm &amp; Giải thích mô hình (XGBoost, TreeSHAP) → Phát hiện quy luật &amp; Dị thường
  (Apriori, Isolation Forest, Kafka Outbreak) → Mô phỏng ra quyết định tương tác (What-If)</em>.
</div>

</body>
</html>
"""


def main() -> None:
    reuse_shots = "--reuse-shots" in sys.argv
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_PDF.parent.mkdir(parents=True, exist_ok=True)

    expected_keys = [
        "d1_full",
        "d2_part12",
        "d2_part3",
        "d3_part12",
        "d3_part3",
        "d4_part1",
        "d4_part23",
        "ai_tab1",
        "ai_tab2",
        "ai_tab3",
        "ai_tab4",
    ]
    existing_shots = {k: SCREENSHOT_DIR / f"{k}.png" for k in expected_keys}
    can_reuse = reuse_shots and all(pth.exists() and pth.stat().st_size > 30_000 for pth in existing_shots.values())

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=["--no-sandbox", "--disable-dev-shm-usage", "--font-render-hinting=none"],
        )
        context = browser.new_context(
            viewport={"width": 1560, "height": 1050},
            device_scale_factor=2,
            locale="vi-VN",
        )

        if can_reuse:
            print(f"[1-3/4] Tái sử dụng 11 ảnh chụp Retina có sẵn tại {SCREENSHOT_DIR} ...")
            all_shots = existing_shots
        else:
            page = context.new_page()
            login_superset(page)
            superset_shots = capture_all_superset_dashboards(page)
            portal_shots = capture_streamlit_portal(page)
            all_shots = {**superset_shots, **portal_shots}

        print("[4/4] Đang dàn trang HTML/CSS học thuật và kết xuất PDF A4 chất lượng in ấn ...")
        html_content = build_pdf_html(all_shots)
        html_file = SCREENSHOT_DIR / "guide_report.html"
        html_file.write_text(html_content, encoding="utf-8")

        pdf_page = context.new_page()
        pdf_page.goto(f"file://{html_file}", wait_until="load", timeout=60000)
        time.sleep(1.0)
        pdf_page.pdf(
            path=str(OUTPUT_PDF),
            format="A4",
            print_background=True,
            display_header_footer=True,
            header_template="""
                <div style="width:100%; font-family:'Noto Sans',Arial,sans-serif; font-size:7.5pt; color:#64748B;
                            padding:0 13mm; text-align:right; font-style:italic;">
                    Giới thiệu 4 Cụm Dashboard Apache Superset &amp; Cổng Tương tác AI Giám sát Dịch tễ COVID-19
                </div>
            """,
            footer_template="""
                <div style="width:100%; font-family:'Noto Sans',Arial,sans-serif; font-size:8pt; color:#475569;
                            padding:0 13mm; display:flex; justify-content:space-between;">
                    <span>Đồ án Kho dữ liệu &amp; Khai phá dữ liệu — PTIT</span>
                    <span>Trang <span class="pageNumber" style="font-weight:bold;color:#1E3A8A;"></span> / <span class="totalPages"></span></span>
                </div>
            """,
            margin={"top": "15mm", "bottom": "16mm", "left": "13mm", "right": "13mm"},
        )
        browser.close()

    print(f"[+] ĐÃ XUẤT THÀNH CÔNG TÀI LIỆU PDF: {OUTPUT_PDF} ({OUTPUT_PDF.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
