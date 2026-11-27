from __future__ import annotations

from pathlib import Path
import matplotlib.gridspec as gridspec
from matplotlib.animation import FFMpegWriter, FuncAnimation
import matplotlib.pyplot as plt
import numpy as np

from .simulation import Brownian3DConfig


def export_brownian_3d_projections_video(
    trajectories: np.ndarray,
    config: Brownian3DConfig,
    output_mp4: str | Path,
    dpi: int = 150,
    preview_png: str | Path | None = None,
) -> Path:
    """
    Xuất video .mp4 thời lượng đúng config.duration_sec giây gồm:
    - Khung 3D bên trái hiển thị hộp kín, vệt truy vết và vị trí hạt bụi.
    - 3 khung chiếu XY, YZ, XZ bên phải để quan sát chuyển động trên từng mặt phẳng.
    """
    out_path = Path(output_mp4)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    num_frames, num_particles, _ = trajectories.shape
    cmap = plt.get_cmap("turbo")
    colors = [cmap(i / max(1, num_particles - 1)) for i in range(num_particles)]

    fig = plt.figure(figsize=(12.5, 6.8), facecolor="#f7f9fb")
    gs = gridspec.GridSpec(3, 2, width_ratios=[1.55, 1.0], wspace=0.28, hspace=0.45)

    title_text = fig.suptitle(
        "",
        fontsize=11.5,
        fontweight="bold",
        y=0.97,
    )

    ax3d = fig.add_subplot(gs[:, 0], projection="3d")
    ax_xy = fig.add_subplot(gs[0, 1])
    ax_yz = fig.add_subplot(gs[1, 1])
    ax_xz = fig.add_subplot(gs[2, 1])

    # Cấu hình hộp 3D
    ax3d.set_xlim(0.0, config.box_size)
    ax3d.set_ylim(0.0, config.box_size)
    ax3d.set_zlim(0.0, config.box_size)
    ax3d.set_xlabel("X")
    ax3d.set_ylabel("Y")
    ax3d.set_zlabel("Z")
    ax3d.set_title(
        f"Hộp kín {int(config.box_size)}x{int(config.box_size)}x{int(config.box_size)} | "
        f"Số hạt: {num_particles}",
        fontsize=10,
        pad=8,
    )

    lines_3d = [
        ax3d.plot([], [], [], color=colors[i], linewidth=1.0, alpha=0.72)[0]
        for i in range(num_particles)
    ]
    scatter_3d = ax3d.scatter(
        trajectories[0, :, 0],
        trajectories[0, :, 1],
        trajectories[0, :, 2],
        c=colors,
        s=22,
        edgecolors="black",
        linewidths=0.35,
        depthshade=True,
    )

    # Cấu hình 3 mặt chiếu XY, YZ, XZ
    proj_specs = [
        (ax_xy, 0, 1, "Mặt chiếu XY", "X", "Y"),
        (ax_yz, 1, 2, "Mặt chiếu YZ", "Y", "Z"),
        (ax_xz, 0, 2, "Mặt chiếu XZ", "X", "Z"),
    ]

    proj_lines: dict[int, list] = {}
    proj_scatters: dict[int, object] = {}

    for ax_p, idx_a, idx_b, title_p, lbl_a, lbl_b in proj_specs:
        ax_p.set_xlim(0.0, config.box_size)
        ax_p.set_ylim(0.0, config.box_size)
        ax_p.set_aspect("equal", adjustable="box")
        ax_p.set_title(title_p, fontsize=9.5, pad=3)
        ax_p.set_xlabel(lbl_a, fontsize=8.5, labelpad=1)
        ax_p.set_ylabel(lbl_b, fontsize=8.5, labelpad=1)
        ax_p.tick_params(labelsize=8)
        ax_p.grid(True, linestyle=":", alpha=0.5)

        proj_lines[ax_p.hash_id if hasattr(ax_p, "hash_id") else id(ax_p)] = [
            ax_p.plot([], [], color=colors[i], linewidth=0.85, alpha=0.65)[0]
            for i in range(num_particles)
        ]
        proj_scatters[id(ax_p)] = ax_p.scatter(
            trajectories[0, :, idx_a],
            trajectories[0, :, idx_b],
            c=colors,
            s=16,
            edgecolors="black",
            linewidths=0.3,
            zorder=4,
        )

    plt.subplots_adjust(top=0.87, bottom=0.08, left=0.05, right=0.97)

    def _draw_frame(frame: int) -> None:
        start = max(0, frame - config.trail_frames + 1)
        sim_step = (frame + 1) * config.steps_per_frame
        progress = (frame + 1) / num_frames * 100.0
        elapsed_sec = (frame + 1) / config.fps

        title_text.set_text(
            f"MÔ PHỎNG CHUYỂN ĐỘNG BROWN 3D & CÁC MẶT CHIẾU (XY, YZ, XZ)\n"
            f"Bước mô phỏng: {sim_step} | Tiến độ: {progress:.1f}% | "
            f"Thời gian: {elapsed_sec:.1f}s / {config.duration_sec:.0f}s ({config.fps} fps)"
        )

        cur = trajectories[frame]
        for i in range(num_particles):
            seg = trajectories[start : frame + 1, i, :]
            lines_3d[i].set_data(seg[:, 0], seg[:, 1])
            lines_3d[i].set_3d_properties(seg[:, 2])

        scatter_3d._offsets3d = (cur[:, 0], cur[:, 1], cur[:, 2])

        for ax_p, idx_a, idx_b, _, _, _ in proj_specs:
            l_list = proj_lines[id(ax_p)]
            for i in range(num_particles):
                seg = trajectories[start : frame + 1, i, :]
                l_list[i].set_data(seg[:, idx_a], seg[:, idx_b])
            proj_scatters[id(ax_p)].set_offsets(np.column_stack([cur[:, idx_a], cur[:, idx_b]]))

    anim = FuncAnimation(
        fig,
        lambda f: (_draw_frame(f), [])[1],
        frames=num_frames,
        interval=1000.0 / config.fps,
        blit=False,
    )

    writer = FFMpegWriter(fps=config.fps, bitrate=2800)
    anim.save(str(out_path), writer=writer, dpi=dpi)

    if preview_png is not None:
        _draw_frame(num_frames // 2)
        png_path = Path(preview_png)
        png_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(png_path, dpi=dpi)

    plt.close(fig)
    return out_path