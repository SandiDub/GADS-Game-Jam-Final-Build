import pygame

from systems.input_lag import InputLag
from systems.fuel_manager import FuelManager
from systems.stress_manager import StressManager
from settings import (
    CAR_WIDTH,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    ACCELERATION,
    FRICTION,
    COAST_FRICTION,
    FUEL_EMPTY_STRESS_RATE,
    MAX_SPEED,
    REVERSE_MAX_SPEED,
    TURN_SPEED,
    TURN_SPEED_MIN,
    IDLE_COAST_SPEED,
)


# Absolute asset path as requested.
PLAYER_IMAGE_PATH = "assets/images/player_car.jpg"

SPRITE_ZOOM = 1.87  # + Bump from previous 1.7


def remove_green_halo(surface: pygame.Surface) -> pygame.Surface:
    image = surface.convert_alpha()
    width, height = image.get_size()
    for x in range(width):
        for y in range(height):
            r, g, b, a = image.get_at((x, y))
            if g > 150 and r < 100 and b < 100:
                image.set_at((x, y), (0, 0, 0, 0))
    return image


def _scale_to_width_preserving_aspect(image: pygame.Surface, target_width: int) -> pygame.Surface:
    w = max(1, int(image.get_width()))
    h = max(1, int(image.get_height()))
    scale = float(target_width) / float(w)
    target_height = max(1, int(h * scale))
    return pygame.transform.scale(image, (int(target_width), target_height))


class Player(pygame.sprite.Sprite):
    def __init__(
        self,
        pos: pygame.math.Vector2,
        *,
        stress: StressManager,
        fuel_manager: FuelManager,
        input_lag: InputLag,
        player_surface: pygame.Surface,
    ):
        super().__init__()
        self.original_image = player_surface
        self.image = self.original_image.copy()
        self.rect = self.image.get_rect(center=(pos.x, pos.y))

        self.pos = pygame.math.Vector2(pos)
        self.vel = pygame.math.Vector2(0, 0)
        self.angle_deg = 0.0  # 0 = facing up (negative Y)

        self.stress_manager = stress
        self.fuel_manager = fuel_manager
        self.input_lag = input_lag

        # True while the player is actively steering left/right (raw input, not delayed).
        self.is_turning: bool = False

        # True when W/UP is held AND fuel exists, meaning forward acceleration is actually allowed.
        self.is_accelerating: bool = False
        self.is_reversing: bool = False

    def _read_raw_controls(self) -> tuple[float, float, bool]:
        keys = pygame.key.get_pressed()
        steer = 0.0
        throttle = 0.0
        accelerate_held = bool(keys[pygame.K_UP] or keys[pygame.K_w])

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            steer -= 1.0
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            steer += 1.0

        if accelerate_held:
            throttle += 1.0
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            throttle -= 1.0

        return steer, throttle, accelerate_held

    def update(self, dt: float) -> None:
        raw_steer, raw_throttle, accelerate_held = self._read_raw_controls()
        self.is_turning = raw_steer != 0.0

        fuel_empty = self.fuel_manager.fuel_level <= 0.0
        fuel_pct = 0.0
        if getattr(self.fuel_manager, "start_fuel", 0.0) > 0.0:
            fuel_pct = self.fuel_manager.fuel_level / float(self.fuel_manager.start_fuel)
        fuel_low = fuel_pct < 0.2  # below 20%

        # Reversing means the player is actively commanding a negative throttle.
        self.is_reversing = raw_throttle < 0.0

        # Burn fuel ONLY while accelerate key is held (W/UP).
        # If fuel is empty, the car cannot accelerate forward and stress rises quickly.
        if fuel_empty and accelerate_held:
            self.stress_manager.stress_level = min(
                100.0, self.stress_manager.stress_level + FUEL_EMPTY_STRESS_RATE * dt
            )

        if accelerate_held and not fuel_empty:
            self.fuel_manager.burn_fuel(dt)
            self.is_accelerating = True
        else:
            self.is_accelerating = False

        fuel_critical = fuel_low

        # Prevent forward acceleration when fuel is empty (even with input lag).
        if fuel_empty and raw_throttle > 0.0:
            raw_throttle = 0.0

        steer, throttle = self.input_lag.process(
            raw_steer,
            raw_throttle,
            self.stress_manager.stress_level,
            fuel_critical=fuel_critical,
        )

        forward = pygame.math.Vector2(0, -1).rotate(self.angle_deg)

        if fuel_empty and throttle > 0.0:
            throttle = 0.0

        # Acceleration (only when throttle != 0.0 after input lag)
        if throttle != 0.0:
            self.vel += forward * (ACCELERATION * throttle * dt)

        # Clamp speed (separate forward/back)
        speed = self.vel.length()
        if speed > 0.0001:
            fwd_speed = self.vel.dot(forward)
            if fwd_speed >= 0:
                if fuel_empty:
                    max_allowed = IDLE_COAST_SPEED
                elif fuel_low:
                    # Below 20% fuel: reduce max speed by 40%.
                    max_allowed = MAX_SPEED * 0.6
                else:
                    max_allowed = MAX_SPEED
            else:
                max_allowed = REVERSE_MAX_SPEED

            if speed > max_allowed:
                self.vel.scale_to_length(max_allowed)

        # Steering strength scales with movement so it doesn't spin on the spot
        speed_ratio = 0.0 if MAX_SPEED <= 0 else min(speed / MAX_SPEED, 1.0)
        turn_rate = TURN_SPEED_MIN + (TURN_SPEED - TURN_SPEED_MIN) * speed_ratio
        self.angle_deg += steer * turn_rate * dt

        # Idle coasting vs friction.
        # We keep a small forward "engine idle" so the car continues to move
        # at base coasting speed unless the player presses brakes/reverse.
        if throttle == 0.0:
            # Prefer maintaining forward speed at IDLE_COAST_SPEED.
            fwd_speed_now = self.vel.dot(forward)
            if fwd_speed_now >= 0.0 and fwd_speed_now < IDLE_COAST_SPEED:
                self.vel += forward * (ACCELERATION * 0.25 * dt)
            else:
                drag = max(0.0, 1.0 - COAST_FRICTION * dt)
                self.vel *= drag
        else:
            # Stronger damping while reversing/braking to avoid endless sliding.
            if throttle < 0.0:
                drag = max(0.0, 1.0 - (FRICTION * 1.35) * dt)
                self.vel *= drag

        # Integrate position
        self.pos += self.vel * dt

        # Keep on screen
        self.pos.x = max(0, min(SCREEN_WIDTH, self.pos.x))
        self.pos.y = max(0, min(SCREEN_HEIGHT, self.pos.y))
        self.rect.center = (round(self.pos.x), round(self.pos.y))

        # Rotate only self.original_image each frame; never rotate self.image in place.
        center = self.rect.center
        self.image = pygame.transform.rotate(self.original_image, -self.angle_deg)
        self.rect = self.image.get_rect(center=center)

    def handle_civilian_collisions(self, civilians: pygame.sprite.Group) -> None:
        """
        If we crash into a civilian, dead-stop the car immediately.
        """
        # Civilians must remain as immovable obstacles (do NOT kill them).
        collided = pygame.sprite.spritecollide(
            self,
            civilians,
            dokill=False,
            collided=pygame.sprite.collide_rect_ratio(0.55),
        )
        if not collided:
            return

        # Lock down collision physics.
        self.vel.update(0, 0)
        # Keep civilians on-screen as blockers (stop them moving after impact).
        for civ in collided:
            if hasattr(civ, "speed"):
                civ.speed = 0.0
