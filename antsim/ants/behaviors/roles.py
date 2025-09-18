"""Role-specific behavior placeholders for ants."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

from ...core.intent import Intent
from ..types import BehaviorType
from .base import PassiveBehavior


class RoleBehavior(PassiveBehavior):
    """Common scaffolding for role behaviours."""

    allowed_transitions: Tuple[BehaviorType, ...] = ()


@dataclass
class QueenBehavior(RoleBehavior):
    key: BehaviorType = BehaviorType.QUEEN
    allowed_transitions: Tuple[BehaviorType, ...] = ()


@dataclass
class DroneBehavior(RoleBehavior):
    key: BehaviorType = BehaviorType.DRONE
    allowed_transitions: Tuple[BehaviorType, ...] = ()


@dataclass
class NurseBehavior(RoleBehavior):
    key: BehaviorType = BehaviorType.NURSE
    allowed_transitions: Tuple[BehaviorType, ...] = (
        BehaviorType.CARRIER,
        BehaviorType.EXCAVATOR,
    )


@dataclass
class CarrierBehavior(RoleBehavior):
    key: BehaviorType = BehaviorType.CARRIER
    allowed_transitions: Tuple[BehaviorType, ...] = (
        BehaviorType.FORAGER,
        BehaviorType.SOLDIER,
    )


@dataclass
class ExcavatorBehavior(RoleBehavior):
    key: BehaviorType = BehaviorType.EXCAVATOR
    allowed_transitions: Tuple[BehaviorType, ...] = (
        BehaviorType.FORAGER,
        BehaviorType.SOLDIER,
    )


@dataclass
class ForagerBehavior(RoleBehavior):
    key: BehaviorType = BehaviorType.FORAGER
    allowed_transitions: Tuple[BehaviorType, ...] = (
        BehaviorType.SOLDIER,
    )


@dataclass
class SoldierBehavior(RoleBehavior):
    key: BehaviorType = BehaviorType.SOLDIER
    allowed_transitions: Tuple[BehaviorType, ...] = (
        BehaviorType.FORAGER,
    )


__all__ = [
    "RoleBehavior",
    "QueenBehavior",
    "DroneBehavior",
    "NurseBehavior",
    "CarrierBehavior",
    "ExcavatorBehavior",
    "ForagerBehavior",
    "SoldierBehavior",
]
