"""Shared intent definitions for AntSim."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto

from .types import Position


class IntentAction(Enum):
    STAY = auto()
    MOVE = auto()
    EAT = auto()
    LIFT = auto()


@dataclass
class Intent:
    action: IntentAction
    destination: Position
    priority: float = 0.0
