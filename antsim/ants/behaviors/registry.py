"""Behavior registry for easy instantiation."""
from __future__ import annotations

from typing import Dict, Type

from .base import Behavior, BehaviorType
from .roles import (
    CarrierBehavior,
    DroneBehavior,
    ExcavatorBehavior,
    ForagerBehavior,
    NurseBehavior,
    QueenBehavior,
    SoldierBehavior,
)

BEHAVIOR_REGISTRY: Dict[BehaviorType, Type[Behavior]] = {
    BehaviorType.QUEEN: QueenBehavior,
    BehaviorType.DRONE: DroneBehavior,
    BehaviorType.NURSE: NurseBehavior,
    BehaviorType.CARRIER: CarrierBehavior,
    BehaviorType.EXCAVATOR: ExcavatorBehavior,
    BehaviorType.FORAGER: ForagerBehavior,
    BehaviorType.SOLDIER: SoldierBehavior,
}
