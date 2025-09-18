"""Shared ant enumeration and constants."""
from __future__ import annotations

from enum import Enum
from typing import Dict


class Sex(Enum):
    FEMALE = "female"
    MALE = "male"


class BehaviorType(Enum):
    QUEEN = "queen"
    DRONE = "drone"
    NURSE = "nurse"
    CARRIER = "carrier"
    EXCAVATOR = "excavator"
    FORAGER = "forager"
    SOLDIER = "soldier"


COLOR_BY_BEHAVIOR: Dict[BehaviorType, tuple[int, int, int]] = {
    BehaviorType.QUEEN: (200, 80, 200),
    BehaviorType.DRONE: (80, 160, 220),
    BehaviorType.NURSE: (120, 200, 120),
    BehaviorType.CARRIER: (200, 180, 100),
    BehaviorType.EXCAVATOR: (160, 110, 70),
    BehaviorType.FORAGER: (90, 90, 90),
    BehaviorType.SOLDIER: (200, 60, 60),
}
DEFAULT_ANT_COLOR: tuple[int, int, int] = (90, 90, 90)
