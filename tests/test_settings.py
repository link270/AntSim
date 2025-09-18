import json
from pathlib import Path

import pytest

from antsim.settings import DEFAULT_SETTINGS, SettingsManager


def test_settings_manager_loads_defaults(tmp_path: Path) -> None:
    path = tmp_path / "settings.json"
    manager = SettingsManager(path=path)

    assert manager.get("simulation.speed_index") == DEFAULT_SETTINGS["simulation"]["speed_index"]
    assert manager.get("render.ant_speed_cells_per_second") == DEFAULT_SETTINGS["render"]["ant_speed_cells_per_second"]
    assert manager.get("debug.show_grid_overlay") == DEFAULT_SETTINGS["debug"]["show_grid_overlay"]
    assert manager.get("debug.highlight_ant_cells") == DEFAULT_SETTINGS["debug"]["highlight_ant_cells"]
    assert path.exists(), "Settings file should be created when missing"


def test_settings_manager_persists_changes(tmp_path: Path) -> None:
    path = tmp_path / "settings.json"
    manager = SettingsManager(path=path)

    manager.set("simulation.paused", True)
    manager.set("world.dirt_rows", 10)
    manager.set("render.ant_speed_cells_per_second", 9.5)
    manager.set("debug.show_grid_overlay", True)
    manager.set("debug.highlight_ant_cells", True)

    reloaded = json.loads(path.read_text())
    assert reloaded["simulation"]["paused"] is True
    assert reloaded["world"]["dirt_rows"] == 10
    assert reloaded["render"]["ant_speed_cells_per_second"] == pytest.approx(9.5)
    assert reloaded["debug"]["show_grid_overlay"] is True
    assert reloaded["debug"]["highlight_ant_cells"] is True

    manager2 = SettingsManager(path=path)
    assert manager2.get("world.dirt_rows") == 10
    assert manager2.get("render.ant_speed_cells_per_second") == pytest.approx(9.5)
    assert manager2.get("debug.show_grid_overlay") is True
    assert manager2.get("debug.highlight_ant_cells") is True


def test_settings_manager_get_with_default(tmp_path: Path) -> None:
    path = tmp_path / "settings.json"
    manager = SettingsManager(path=path)

    assert manager.get("non.existent", default="fallback") == "fallback"
