from __future__ import annotations

from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class Brownian3DConfig:
    """Cấu hình mô phỏng chuyển động Brown 3D trong hộp đóng kín."""

    num_particles: int = 30        # Số lượng hạt bụi (khớp tấm 1)
    box_size: float = 10.0         # Kích thước hộp lập phương [0, box_size]^3
    duration_sec: float = 14.0     # Thời lượng video mong muốn (giây)
    fps: int = 24                  # Số khung hình/giây (336 frames / 24 fps = 14s)
    steps_per_frame: int = 10      # Số bước mô phỏng nhỏ trong mỗi khung hình
    dt: float = 0.01               # Bước thời gian delta_t
    sigma: float = 1.2             # Độ lớn khuếch tán
    trail_frames: int = 35         # Số khung hình lưu vệt truy vết
    seed: int | None = 42          # Seed ngẫu nhiên


def _reflect_3d(coords: np.ndarray, low: float, high: float) -> np.ndarray:
    """Phản xạ tọa độ 3D vào đoạn [low, high] để hạt không bay ra khỏi hộp."""
    arr = coords.astype(np.float64, copy=True)
    while np.any((arr < low) | (arr > high)):
        arr = np.where(arr < low, 2.0 * low - arr, arr)
        arr = np.where(arr > high, 2.0 * high - arr, arr)
    return arr


def simulate_brownian_3d(config: Brownian3DConfig) -> np.ndarray:
    """
    Trả về mảng trajectories có kích thước (num_frames, num_particles, 3)
    lưu tọa độ (x, y, z) tại từng khung hình của video.
    """
    if config.num_particles <= 0:
        raise ValueError("num_particles phải lớn hơn 0.")
    if config.box_size <= 0:
        raise ValueError("box_size phải lớn hơn 0.")
    if config.duration_sec <= 0 or config.fps <= 0:
        raise ValueError("duration_sec và fps phải lớn hơn 0.")

    num_frames = int(round(config.duration_sec * config.fps))
    rng = np.random.default_rng(config.seed)

    trajectories = np.zeros((num_frames, config.num_particles, 3), dtype=np.float64)
    margin = min(0.8, config.box_size * 0.08)
    pos = rng.uniform(margin, config.box_size - margin, size=(config.num_particles, 3))
    trajectories[0] = pos.copy()

    step_std = config.sigma * np.sqrt(config.dt)

    for frame in range(1, num_frames):
        for _ in range(config.steps_per_frame):
            pos = pos + rng.normal(loc=0.0, scale=step_std, size=(config.num_particles, 3))
            pos = _reflect_3d(pos, 0.0, config.box_size)
        trajectories[frame] = pos.copy()

    return trajectories