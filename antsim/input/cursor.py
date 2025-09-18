"""Cursor mode handling for interactive tools."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from typing import Iterable


class CursorMode(Enum):
    INSPECT = auto()
    ADD_ANT = auto()
    ADD_FOOD = auto()
    ADD_DIRT = auto()
    REMOVE_DIRT = auto()

    @property
    def label(self) -> str:
        return {
            CursorMode.INSPECT: "Inspect",
            CursorMode.ADD_ANT: "Add Ant",
            CursorMode.ADD_FOOD: "Place Food",
            CursorMode.ADD_DIRT: "Add Dirt",
            CursorMode.REMOVE_DIRT: "Remove Dirt",
        }[self]


@dataclass
class CursorController:
    modes: tuple[CursorMode, ...] = (
        CursorMode.INSPECT,
        CursorMode.ADD_ANT,
        CursorMode.ADD_FOOD,
        CursorMode.ADD_DIRT,
        CursorMode.REMOVE_DIRT,
    )
    active_index: int = 0

    @property
    def active_mode(self) -> CursorMode:
        return self.modes[self.active_index]

    def cycle(self, step: int = 1) -> None:
        self.active_index = (self.active_index + step) % len(self.modes)

    def set_mode(self, mode: CursorMode) -> None:
        if mode in self.modes:
            self.active_index = self.modes.index(mode)

    def iter_modes(self) -> Iterable[CursorMode]:
        return iter(self.modes)
