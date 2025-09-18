"""Common behavior interfaces for ant roles."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Tuple

from ..types import BehaviorType
from ...core.intent import Intent, IntentAction

if TYPE_CHECKING:  # pragma: no cover
    from ..base import Ant
    from ...core.world import WorldGrid
    from ..colony import ColonyManager


class Behavior(ABC):
    """Abstract base for all ant behaviors."""

    key: BehaviorType
    allowed_transitions: Tuple[BehaviorType, ...] = ()

    def on_selected(self, ant: "Ant") -> None:
        """Called whenever this behavior is assigned to an ant."""

    def on_tick(self, ant: "Ant", world: "WorldGrid", dt: float) -> None:
        """Per-tick hook executed during simulation updates."""

    def desired_transition(
        self, ant: "Ant", colony: "ColonyManager" | None = None
    ) -> BehaviorType | None:
        """Suggest a role transition, if needed."""
        return None

    def can_transition_to(self, target: BehaviorType) -> bool:
        return target in self.allowed_transitions

    @abstractmethod
    def compute_intent(self, ant: "Ant", world: "WorldGrid") -> Intent:
        """Produce an intent for the current tick."""


class PassiveBehavior(Behavior):
    """Fallback behaviour that keeps an ant stationary."""

    key: BehaviorType

    def compute_intent(self, ant: "Ant", world: "WorldGrid") -> Intent:
        return Intent(IntentAction.STAY, ant.position, priority=0.0)
