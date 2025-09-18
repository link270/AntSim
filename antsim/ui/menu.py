"""Overlay menu displayed when the user presses Escape."""
from __future__ import annotations

from typing import Callable, List

import pygame

from .controls import UIButton


class PauseMenu:
    def __init__(
        self,
        bounds: pygame.Rect,
        font: pygame.font.Font,
        on_quit: Callable[[], None],
        on_settings: Callable[[], None],
        on_resume: Callable[[], None],
    ) -> None:
        self.visible = False
        self.bounds = bounds
        self.font = font
        self._buttons: List[UIButton] = []
        self._on_quit = on_quit
        self._on_settings = on_settings
        self._on_resume = on_resume
        self._build_buttons()

    def _build_buttons(self) -> None:
        button_width = int(self.bounds.width * 0.6)
        button_height = 48
        left = self.bounds.left + (self.bounds.width - button_width) // 2
        top = self.bounds.top + 120

        def make_button(label: str, callback) -> None:
            rect = pygame.Rect(left, top + len(self._buttons) * (button_height + 20), button_width, button_height)
            self._buttons.append(UIButton(label=label, rect=rect, on_click=callback))

        make_button("Resume", self._handle_resume)
        make_button("Settings", self._on_settings)
        make_button("Quit", self._on_quit)

    def toggle(self) -> None:
        self.visible = not self.visible

    def hide(self) -> None:
        self.visible = False

    def draw(self, surface: pygame.Surface) -> None:
        if not self.visible:
            return
        overlay = pygame.Surface((self.bounds.width, self.bounds.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, self.bounds.topleft)

        panel_width = int(self.bounds.width * 0.7)
        panel_height = int(self.bounds.height * 0.6)
        panel = pygame.Rect(
            self.bounds.left + (self.bounds.width - panel_width) // 2,
            self.bounds.top + (self.bounds.height - panel_height) // 2,
            panel_width,
            panel_height,
        )
        pygame.draw.rect(surface, (35, 35, 45), panel, border_radius=12)
        pygame.draw.rect(surface, (120, 120, 140), panel, width=2, border_radius=12)

        title_surface = self.font.render("Paused", True, (240, 240, 240))
        surface.blit(
            title_surface,
            (panel.centerx - title_surface.get_width() // 2, panel.top + 30),
        )

        mouse_pos = pygame.mouse.get_pos()
        for button in self._buttons:
            hovered = button.rect.collidepoint(mouse_pos)
            button.draw(surface, self.font, hovered)

    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.visible:
            return False
        if event.type in (pygame.MOUSEBUTTONDOWN,):
            for button in self._buttons:
                if button.handle_event(event):
                    return True
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.toggle()
            return True
        return False

    def _handle_resume(self) -> None:
        self.hide()
        self._on_resume()
