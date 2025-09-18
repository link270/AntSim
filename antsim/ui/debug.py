"""Debug overlay menu for toggling development tools."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, Iterable

import pygame

from .controls import UIButton

Color = tuple[int, int, int]


@dataclass
class DebugOption:
    key: str
    label: str


class DebugMenu:
    def __init__(
        self,
        bounds: pygame.Rect,
        font: pygame.font.Font,
        options: Iterable[DebugOption],
        get_state: Callable[[str], bool],
        set_state: Callable[[str, bool], None],
    ) -> None:
        self.visible = False
        self.bounds = bounds
        self.font = font
        self.options = list(options)
        self._option_map: Dict[str, DebugOption] = {opt.key: opt for opt in self.options}
        self.get_state = get_state
        self.set_state = set_state
        self._buttons: Dict[str, UIButton] = {}
        self._panel_rect = pygame.Rect(
            self.bounds.left + 40,
            self.bounds.top + 80,
            min(320, self.bounds.width - 80),
            min(360, self.bounds.height - 160),
        )
        self._build_buttons()

    def toggle(self) -> None:
        self.visible = not self.visible

    def hide(self) -> None:
        self.visible = False

    def _build_buttons(self) -> None:
        self._buttons.clear()
        button_width = self._panel_rect.width - 40
        button_height = 36
        left = self._panel_rect.left + 20
        top = self._panel_rect.top + 80
        for index, option in enumerate(self.options):
            rect = pygame.Rect(
                left,
                top + index * (button_height + 12),
                button_width,
                button_height,
            )
            button = UIButton(
                label=self._label_for(option.key),
                rect=rect,
                on_click=self._make_toggle(option.key),
            )
            self._buttons[option.key] = button

    def _label_for(self, key: str) -> str:
        option = self._option_map[key]
        state = "ON" if self.get_state(key) else "OFF"
        return f"{option.label} [{state}]"

    def _make_toggle(self, key: str) -> Callable[[], None]:
        def toggle() -> None:
            current = self.get_state(key)
            self.set_state(key, not current)
            button = self._buttons[key]
            button.label = self._label_for(key)

        return toggle

    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.visible:
            return False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F3:
            self.toggle()
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for button in self._buttons.values():
                if button.handle_event(event):
                    return True
        return False

    def draw(self, surface: pygame.Surface) -> None:
        if not self.visible:
            return

        overlay = pygame.Surface(self.bounds.size, pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, self.bounds.topleft)

        pygame.draw.rect(surface, (40, 40, 52), self._panel_rect, border_radius=10)
        pygame.draw.rect(surface, (150, 150, 170), self._panel_rect, width=2, border_radius=10)

        title = self.font.render("Debug Tools", True, (235, 235, 235))
        surface.blit(
            title,
            (
                self._panel_rect.centerx - title.get_width() // 2,
                self._panel_rect.top + 24,
            ),
        )

        mouse_pos = pygame.mouse.get_pos()
        for key, button in self._buttons.items():
            button.label = self._label_for(key)
            hovered = button.rect.collidepoint(mouse_pos)
            button.draw(surface, self.font, hovered)
