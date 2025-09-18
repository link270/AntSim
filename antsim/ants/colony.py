"""Colony manager coordinating ant roles and lifecycle."""
from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Dict, Optional

from ..core.types import Position
from .base import Ant, BehaviorType, Sex
from .factory import AntFactory
from .behaviors.registry import BEHAVIOR_REGISTRY


@dataclass
class BehaviorDirective:
    ant_id: int
    target_behavior: BehaviorType


class ColonyManager:
    def __init__(self, world: "WorldGrid") -> None:
        self.world = world
        self._ants: Dict[int, Ant] = {}
        self._queen_id: Optional[int] = None
        self._factory = AntFactory(self)
        self._pending_directives: deque[BehaviorDirective] = deque()

    @property
    def ants(self) -> Dict[int, Ant]:
        return self._ants

    def spawn_ant(self, behavior_type: BehaviorType, position: Position) -> Optional[Ant]:
        if self.world.get_ant_at(position) is not None:
            return None

        sex = self._sex_for_behavior(behavior_type)
        if behavior_type is BehaviorType.QUEEN:
            if self._queen_id is not None:
                return None

        ant = self._factory.create_ant(behavior_type, sex, position)
        added = self.world.add_ant(ant)
        if not added:
            return None

        self._ants[ant.ant_id] = ant
        if behavior_type is BehaviorType.QUEEN:
            self._queen_id = ant.ant_id
        return ant

    def remove_ant(self, ant_id: int) -> None:
        ant = self._ants.pop(ant_id, None)
        if ant and self._queen_id == ant_id:
            self._queen_id = None

    def update(self, dt: float) -> None:
        for ant in self._ants.values():
            ant.advance_time(dt)
        self._process_pending_directives()

    def request_behavior_change(
        self, ant: Ant, target_behavior: BehaviorType
    ) -> bool:
        if ant.ant_id not in self._ants:
            return False
        if ant.behavior_type is target_behavior:
            return False
        if ant.behavior_type is BehaviorType.QUEEN:
            return False
        if ant.behavior_type is BehaviorType.DRONE:
            return False
        if target_behavior is BehaviorType.DRONE:
            return False
        if target_behavior is BehaviorType.QUEEN:
            return False

        behavior_cls = BEHAVIOR_REGISTRY[target_behavior]
        if not ant.behavior or not ant.behavior.can_transition_to(target_behavior):
            return False

        self._pending_directives.append(
            BehaviorDirective(ant_id=ant.ant_id, target_behavior=target_behavior)
        )
        return True

    def _process_pending_directives(self) -> None:
        for _ in range(len(self._pending_directives)):
            directive = self._pending_directives.popleft()
            ant = self._ants.get(directive.ant_id)
            if not ant:
                continue
            behavior_cls = BEHAVIOR_REGISTRY[directive.target_behavior]
            try:
                ant.assign_behavior(behavior_cls())
            except ValueError:
                continue

    def _sex_for_behavior(self, behavior_type: BehaviorType) -> Sex:
        if behavior_type is BehaviorType.DRONE:
            return Sex.MALE
        return Sex.FEMALE

