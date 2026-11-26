from __future__ import annotations

from pathlib import Path

from src.animation import export_brownian_3d_projections_video
from src.simulation import Brownian3DConfig, simulate_brownian_3d


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    out_video = base_dir / "outputs" / "videos" / "brownian_3d_projections_14s.mp4"
    out_preview = base_dir / "outputs" / "images" / "brownian_3d_projections_preview.png"

    # Thời lượng mô phỏng = 840 giây (14 phút); 15 fps = 12.600 khung hình.
    # Với 10 bước mỗi khung hình, tổng số bước mô phỏng = 126.000.
    config = Brownian3DConfig(
        num_particles=30,
        box_size=10.0,
        duration_sec=840.0,
        fps=15,
        steps_per_frame=10,
        dt=0.01,
        sigma=1.2,
        trail_frames=35,
        seed=42,
    )

    print("1/2. Đang mô phỏng chuyển động Brown 3D...")
    trajectories = simulate_brownian_3d(config)

    print("2/2. Đang xuất video .mp4 thời lượng 14 phút (840 giây)...")
    saved_mp4 = export_brownian_3d_projections_video(
        trajectories=trajectories,
        config=config,
        output_mp4=out_video,
        dpi=100,
        preview_png=out_preview,
    )
    print(f"Hoàn tất! Video đã lưu tại: {saved_mp4}")


if __name__ == "__main__":
    main()