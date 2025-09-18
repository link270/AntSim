"""Persistent settings handling for the AntSim application."""
from __future__ import annotations

import json
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict

from .config import DEBUG, RENDER

DEFAULT_SETTINGS: Dict[str, Any] = {
    "simulation": {
        "speed_index": 2,
        "paused": False,
    },
    "world": {
        "dirt_rows": 20,
        "seed": None,
    },
    "cursor": {
        "mode": "INSPECT",
    },
    "render": {
        "ant_speed_cells_per_second": RENDER.ant_speed_cells_per_second,
    },
    "debug": {
        "show_grid_overlay": DEBUG.show_grid_overlay,
        "highlight_ant_cells": DEBUG.highlight_ant_cells,
    },
}


def _deep_merge(base: Dict[str, Any], overrides: Dict[str, Any]) -> Dict[str, Any]:
    result: Dict[str, Any] = deepcopy(base)
    for key, value in overrides.items():
        if (
            key in result
            and isinstance(result[key], dict)
            and isinstance(value, dict)
        ):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


@dataclass
class SettingsManager:
    """Loads and stores user-adjustable configuration."""

    path: Path | None = None

    def __post_init__(self) -> None:
        base_dir = Path(__file__).resolve().parent.parent
        self.path = self.path or base_dir / "settings.json"
        self.data: Dict[str, Any] = deepcopy(DEFAULT_SETTINGS)
        self.load()

    def load(self) -> None:
        if self.path and self.path.exists():
            try:
                loaded = json.loads(self.path.read_text())
                if isinstance(loaded, dict):
                    self.data = _deep_merge(DEFAULT_SETTINGS, loaded)
                    return
            except json.JSONDecodeError:
                pass
        self.save()

    def save(self) -> None:
        if not self.path:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=2, sort_keys=True))

    def get(self, path: str, default: Any | None = None) -> Any:
        parts = path.split(".")
        current: Any = self.data
        for part in parts:
            if not isinstance(current, dict) or part not in current:
                return default
            current = current[part]
        return current

    def set(self, path: str, value: Any, *, save: bool = True) -> None:
        parts = path.split(".")
        current = self.data
        for part in parts[:-1]:
            if part not in current or not isinstance(current[part], dict):
                current[part] = {}
            current = current[part]
        current[parts[-1]] = value
        if save:
            self.save()

    def as_dict(self) -> Dict[str, Any]:
        return deepcopy(self.data)
