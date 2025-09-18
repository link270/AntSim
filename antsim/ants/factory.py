"""Ant factory utilities."""
from __future__ import annotations

from itertools import count
from typing import TYPE_CHECKING

from ..core.types import Position
from .base import Ant, BehaviorType, Sex
from .behaviors.registry import BEHAVIOR_REGISTRY

if TYPE_CHECKING:
    from .colony import ColonyManager


class AntFactory:
    """Responsible for creating ants with unique identifiers and behaviors."""

    def __init__(self, colony: "ColonyManager") -> None:
        self._colony = colony
        self._id_counter = count(1)

    def create_ant(self, behavior_type: BehaviorType, sex: Sex, position: Position) -> Ant:
        ant = Ant(ant_id=next(self._id_counter), sex=sex, position=position)
        ant.colony = self._colony
        behavior_cls = BEHAVIOR_REGISTRY[behavior_type]
        ant.assign_behavior(behavior_cls())
        return ant

