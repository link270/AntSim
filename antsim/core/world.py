"""World representation for the ant simulation."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Dict, Iterable, Iterator, List, Optional

from ..util.vector import Vector2

from ..ants.base import Ant
from ..core.intent import Intent, IntentAction
from ..core.types import Position
from ..config import WORLD

Color = tuple[int, int, int]


class CellType(Enum):
    EMPTY = 0
    DIRT = 1
    FOOD = 2

    @property
    def color(self) -> Color:
        if self is CellType.EMPTY:
            return (34, 139, 34)  # muted green background
        if self is CellType.DIRT:
            return (139, 69, 19)
        if self is CellType.FOOD:
            return (200, 255, 120)
        raise ValueError(f"Unhandled cell type: {self}")


class WorldGrid:
    """Stores the terrain and entity data for the world."""

    def __init__(self, width: int | None = None, height: int | None = None) -> None:
        self.width = width or WORLD.width
        self.height = height or WORLD.height
        self._terrain: List[List[CellType]] = [
            [CellType.EMPTY for _ in range(self.width)] for _ in range(self.height)
        ]
        self.ants: List[Ant] = []
        self._ant_positions: Dict[Position, Ant] = {}
        self.dirt_rows: int = 0

    def fill_with_dirt_layer(self, rows: int) -> None:
        """Fill the bottom ``rows`` with dirt to create a starting terrain."""
        self.dirt_rows = max(0, min(rows, self.height))
        for y in range(self.height - self.dirt_rows, self.height):
            for x in range(self.width):
                self._terrain[y][x] = CellType.DIRT

    def set_terrain_cell(self, x: int, y: int, cell_type: CellType) -> None:
        if 0 <= x < self.width and 0 <= y < self.height:
            self._terrain[y][x] = cell_type

    def get_terrain_cell(self, x: int, y: int) -> CellType:
        if 0 <= x < self.width and 0 <= y < self.height:
            return self._terrain[y][x]
        return CellType.EMPTY

    def add_ant(self, ant: Ant) -> bool:
        if self.get_ant_at(ant.position) is not None:
            return False
        self.ants.append(ant)
        self._ant_positions[ant.position] = ant
        ant.sync_render_to_position()
        return True

    def set_ant_at(self, position: Position, ant: Ant) -> None:
        self._ant_positions[position] = ant
        ant.position = position

    def get_ant_at(self, position: Position) -> Optional[Ant]:
        return self._ant_positions.get(position)

    def move_ant(self, new_position: Position, ant: Ant) -> None:
        old_position = ant.position
        if old_position in self._ant_positions:
            self._ant_positions.pop(old_position, None)
        self.set_ant_at(new_position, ant)
        ant.render_origin = ant.render_position.copy()
        ant.render_target = Vector2(new_position)
        if ant.render_origin == ant.render_target:
            ant.render_progress = 1.0
        else:
            ant.render_progress = 0.0

    def remove_ant_at(self, x: int, y: int) -> None:
        position = (x, y)
        ant = self._ant_positions.pop(position, None)
        if ant is not None:
            self.ants = [existing for existing in self.ants if existing is not ant]

    def iter_terrain(self) -> Iterator[tuple[int, int, CellType]]:
        for y in range(self.height):
            for x in range(self.width):
                yield x, y, self._terrain[y][x]

    def iter_ants(self) -> Iterable[Ant]:
        return iter(self.ants)

    def add_food(self, x: int, y: int) -> None:
        self.set_terrain_cell(x, y, CellType.FOOD)

    def remove_food(self, x: int, y: int) -> None:
        if self.get_terrain_cell(x, y) is CellType.FOOD:
            self.set_terrain_cell(x, y, CellType.EMPTY)

    def add_dirt(self, x: int, y: int) -> None:
        self.set_terrain_cell(x, y, CellType.DIRT)

    def remove_dirt(self, x: int, y: int) -> None:
        if self.get_terrain_cell(x, y) is CellType.DIRT:
            self.set_terrain_cell(x, y, CellType.EMPTY)

    def surface_y(self) -> int:
        """Return the y coordinate where dirt begins (the surface level)."""
        return max(0, self.height - self.dirt_rows)

    def update_ants(self) -> None:
        intent_dict = self.gather_ant_intents()
        resolved_intent_dict = self.resolve_conflicts(intent_dict)
        self.perform_ant_intents(resolved_intent_dict)

    def gather_ant_intents(self) -> Dict[Position, List[tuple[Ant, Intent]]]:
        intent_dict: Dict[Position, List[tuple[Ant, Intent]]] = {}
        for ant in self.ants:
            intent = ant.compute_intent(self)
            intent_dict.setdefault(intent.destination, []).append((ant, intent))
        return intent_dict

    def resolve_conflicts(
        self, intent_dict: Dict[Position, List[tuple[Ant, Intent]]]
    ) -> Dict[Position, tuple[Ant, Intent]]:
        resolved_dict: Dict[Position, tuple[Ant, Intent]] = {}
        for destination, contenders in intent_dict.items():
            resolved_dict[destination] = contenders[0]
        return resolved_dict

    def perform_ant_intents(
        self, intent_dict: Dict[Position, tuple[Ant, Intent]]
    ) -> None:
        for destination, (ant, intent) in intent_dict.items():
            if intent.action is IntentAction.STAY:
                continue
            occupant = self.get_ant_at(destination)
            if occupant is None or occupant is ant:
                self.move_ant(destination, ant)
