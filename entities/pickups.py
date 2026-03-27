import pygame

from settings import IDLE_COAST_SPEED, SCREEN_HEIGHT


FUEL_PICKUP_IMAGE_PATH = "assets/images/fuel_pickup.jpg"
WATER_PICKUP_IMAGE_PATH = "assets/images/water_pickup.jpg"

CHROMA_KEY = (0, 255, 0)
CHROMA_TOL = 30
SPRITE_ZOOM = 1.87  # +10% bump from previous 1.7
DEFAULT_PICKUP_SIZE = int(20 * SPRITE_ZOOM)

_FUEL_SPRITE: pygame.Surface | None = None
_WATER_SPRITE: pygame.Surface | None = None


def set_cached_pickup_surfaces(fuel: pygame.Surface, water: pygame.Surface) -> None:
    global _FUEL_SPRITE, _WATER_SPRITE
    _FUEL_SPRITE = fuel
    _WATER_SPRITE = water


def _hard_chroma_key(surface: pygame.Surface, key_rgb: tuple[int, int, int] = CHROMA_KEY, tol: int = CHROMA_TOL) -> pygame.Surface:
    surface = surface.convert_alpha()
    surface.lock()
    w, h = surface.get_size()
    for x in range(w):
        for y in range(h):
            r, g, b, a = surface.get_at((x, y))
            if abs(r - key_rgb[0]) <= tol and abs(g - key_rgb[1]) <= tol and abs(b - key_rgb[2]) <= tol:
                surface.set_at((x, y), (key_rgb[0], key_rgb[1], key_rgb[2], 0))
            else:
                if a == 0:
                    surface.set_at((x, y), (r, g, b, 255))
    surface.unlock()
    return surface


def _scale_to_width_preserving_aspect(image: pygame.Surface, target_width: int) -> pygame.Surface:
    w = max(1, int(image.get_width()))
    h = max(1, int(image.get_height()))
    scale = float(target_width) / float(w)
    target_height = max(1, int(h * scale))
    return pygame.transform.scale(image, (int(target_width), target_height))


class FuelPickup(pygame.sprite.Sprite):
    def __init__(
        self,
        pos: pygame.math.Vector2,
        *,
        amount: float = 25.0,
        size: int = DEFAULT_PICKUP_SIZE,
        scroll_speed: float = IDLE_COAST_SPEED,
    ):
        super().__init__()
        self.amount = float(amount)
        self.scroll_speed = float(scroll_speed)
        self.pos = pygame.math.Vector2(pos)

        template = _FUEL_SPRITE
        if template is None:
            raise RuntimeError("Fuel pickup cache not set; call set_cached_pickup_surfaces from preload.")

        self.image = template.copy()
        self.rect = self.image.get_rect(center=(self.pos.x, self.pos.y))

    def update(self, dt: float) -> None:
        dt = max(0.0, float(dt))
        self.pos.y += self.scroll_speed * dt
        if self.pos.y > SCREEN_HEIGHT + 50:
            self.kill()
            return
        self.rect.center = (round(self.pos.x), round(self.pos.y))

    def apply(self, player) -> None:
        player.fuel_manager.add_fuel(self.amount)
        self.kill()


class WaterPickup(pygame.sprite.Sprite):
    def __init__(
        self,
        pos: pygame.math.Vector2,
        *,
        amount: float = 35.0,
        size: int = DEFAULT_PICKUP_SIZE,
        scroll_speed: float = IDLE_COAST_SPEED,
    ):
        super().__init__()
        self.amount = float(amount)
        self.scroll_speed = float(scroll_speed)
        self.pos = pygame.math.Vector2(pos)

        template = _WATER_SPRITE
        if template is None:
            raise RuntimeError("Water pickup cache not set; call set_cached_pickup_surfaces from preload.")

        self.image = template.copy()
        self.rect = self.image.get_rect(center=(self.pos.x, self.pos.y))

    def update(self, dt: float) -> None:
        dt = max(0.0, float(dt))
        self.pos.y += self.scroll_speed * dt
        if self.pos.y > SCREEN_HEIGHT + 50:
            self.kill()
            return
        self.rect.center = (round(self.pos.x), round(self.pos.y))

    def apply(self, player) -> None:
        player.stress_manager.relieve_stress(self.amount)
        self.kill()

