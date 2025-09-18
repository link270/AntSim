"""Simulation state management for AntSim."""
from __future__ import annotations

from dataclasses import dataclass

from ..ants import ColonyManager
from ..ants.base import BehaviorType
from ..core.types import Position
from ..config import TIME
from .world import WorldGrid


@dataclass
class SimulationState:
    time_elapsed: float = 0.0
    tick_speed_index: int = TIME.default_speed_index
    paused: bool = False

    @property
    def tick_seconds(self) -> float:
        multiplier = TIME.speed_multipliers[self.tick_speed_index]
        return TIME.base_tick_seconds / max(multiplier, 0.01)

    @property
    def speed_multiplier(self) -> float:
        return TIME.speed_multipliers[self.tick_speed_index]

    def toggle_pause(self) -> None:
        self.paused = not self.paused

    def adjust_speed(self, delta: int) -> None:
        self.tick_speed_index = int(
            max(0, min(len(TIME.speed_multipliers) - 1, self.tick_speed_index + delta))
        )

    def advance_time(self, dt: float) -> None:
        if not self.paused:
            self.time_elapsed += dt * self.speed_multiplier


class Simulation:
    """Coordinates world updates, colony logic, and entity behaviours."""

    def __init__(self) -> None:
        self.world = WorldGrid()
        self.state = SimulationState()
        self._accumulator = 0.0
        self.colony = ColonyManager(self.world)
        self._initialized = False

    def initialize_world(self, dirt_rows: int) -> None:
        if self._initialized:
            return
        self.world.fill_with_dirt_layer(rows=dirt_rows)
        self._bootstrap_colony()
        self._initialized = True

    def _bootstrap_colony(self) -> None:
        ground = max(0, self.world.surface_y() - 1)
        center_x = self.world.width // 2
        queen_pos = (center_x, ground)
        self.colony.spawn_ant(BehaviorType.QUEEN, queen_pos)
        self.colony.spawn_ant(BehaviorType.FORAGER, (center_x + 1, ground))

    def spawn_ant(self, behavior_type: BehaviorType, position: Position) -> bool:
        ant = self.colony.spawn_ant(behavior_type, position)
        return ant is not None

    def update(self, dt: float) -> None:
        effective_dt = 0.0 if self.state.paused else dt * self.state.speed_multiplier
        self.colony.update(effective_dt)

        self.state.advance_time(dt)
        if self.state.paused:
            return
        self._accumulator += dt
        tick_interval = self.state.tick_seconds
        while self._accumulator >= tick_interval:
            self._accumulator -= tick_interval
            self.run_tick()

    def run_tick(self) -> None:
        self.world.update_ants()

    def reset_time(self) -> None:
        self.state.time_elapsed = 0.0

