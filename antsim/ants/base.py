"""Core ant data structures."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Optional, TYPE_CHECKING

from ..util.vector import Vector2
from ..core.types import Position
from .behaviors.base import Behavior
from .types import (
    BehaviorType,
    COLOR_BY_BEHAVIOR,
    DEFAULT_ANT_COLOR,
    Sex,
)

if TYPE_CHECKING:  # pragma: no cover
    from ..core.world import WorldGrid
    from .colony import ColonyManager


@dataclass
class Ant:
    ant_id: int
    sex: Sex
    position: Position
    age: float = 0.0
    behavior: Optional[Behavior] = field(default=None, repr=False)
    skills: Dict[BehaviorType, float] = field(default_factory=dict)
    colony: Optional["ColonyManager"] = field(default=None, repr=False)
    render_position: Vector2 = field(init=False)
    render_origin: Vector2 = field(init=False)
    render_target: Vector2 = field(init=False)
    render_progress: float = field(init=False)

    def __post_init__(self) -> None:
        base = Vector2(self.position)
        self.render_position = base.copy()
        self.render_origin = base.copy()
        self.render_target = base.copy()
        self.render_progress = 1.0

    @property
    def color(self) -> tuple[int, int, int]:
        if self.behavior:
            return COLOR_BY_BEHAVIOR.get(self.behavior.key, DEFAULT_ANT_COLOR)
        return DEFAULT_ANT_COLOR

    @property
    def behavior_type(self) -> BehaviorType:
        if not self.behavior:
            raise ValueError("Ant has no behavior assigned.")
        return self.behavior.key

    def compute_intent(self, world: "WorldGrid"):
        if not self.behavior:
            raise ValueError("Behavior not assigned to ant.")
        return self.behavior.compute_intent(self, world)

    def assign_behavior(self, behavior: Behavior) -> None:
        if self.behavior and not self.behavior.can_transition_to(behavior.key):
            raise ValueError(
                f"Cannot transition from {self.behavior.key} to {behavior.key}."
            )
        self.behavior = behavior
        self.behavior.on_selected(self)
        self.skills.setdefault(behavior.key, 0.0)

    def sync_render_to_position(self) -> None:
        base = Vector2(self.position)
        self.render_origin = base.copy()
        self.render_target = base.copy()
        self.render_position = base.copy()
        self.render_progress = 1.0

    def advance_time(self, dt: float) -> None:
        self.age += dt
        if self.behavior:
            self.skills[self.behavior.key] = self.skills.get(self.behavior.key, 0.0) + dt
