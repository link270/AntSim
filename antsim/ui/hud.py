"""Head-up display overlay for simulation stats and controls."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, List, Sequence

import pygame

from ..core.simulation import Simulation
from ..input.cursor import CursorController
from .controls import UIButton
from .debug import DebugOption

Color = tuple[int, int, int]
LegendEntry = tuple[str, Color]


@dataclass
class HUDTheme:
    background: Color = (25, 25, 35)
    border: Color = (60, 60, 80)
    text: Color = (220, 220, 220)


class HeadsUpDisplay:
    """Draws simulation information, legend, and exposes control buttons."""

    INFO_LINE_COUNT = 5
    LEGEND_SQUARE = 10

    def __init__(
        self,
        simulation: Simulation,
        cursor: CursorController,
        area: pygame.Rect,
        font: pygame.font.Font,
        theme: HUDTheme | None = None,
        on_toggle_pause: Callable[[], None] | None = None,
        on_speed_change: Callable[[int], None] | None = None,
        on_cycle_cursor: Callable[[int], None] | None = None,
        on_reset_time: Callable[[], None] | None = None,
        debug_options: Sequence[DebugOption] | None = None,
        get_debug_state: Callable[[str], bool] | None = None,
        set_debug_state: Callable[[str, bool], None] | None = None,
        legend_entries: Sequence[LegendEntry] | None = None,
    ) -> None:
        self.simulation = simulation
        self.cursor = cursor
        self.area = area
        self.font = font
        self.theme = theme or HUDTheme()
        self._on_toggle_pause = on_toggle_pause or self.simulation.state.toggle_pause
        self._on_speed_change = on_speed_change or (
            lambda delta: self.simulation.state.adjust_speed(delta)
        )
        self._on_cycle_cursor = on_cycle_cursor or (lambda step: self.cursor.cycle(step))
        self._on_reset_time = on_reset_time or self.simulation.reset_time
        self.legend_entries: List[LegendEntry] = list(legend_entries or [])
        self.buttons: List[UIButton] = []
        self.debug_buttons: Dict[str, UIButton] = {}
        self._debug_option_map: Dict[str, DebugOption] = {
            option.key: option for option in (debug_options or [])
        }
        self._get_debug_state = get_debug_state
        self._set_debug_state = set_debug_state
        self._build_buttons()

    def _compute_button_top(self) -> int:
        line_height = self.font.get_linesize()
        legend_height = 0
        if self.legend_entries:
            legend_height = 8 + len(self.legend_entries) * (self.LEGEND_SQUARE + 6)
        return self.area.top + 20 + self.INFO_LINE_COUNT * line_height + legend_height + 24

    def _build_buttons(self) -> None:
        self.buttons.clear()
        self.debug_buttons.clear()

        button_width = self.area.width - 20
        button_height = 36
        left = self.area.left + 10
        next_top = self._compute_button_top()

        def add_button(label: str, callback: Callable[[], None]) -> None:
            nonlocal next_top
            rect = pygame.Rect(
                left,
                next_top,
                button_width,
                button_height,
            )
            self.buttons.append(UIButton(label=label, rect=rect, on_click=callback))
            next_top += button_height + 10

        add_button("Pause / Resume", self._on_toggle_pause)
        add_button("Speed -", lambda: self._on_speed_change(-1))
        add_button("Speed +", lambda: self._on_speed_change(1))
        add_button("Cycle Cursor", lambda: self._on_cycle_cursor(1))
        add_button("Reset Time", self._on_reset_time)

        if self._debug_option_map and self._get_debug_state and self._set_debug_state:
            next_top += 20
            for option in self._debug_option_map.values():
                rect = pygame.Rect(
                    left,
                    next_top,
                    button_width,
                    button_height,
                )
                button = UIButton(
                    label=self._format_debug_label(option.key),
                    rect=rect,
                    on_click=lambda key=option.key: self._toggle_debug(key),
                )
                self.debug_buttons[option.key] = button
                next_top += button_height + 10

    def _format_debug_label(self, key: str) -> str:
        if not self._get_debug_state:
            return self._debug_option_map[key].label
        state = "ON" if self._get_debug_state(key) else "OFF"
        return f"{self._debug_option_map[key].label} [{state}]"

    def _toggle_debug(self, key: str) -> None:
        if not (self._get_debug_state and self._set_debug_state):
            return
        current = self._get_debug_state(key)
        self._set_debug_state(key, not current)
        button = self.debug_buttons.get(key)
        if button:
            button.label = self._format_debug_label(key)

    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, self.theme.background, self.area)
        pygame.draw.rect(surface, self.theme.border, self.area, width=2)

        info_lines = [
            f"Ants: {len(self.simulation.world.ants)}",
            f"Sim Time: {self.simulation.state.time_elapsed:6.1f}s",
            f"Speed: x{self.simulation.state.speed_multiplier:.2f}",
            f"Paused: {'Yes' if self.simulation.state.paused else 'No'}",
            f"Cursor: {self.cursor.active_mode.label}",
        ]

        line_height = self.font.get_linesize()
        start_y = self.area.top + 20
        for idx, line in enumerate(info_lines):
            text_surface = self.font.render(line, True, self.theme.text)
            surface.blit(text_surface, (self.area.left + 12, start_y + idx * line_height))

        legend_y = start_y + len(info_lines) * line_height + 8
        for label, color in self.legend_entries:
            square_rect = pygame.Rect(
                self.area.left + 12,
                legend_y,
                self.LEGEND_SQUARE,
                self.LEGEND_SQUARE,
            )
            pygame.draw.rect(surface, color, square_rect)
            pygame.draw.rect(surface, (20, 20, 30), square_rect, width=1)
            text_surface = self.font.render(label, True, self.theme.text)
            surface.blit(text_surface, (square_rect.right + 6, legend_y - 2))
            legend_y += self.LEGEND_SQUARE + 6

        mouse_pos = pygame.mouse.get_pos()
        for button in self.buttons:
            hovered = button.rect.collidepoint(mouse_pos)
            button.draw(surface, self.font, hovered)

        for key, button in self.debug_buttons.items():
            button.label = self._format_debug_label(key)
            hovered = button.rect.collidepoint(mouse_pos)
            button.draw(surface, self.font, hovered)

    def handle_event(self, event: pygame.event.Event) -> bool:
        for button in self.buttons:
            if button.handle_event(event):
                return True
        for button in self.debug_buttons.values():
            if button.handle_event(event):
                return True
        return False
