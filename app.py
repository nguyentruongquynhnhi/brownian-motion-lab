from __future__ import annotations

from pathlib import Path
import streamlit as st

st.set_page_config(
    page_title="Phần 1 · Chuyển động Brown 3D",
    page_icon="🎬",
    layout="wide",
)

BASE_DIR = Path(__file__).resolve().parent
OUTPUTS_DIR = BASE_DIR / "outputs"
VIDEO_DIR = OUTPUTS_DIR / "videos"
IMAGE_DIR = OUTPUTS_DIR / "images"
WEB_DIR = BASE_DIR / "web"
ASSET_DIR = WEB_DIR / "assets"

st.markdown(
    """
    <style>
        .stApp {
            background: radial-gradient(circle at top left, #1b263b 0%, #0d131f 55%, #080c14 100%);
            color: #f8fafc;
        }
        .hero-box {
            padding: 20px 24px;
            border-radius: 14px;
            background: linear-gradient(120deg, rgba(245, 158, 11, 0.18), rgba(34, 211, 238, 0.14));
            border: 1px solid rgba(251, 191, 36, 0.45);
            margin-bottom: 18px;
        }
        .hero-tag {
            display: inline-block;
            padding: 3px 10px;
            border-radius: 999px;
            background: rgba(251, 191, 36, 0.2);
            color: #fcd34d;
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 0.04em;
            margin-bottom: 8px;
        }
        .card-box {
            padding: 16px 18px;
            border-radius: 12px;
            background: rgba(15, 23, 42, 0.85);
            border: 1px solid rgba(56, 189, 248, 0.28);
            margin-bottom: 14px;
        }
        .card-title {
            color: #38bdf8;
            font-size: 16px;
            font-weight: 700;
            margin-bottom: 8px;
        }
        .highlight-val {
            color: #fbbf24;
            font-weight: 700;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- 1. Đề bài mô phỏng ---
st.markdown(
    """
    <div class="hero-box">
        <div class="hero-tag">PHẦN 1 · LẬP TRÌNH PYTHON NÂNG CAO</div>
        <h2 style="margin: 0 0 6px 0; color: #ffffff;">Mô phỏng Chuyển động Brown 3D &amp; 3 Mặt chiếu (XY, YZ, XZ)</h2>
        <div style="color: #cbd5e1; font-size: 14px; line-height: 1.55;">
            <b>Đề bài mô phỏng:</b> Mô phỏng chuyển động Brown của các hạt bụi trong <b>hộp kín</b>,
            hiển thị đồng thời không gian 3D và 3 mặt chiếu <b>XY, YZ, XZ</b>, giữ nguyên toàn bộ quỹ đạo
            từ lúc bắt đầu (<code>start = 0</code>) và xuất video <b>.mp4</b> thời lượng <b>14 phút (840 giây)</b>.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- 2. Thông số cốt lõi & Ý chính ---
c1, c2, c3, c4 = st.columns(4)
c1.metric("Số hạt", "30 hạt")
c2.metric("Khung hình (14p @ 15fps)", "12.600 frames")
c3.metric("Tổng bước", "252.000 steps")
c4.metric("Quỹ đạo", "Giữ nguyên (start = 0)")

st.markdown(
    """
    <div class="card-box">
        <div class="card-title">📌 Các ý chính của bài mô phỏng</div>
        <div style="color: #e2e8f0; line-height: 1.65; font-size: 14.5px;">
            • <b>Đề bài &amp; không gian:</b> Mô phỏng chuyển động Brown của <b>30 hạt</b> trong <b>hộp kín</b>, phản xạ khi chạm thành hộp.<br>
            • <b>Khung hình &amp; tổng bước:</b> Thời lượng <span class="highlight-val">840 giây (14 phút)</span>, tốc độ <code>15 fps</code> = <b>12.600 khung hình</b>, mỗi khung hình <code>20 bước</code> = <b>252.000 bước</b>.<br>
            • <b>Quỹ đạo:</b> Giữ trọn quỹ đạo từ <code>start = 0</code> để quan sát đường đi tích lũy trên <b>3D</b> và <b>3 mặt chiếu XY, YZ, XZ</b>.<br>
            • <b>Video &amp; hình ảnh:</b> Tệp <code>.mp4</code> gốc dung lượng lớn lưu trên máy để nộp bài; trên web hiển thị video xem trước/tệp phù hợp cùng ảnh khung hình minh họa.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- 3. Video & Hình ảnh ---
col_vid, col_img = st.columns([1.15, 1])

with col_vid:
    st.markdown('<div class="card-box"><div class="card-title">🎬 Video mô phỏng (.mp4)</div>', unsafe_allow_html=True)

    mp4_candidates = []
    for folder in (ASSET_DIR, WEB_DIR, VIDEO_DIR, OUTPUTS_DIR):
        if folder.exists():
            mp4_candidates.extend(sorted(folder.glob("*.mp4")))
    mp4_candidates = list(dict.fromkeys(mp4_candidates))

    # Ưu tiên bản xem trước nhẹ nếu có (ví dụ preview.mp4), sau đó tới tệp .mp4 tìm được
    preview_first = [p for p in mp4_candidates if "preview" in p.stem.lower() or "web" in p.stem.lower()]
    ordered_mp4s = preview_first + [p for p in mp4_candidates if p not in preview_first]

    selected_mp4 = None
    if ordered_mp4s:
        names = [f"{p.name} ({p.stat().st_size / (1024 * 1024):.1f} MB)" for p in ordered_mp4s]
        choice = st.selectbox("Chọn tệp video .mp4 có sẵn:", options=range(len(ordered_mp4s)), format_func=lambda idx: names[idx])
        selected_mp4 = ordered_mp4s[choice]

    uploaded_video = st.file_uploader("Hoặc chọn tệp video .mp4 từ máy để phát ngay:", type=["mp4"])

    if uploaded_video is not None:
        st.video(uploaded_video)
    elif selected_mp4 is not None:
        size_mb = selected_mp4.stat().st_size / (1024 * 1024)
        if size_mb <= 120:
            st.video(str(selected_mp4))
        else:
            st.warning(
                f"Tệp `{selected_mp4.name}` nặng **{size_mb:.2f} MB** (dùng để nộp bài). "
                "Nếu trình duyệt tải chậm, hãy dùng bản `preview.mp4` nhẹ hoặc xem ảnh minh họa bên cạnh."
            )
            if st.button("Mở trình phát cho tệp .mp4 này"):
                st.video(str(selected_mp4))
    else:
        st.info("Chưa có tệp `.mp4` nào trong thư mục dự án. Bạn có thể tải tệp `.mp4` lên ở ô phía trên.")

    st.markdown("</div>", unsafe_allow_html=True)

with col_img:
    st.markdown('<div class="card-box"><div class="card-title">🖼️ Hình ảnh minh họa</div>', unsafe_allow_html=True)

    images = []
    for folder in (ASSET_DIR, WEB_DIR, IMAGE_DIR, OUTPUTS_DIR):
        if folder.exists():
            images.extend(
                sorted(folder.glob("*.png"))
                + sorted(folder.glob("*.jpg"))
                + sorted(folder.glob("*.jpeg"))
                + sorted(folder.glob("*.webp"))
            )
    images = list(dict.fromkeys(images))

    if images:
        for img_path in images[:3]:
            st.image(
                str(img_path),
                caption=f"{img_path.name} ({img_path.relative_to(BASE_DIR)})",
                use_container_width=True,
            )
    else:
        st.info("Chưa có ảnh trong `web/assets/`, `web/` hoặc `outputs/images/`. Đặt ảnh `.png`/`.jpg` vào một trong các thư mục này để hiển thị.")

    st.markdown("</div>", unsafe_allow_html=True)