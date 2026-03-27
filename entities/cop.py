from __future__ import annotations

import math
import random

import pygame

from settings import SCREEN_HEIGHT, SCREEN_WIDTH, TURN_SPEED


COP_IMAGE_PATH = "assets/images/cop_car.jpg"
SPRITE_ZOOM = 1.87  # +10% bump from previous 1.7
COP_WIDTH = int(40 * SPRITE_ZOOM)


class CopState:
    PATROL = "PATROL"
    PURSUE = "PURSUE"


class Cop(pygame.sprite.Sprite):
    def __init__(self, pos: pygame.math.Vector2, *, cop_surface: pygame.Surface):
        super().__init__()

        self.base_image = cop_surface
        self.image = self.base_image.copy()
        self.rect = self.image.get_rect(center=(pos.x, pos.y))

        self.pos = pygame.math.Vector2(pos)
        self.vel = pygame.math.Vector2(0, 0)

        # Heading direction used to apply a "turn speed" constraint when adjusting course.
        self._heading_dir = pygame.math.Vector2(0, -1)  # match our "0 = up" convention

        self.state = CopState.PATROL

        self._patrol_target = pygame.math.Vector2(0, 0)
        self._patrol_change_timer = random.uniform(0.4, 1.2)
        self.wander_radius = 260.0  # wider roaming area

        # Base difficulty values (scaled over time by scale_difficulty()).
        # Cop aggression: buff by 10-15% from previous nerfed state.
        self.base_patrol_speed = 132.0
        self.base_pursue_speed = 190.0
        self.base_turn_rate_deg = float(TURN_SPEED)  # degrees/sec used in rotation constraint
        self._difficulty_level = -1

        self.patrol_speed = self.base_patrol_speed
        self.pursue_speed = self.base_pursue_speed

        self._choose_new_patrol_target()

        self.detect_radius = 400.0
        self.drop_radius = 480.0

        # Compare against the player's base turn speed (TURN_SPEED in settings).
        self.player_base_turn_rate_deg = float(TURN_SPEED)
        # Acceleration used to reach desired velocity (solid obstacle feels heavier).
        self.accel_lerp_per_second = 12.0

    def _update_sprite_rotation(self, facing_dir: pygame.math.Vector2) -> None:
        if facing_dir.length_squared() < 0.000001:
            return
        # Convert vector into our angle_deg convention where 0 = up (0,-1).
        angle_deg = math.degrees(math.atan2(facing_dir.x, -facing_dir.y))
        center = self.rect.center
        self.image = pygame.transform.rotate(self.base_image, -angle_deg)
        self.rect = self.image.get_rect(center=center)

    def _choose_new_patrol_target(self) -> None:
        # Full-screen wandering bounds with local-radius bias to roam wider yet remain natural.
        offset = pygame.math.Vector2(1, 0).rotate(random.uniform(0, 360)) * random.uniform(
            self.wander_radius * 0.35, self.wander_radius
        )
        target = pygame.math.Vector2(self.pos) + offset
        target.x = max(0.0, min(float(SCREEN_WIDTH), target.x))
        target.y = max(0.0, min(float(SCREEN_HEIGHT), target.y))
        self._patrol_target = target

    def _rotate_heading_towards(self, desired_dir: pygame.math.Vector2, dt: float, *, turn_rate_deg: float) -> None:
        if desired_dir.length_squared() <= 0.000001:
            return

        desired_dir = desired_dir.normalize()
        current_dir = self._heading_dir
        if current_dir.length_squared() <= 0.000001:
            self._heading_dir = desired_dir
            return

        # Signed angle between current heading and desired heading
        angle_diff = current_dir.angle_to(desired_dir)
        max_step = float(turn_rate_deg) * max(0.0, float(dt))
        angle_step = max(-max_step, min(max_step, angle_diff))
        current_dir.rotate_ip(angle_step)

        if current_dir.length_squared() > 0.000001:
            self._heading_dir = current_dir.normalize()

    def scale_difficulty(self, elapsed_game_time: float) -> None:
        # Every 60 seconds: slightly faster + sharper turning (narrower turning radius).
        level = int(max(0.0, float(elapsed_game_time)) // 60.0)
        if level == self._difficulty_level:
            return

        self._difficulty_level = level

        speed_mult = 1.0 + 0.025 * level
        turn_mult = 1.0 + 0.03 * level

        self.patrol_speed = self.base_patrol_speed * speed_mult
        self.pursue_speed = self.base_pursue_speed * speed_mult
        self.base_turn_rate_deg = float(TURN_SPEED) * turn_mult

    def update(self, dt: float, player_pos: pygame.math.Vector2, player_is_turning: bool) -> None:
        to_player = pygame.math.Vector2(player_pos) - self.pos
        dist = to_player.length()

        # State transitions: whenever close enough, switch to PURSUE.
        if dist < self.detect_radius:
            self.state = CopState.PURSUE
        elif self.state == CopState.PURSUE and dist > self.drop_radius:
            self.state = CopState.PATROL

        if self.state == CopState.PATROL:
            self._patrol_change_timer -= dt
            dist_to_target = (self._patrol_target - self.pos).length()
            if self._patrol_change_timer <= 0 or dist_to_target < 20.0:
                self._patrol_change_timer = random.uniform(0.6, 1.4)
                self._choose_new_patrol_target()

            desired_dir = self._patrol_target - self.pos
        else:
            desired_dir = to_player

        # Turning constraint + dynamic turning advantage when the player is actively turning.
        turn_rate_deg = self.base_turn_rate_deg
        if self.state == CopState.PURSUE and player_is_turning:
            # Roughly 10%-15% faster than the player's base turn speed.
            # Apply on top of the current difficulty scaling.
            turn_rate_deg = (self.player_base_turn_rate_deg * random.uniform(1.10, 1.15)) * (
                self.base_turn_rate_deg / self.player_base_turn_rate_deg
            )

        self._rotate_heading_towards(desired_dir, dt, turn_rate_deg=turn_rate_deg)

        if self.state == CopState.PURSUE:
            speed = self.pursue_speed

            # Sprint if the gap is large (aggressive closing behavior).
            if dist > 400.0:
                speed *= 1.25

            # Arrival steering: avoid overshooting the player by drastically reducing speed close-in.
            slow_radius = 50.0
            if dist < slow_radius:
                # Cubic falloff produces very strong slowdown near the bumper.
                speed *= (dist / slow_radius) ** 3.0

        else:
            speed = self.patrol_speed

        desired_vel = pygame.math.Vector2(self._heading_dir) * speed

        # Acceleration smoothing (instead of instantly snapping velocity).
        lerp = min(1.0, float(self.accel_lerp_per_second) * float(dt))
        self.vel += (desired_vel - self.vel) * lerp

        self.pos += self.vel * dt

        # Keep on screen for prototype
        self.pos.x = max(0, min(SCREEN_WIDTH, self.pos.x))
        self.pos.y = max(0, min(SCREEN_HEIGHT, self.pos.y))
        self.rect.center = (round(self.pos.x), round(self.pos.y))
        self._update_sprite_rotation(self._heading_dir)

    def resolve_collision_with_player(self, player) -> None:
        """
        Lock down collision physics.
        If the cop overlaps the player:
        - Push the cop out along the collision normal (solid body separation).
        - Immediately set player velocity to 0.
        - Immediately add stress (+15).
        - Stop the cop so it doesn't fly around.
        """
        if not pygame.sprite.collide_rect_ratio(0.55)(self, player):
            return

        delta = self.pos - player.pos
        if delta.length_squared() < 0.0001:
            delta = pygame.math.Vector2(1.0, 0.0)

        normal = delta.normalize()
        min_dist = (self.rect.width * 0.5) + (player.rect.width * 0.5)
        dist = delta.length()
        overlap = max(0.0, min_dist - dist)

        # Move cop out along collision normal and stop velocity.
        self.pos += normal * (overlap + 1.0)
        self.rect.center = (round(self.pos.x), round(self.pos.y))
        self.vel.update(0, 0)

        # Solid-wall effect on player.
        player.vel.update(0, 0)

