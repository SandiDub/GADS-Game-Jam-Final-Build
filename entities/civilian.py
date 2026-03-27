from __future__ import annotations

import pygame

from settings import CAR_WIDTH, SCREEN_HEIGHT, SCREEN_WIDTH


# Absolute asset path as requested.
CIVILIAN_IMAGE_PATH = "assets/images/civilian_car.jpg"

SPRITE_ZOOM = 1.87  # +10% bump from previous 1.7


class Civilian(pygame.sprite.Sprite):
    """
    Traffic obstacle that moves down the screen at a constant speed,
    independent of player acceleration and highway scrolling.
    """

    def __init__(
        self,
        pos: pygame.math.Vector2,
        *,
        speed: float = 180.0,
        civilian_surface: pygame.Surface,
    ):
        super().__init__()

        self.speed = float(speed)

        self.base_image = civilian_surface
        self.image = self.base_image.copy()
        self.rect = self.image.get_rect(center=(pos.x, pos.y))

        self.pos = pygame.math.Vector2(pos)

    def update(self, dt: float) -> None:
        dt = max(0.0, float(dt))
        self.pos.y += self.speed * dt

        # Keep inside bounds; kill once it exits the bottom.
        if self.pos.y > SCREEN_HEIGHT + 80:
            self.kill()
            return

        self.rect.center = (round(self.pos.x), round(self.pos.y))

