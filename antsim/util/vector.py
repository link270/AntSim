"""Shared vector helper with pygame fallback."""
from __future__ import annotations

try:
    from pygame.math import Vector2  # type: ignore[attr-defined]
except (ModuleNotFoundError, ImportError):
    class Vector2:  # pragma: no cover - simple fallback for tests
        __slots__ = ("x", "y")

        def __init__(self, x=0.0, y=None):
            if y is None:
                if isinstance(x, Vector2):
                    self.x, self.y = x.x, x.y
                elif isinstance(x, (tuple, list)):
                    self.x = float(x[0])
                    self.y = float(x[1])
                else:
                    self.x = float(x)
                    self.y = 0.0
            else:
                self.x = float(x)
                self.y = float(y)

        def copy(self) -> "Vector2":
            return Vector2(self.x, self.y)

        def lerp(self, other: "Vector2", t: float) -> "Vector2":
            return Vector2(
                self.x + (other.x - self.x) * t,
                self.y + (other.y - self.y) * t,
            )

        def distance_to(self, other: "Vector2") -> float:
            dx = other.x - self.x
            dy = other.y - self.y
            return (dx * dx + dy * dy) ** 0.5

        def normalize(self) -> "Vector2":
            length = self.distance_to(Vector2(0.0, 0.0))
            if length == 0.0:
                return Vector2(0.0, 0.0)
            return Vector2(self.x / length, self.y / length)

        def __add__(self, other: "Vector2") -> "Vector2":
            return Vector2(self.x + other.x, self.y + other.y)

        def __sub__(self, other: "Vector2") -> "Vector2":
            return Vector2(self.x - other.x, self.y - other.y)

        def scale_to_length(self, length: float) -> None:
            current = self.distance_to(Vector2(0.0, 0.0))
            if current == 0.0:
                return
            scale = length / current
            self.x *= scale
            self.y *= scale

        def update(self, iterable) -> None:
            x, y = iterable
            self.x = float(x)
            self.y = float(y)

        def __iter__(self):
            yield self.x
            yield self.y

        def __repr__(self) -> str:
            return f"Vector2({self.x}, {self.y})"

__all__ = ["Vector2"]
