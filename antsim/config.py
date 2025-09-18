"""Simulation configuration constants and helpers."""
from dataclasses import dataclass


@dataclass(frozen=True)
class WindowConfig:
    width: int = 1080
    height: int = 720
    title: str = "AntSim"


@dataclass(frozen=True)
class WorldConfig:
    width: int = 160  # number of cells horizontally
    height: int = 120  # number of cells vertically
    cell_pixel_size: int = 4  # how large to draw each cell on screen


@dataclass(frozen=True)
class TimeConfig:
    base_tick_seconds: float = 0.1
    speed_multipliers: tuple[float, ...] = (0.25, 0.5, 1.0, 2.0, 4.0)
    default_speed_index: int = 2


@dataclass(frozen=True)
class RenderConfig:
    ant_speed_cells_per_second: float = 6.0


@dataclass(frozen=True)
class DebugConfig:
    show_grid_overlay: bool = False
    highlight_ant_cells: bool = False


WINDOW = WindowConfig()
WORLD = WorldConfig()
TIME = TimeConfig()
RENDER = RenderConfig()
DEBUG = DebugConfig()
