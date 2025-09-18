"""Reusable UI control primitives built on pygame."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import pygame

Color = tuple[int, int, int]


@dataclass
class UIButton:
    label: str
    rect: pygame.Rect
    on_click: Callable[[], None]
    bg_color: Color = (60, 60, 60)
    hover_color: Color = (90, 90, 90)
    text_color: Color = (240, 240, 240)
    padding: int = 8

    def draw(self, surface: pygame.Surface, font: pygame.font.Font, hovered: bool) -> None:
        color = self.hover_color if hovered else self.bg_color
        pygame.draw.rect(surface, color, self.rect, border_radius=4)
        text_surface = font.render(self.label, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.on_click()
                return True
        return False


@dataclass
class UILabel:
    text: str
    position: tuple[int, int]
    color: Color = (255, 255, 255)

    def draw(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        text_surface = font.render(self.text, True, self.color)
        surface.blit(text_surface, self.position)
