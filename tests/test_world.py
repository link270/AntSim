from antsim.ants import ColonyManager
from antsim.ants import BehaviorType
from antsim.core.world import WorldGrid


def test_world_fill_with_dirt_updates_surface() -> None:
    world = WorldGrid(width=8, height=6)
    world.fill_with_dirt_layer(rows=2)

    assert world.surface_y() == 4
    dirt_cells = [world.get_terrain_cell(x, 5) for x in range(world.width)]
    assert all(cell.name == "DIRT" for cell in dirt_cells)
    top_cells = [world.get_terrain_cell(x, 1) for x in range(world.width)]
    assert all(cell.name == "EMPTY" for cell in top_cells)


def test_add_ant_records_position() -> None:
    world = WorldGrid(width=4, height=4)
    colony = ColonyManager(world)
    ant = colony.spawn_ant(BehaviorType.FORAGER, (1, 2))
    assert ant is not None

    stored = list(world.iter_ants())
    assert stored[0].position == (1, 2)
    assert world.get_ant_at((1, 2)) is stored[0]


def test_spawn_blocks_occupied_cell() -> None:
    world = WorldGrid(width=4, height=4)
    colony = ColonyManager(world)
    assert colony.spawn_ant(BehaviorType.FORAGER, (1, 1)) is not None
    assert colony.spawn_ant(BehaviorType.FORAGER, (1, 1)) is None

