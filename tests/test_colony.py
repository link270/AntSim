import pytest

from antsim.ants import ColonyManager
from antsim.ants import BehaviorType, Sex
from antsim.core.world import WorldGrid


def test_colony_spawns_single_queen() -> None:
    world = WorldGrid(width=10, height=6)
    colony = ColonyManager(world)

    queen = colony.spawn_ant(BehaviorType.QUEEN, (2, 2))
    assert queen is not None
    again = colony.spawn_ant(BehaviorType.QUEEN, (3, 2))
    assert again is None


def test_colony_spawns_drone_as_male() -> None:
    world = WorldGrid(width=10, height=6)
    colony = ColonyManager(world)

    drone = colony.spawn_ant(BehaviorType.DRONE, (1, 1))
    assert drone is not None
    assert drone.sex is Sex.MALE


def test_colony_disallows_conflicting_spawns() -> None:
    world = WorldGrid(width=10, height=6)
    colony = ColonyManager(world)

    first = colony.spawn_ant(BehaviorType.FORAGER, (1, 1))
    assert first is not None
    second = colony.spawn_ant(BehaviorType.FORAGER, (1, 1))
    assert second is None


def test_colony_behavior_transition_queue() -> None:
    world = WorldGrid(width=10, height=6)
    colony = ColonyManager(world)
    ant = colony.spawn_ant(BehaviorType.NURSE, (2, 2))
    assert ant is not None

    changed = colony.request_behavior_change(ant, BehaviorType.CARRIER)
    assert changed is True
    colony.update(1.0)
    assert ant.behavior_type is BehaviorType.CARRIER


def test_colony_rejects_invalid_transition() -> None:
    world = WorldGrid(width=10, height=6)
    colony = ColonyManager(world)
    ant = colony.spawn_ant(BehaviorType.NURSE, (2, 2))
    assert ant is not None

    changed = colony.request_behavior_change(ant, BehaviorType.QUEEN)
    assert changed is False
    colony.update(1.0)
    assert ant.behavior_type is BehaviorType.NURSE

