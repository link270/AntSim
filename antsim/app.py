"""Entry point and high-level application wiring."""
from __future__ import annotations

from dataclasses import dataclass

import pygame

from .config import DEBUG, RENDER, TIME, WINDOW, WORLD
from .core.simulation import Simulation
from .ants import COLOR_BY_BEHAVIOR
from .core.world import CellType
from .ants.base import BehaviorType
from .input.cursor import CursorController, CursorMode
from .settings import SettingsManager
from .ui.debug import DebugMenu, DebugOption
from .ui.hud import HeadsUpDisplay
from .ui.menu import PauseMenu


@dataclass
class WorldView:
    rect: pygame.Rect
    surface: pygame.Surface


class AntSimApp:
    def __init__(self) -> None:
        pygame.init()
        self.settings = SettingsManager()
        self.clock = pygame.time.Clock()
        self.screen = pygame.display.set_mode((WINDOW.width, WINDOW.height))
        pygame.display.set_caption(WINDOW.title)

        self.simulation = Simulation()
        dirt_rows = int(self.settings.get("world.dirt_rows", 20))

        self.cursor = CursorController()
        self.font = pygame.font.SysFont("Segoe UI", 20)
        self.large_font = pygame.font.SysFont("Segoe UI", 32)
        self.world_view = self._create_world_view()

        self.simulation.initialize_world(dirt_rows)
        self.render_speed_cells = float(
            self.settings.get(
                "render.ant_speed_cells_per_second",
                RENDER.ant_speed_cells_per_second,
            )
        )
        self.debug_flags: dict[str, bool] = {
            "show_grid_overlay": bool(
                self.settings.get(
                    "debug.show_grid_overlay", DEBUG.show_grid_overlay
                )
            ),
            "highlight_ant_cells": bool(
                self.settings.get(
                    "debug.highlight_ant_cells", DEBUG.highlight_ant_cells
                )
            ),
        }
        self.legend_entries = self._build_legend_entries()

        self._apply_initial_settings()

        hud_area = pygame.Rect(
            self.world_view.rect.right + 20,
            20,
            WINDOW.width - self.world_view.rect.width - 60,
            WINDOW.height - 40,
        )
        self.hud = HeadsUpDisplay(
            self.simulation,
            self.cursor,
            hud_area,
            self.font,
            on_toggle_pause=self._toggle_pause,
            on_speed_change=self._adjust_speed,
            on_cycle_cursor=self._cycle_cursor,
            on_reset_time=self._reset_time,
            legend_entries=self.legend_entries,
            debug_options=(
                DebugOption("show_grid_overlay", "Grid Overlay"),
                DebugOption("highlight_ant_cells", "Highlight Ant Cells"),
            ),
            get_debug_state=lambda key: self.debug_flags.get(key, False),
            set_debug_state=self._set_debug_option,
        )
        self.pause_menu = PauseMenu(
            bounds=self.screen.get_rect(),
            font=self.large_font,
            on_quit=self._request_quit,
            on_settings=self._handle_settings,
            on_resume=self._resume_from_menu,
        )
        self.debug_menu = DebugMenu(
            bounds=self.screen.get_rect(),
            font=self.font,
            options=(
                DebugOption("show_grid_overlay", "Show Grid Overlay"),
                DebugOption("highlight_ant_cells", "Highlight Ant Cells"),
            ),
            get_state=lambda key: self.debug_flags.get(key, False),
            set_state=self._set_debug_option,
        )
        self.quit_requested = False

    def _build_legend_entries(self) -> list[tuple[str, tuple[int, int, int]]]:
        entries: list[tuple[str, tuple[int, int, int]]] = []
        for cell in CellType:
            entries.append((f"Terrain - {cell.name.title()}", cell.color))
        for behavior, color in COLOR_BY_BEHAVIOR.items():
            entries.append((f"Ant - {behavior.name.title()}", color))
        return entries

    def _create_world_view(self) -> WorldView:
        pixel_width = WORLD.width * WORLD.cell_pixel_size
        pixel_height = WORLD.height * WORLD.cell_pixel_size
        top = max(20, (WINDOW.height - pixel_height) // 2)
        rect = pygame.Rect(20, top, pixel_width, pixel_height)
        surface = pygame.Surface((pixel_width, pixel_height))
        return WorldView(rect=rect, surface=surface)

    def _apply_initial_settings(self) -> None:
        speed_index = self.settings.get(
            "simulation.speed_index", self.simulation.state.tick_speed_index
        )
        if isinstance(speed_index, int):
            max_index = len(TIME.speed_multipliers) - 1
            self.simulation.state.tick_speed_index = max(0, min(max_index, speed_index))

        paused = bool(self.settings.get("simulation.paused", False))
        self.simulation.state.paused = paused

        cursor_mode_name = self.settings.get("cursor.mode", CursorMode.INSPECT.name)
        if isinstance(cursor_mode_name, str):
            self._apply_cursor_mode(cursor_mode_name)

    def run(self) -> None:
        while not self.quit_requested:
            dt = self.clock.tick(60) / 1000.0
            self._process_events()
            self.simulation.update(dt)
            self._draw(dt)
        pygame.quit()

    def _process_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit_requested = True
                continue

            if event.type == pygame.KEYDOWN and event.key == pygame.K_F3:
                self.debug_menu.toggle()
                continue

            if self.pause_menu.visible:
                if self.pause_menu.handle_event(event):
                    continue

            if self.debug_menu.visible:
                if self.debug_menu.handle_event(event):
                    continue

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if not self.pause_menu.visible:
                    if not self.simulation.state.paused:
                        self._set_paused(True)
                    self.pause_menu.toggle()
                else:
                    self.pause_menu.toggle()
                    if not self.pause_menu.visible:
                        self._set_paused(False)
                continue

            if not self.pause_menu.visible:
                if self.hud.handle_event(event):
                    continue

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self._handle_world_click(event.pos)

    def _handle_world_click(self, position: tuple[int, int]) -> None:
        if not self.world_view.rect.collidepoint(position):
            return
        world_x = (position[0] - self.world_view.rect.left) // WORLD.cell_pixel_size
        world_y = (position[1] - self.world_view.rect.top) // WORLD.cell_pixel_size

        mode = self.cursor.active_mode
        if mode is CursorMode.ADD_ANT:
            if not self.simulation.spawn_ant(BehaviorType.FORAGER, (world_x, world_y)):
                print(f"Cannot spawn ant at {world_x}, {world_y}: occupied.")
        elif mode is CursorMode.ADD_FOOD:
            self.simulation.world.add_food(world_x, world_y)
        elif mode is CursorMode.ADD_DIRT:
            self.simulation.world.add_dirt(world_x, world_y)
        elif mode is CursorMode.REMOVE_DIRT:
            self.simulation.world.remove_dirt(world_x, world_y)
        # INSPECT mode currently does nothing but is available for extension.

    def _draw(self, dt: float) -> None:
        self.screen.fill((12, 12, 18))
        self._draw_world(dt)
        self.hud.draw(self.screen)
        self.pause_menu.draw(self.screen)
        self.debug_menu.draw(self.screen)
        pygame.display.flip()

    def _draw_world(self, dt: float) -> None:
        for x, y, cell in self.simulation.world.iter_terrain():
            rect = pygame.Rect(
                x * WORLD.cell_pixel_size,
                y * WORLD.cell_pixel_size,
                WORLD.cell_pixel_size,
                WORLD.cell_pixel_size,
            )
            self.world_view.surface.fill(cell.color, rect)

        if self.debug_flags.get("show_grid_overlay", False):
            width_px = self.simulation.world.width * WORLD.cell_pixel_size
            height_px = self.simulation.world.height * WORLD.cell_pixel_size
            for x in range(self.simulation.world.width + 1):
                px = x * WORLD.cell_pixel_size
                pygame.draw.line(
                    self.world_view.surface,
                    (240, 240, 240),
                    (px, 0),
                    (px, height_px),
                    width=1,
                )
            for y in range(self.simulation.world.height + 1):
                py = y * WORLD.cell_pixel_size
                pygame.draw.line(
                    self.world_view.surface,
                    (240, 240, 240),
                    (0, py),
                    (width_px, py),
                    width=1,
                )

        tick_seconds = max(self.simulation.state.tick_seconds, 1e-6)
        min_speed = 1.0 / tick_seconds
        for ant in self.simulation.world.iter_ants():
            if self.simulation.state.paused:
                ant.render_progress = 1.0
            else:
                speed = max(self.render_speed_cells, min_speed)
                distance = ant.render_origin.distance_to(ant.render_target)
                if distance <= 1e-6:
                    ant.render_progress = 1.0
                else:
                    step = (speed * dt) / distance
                    ant.render_progress = min(1.0, ant.render_progress + step)

            ant.render_position = ant.render_origin.lerp(ant.render_target, ant.render_progress)
            rect = pygame.Rect(
                ant.render_position.x * WORLD.cell_pixel_size,
                ant.render_position.y * WORLD.cell_pixel_size,
                WORLD.cell_pixel_size,
                WORLD.cell_pixel_size,
            )
            self.world_view.surface.fill(ant.color, rect)

            if self.debug_flags.get("highlight_ant_cells", False):
                cell_rect = pygame.Rect(
                    ant.position[0] * WORLD.cell_pixel_size,
                    ant.position[1] * WORLD.cell_pixel_size,
                    WORLD.cell_pixel_size,
                    WORLD.cell_pixel_size,
                )
                pygame.draw.rect(
                    self.world_view.surface,
                    (255, 215, 0),
                    cell_rect,
                    width=1,
                )

        self.screen.blit(self.world_view.surface, self.world_view.rect)
        pygame.draw.rect(self.screen, (80, 80, 100), self.world_view.rect, width=2)

    def _toggle_pause(self) -> None:
        self._set_paused(not self.simulation.state.paused)

    def _adjust_speed(self, delta: int) -> None:
        self.simulation.state.adjust_speed(delta)
        self.settings.set("simulation.speed_index", self.simulation.state.tick_speed_index)

    def _cycle_cursor(self, step: int) -> None:
        self.cursor.cycle(step)
        self.settings.set("cursor.mode", self.cursor.active_mode.name)

    def _reset_time(self) -> None:
        self.simulation.reset_time()

    def _set_paused(self, paused: bool) -> None:
        self.simulation.state.paused = paused
        self.settings.set("simulation.paused", paused)

    def _apply_cursor_mode(self, mode_name: str) -> None:
        try:
            mode = CursorMode[mode_name]
        except KeyError:
            mode = CursorMode.INSPECT
        self.cursor.set_mode(mode)

    def _set_debug_option(self, key: str, value: bool) -> None:
        self.debug_flags[key] = value
        self.settings.set(f"debug.{key}", value)

    def _request_quit(self) -> None:
        self.quit_requested = True

    def _handle_settings(self) -> None:
        print("Settings menu not yet implemented.")

    def _resume_from_menu(self) -> None:
        self._set_paused(False)


def run() -> None:
    app = AntSimApp()
    app.run()






