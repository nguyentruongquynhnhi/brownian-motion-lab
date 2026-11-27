"""Gói mã nguồn cho Nội dung 1: Mô phỏng chuyển động Brown 3D trong hộp kín."""

from .animation import export_brownian_3d_projections_video
from .simulation import Brownian3DConfig, simulate_brownian_3d

__all__ = [
    "Brownian3DConfig",
    "simulate_brownian_3d",
    "export_brownian_3d_projections_video",
]