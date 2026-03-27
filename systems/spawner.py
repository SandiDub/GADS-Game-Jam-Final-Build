from __future__ import annotations

import random

import pygame

from entities.cop import Cop
from entities.civilian import Civilian
from entities.pickups import FuelPickup, WaterPickup
from settings import SCREEN_HEIGHT, SCREEN_WIDTH


class Spawner:
    def __init__(
        self,
        *,
        civilian_surface: pygame.Surface,
        cop_surface: pygame.Surface,
    ) -> None:
        self._civilian_surface = civilian_surface
        self._cop_surface = cop_surface
        self.reset()

    def reset(self) -> None:
        # Dynamic schedules use absolute game time (elapsed_game_time).
        self.max_cops = 2
        self._cop_spawn_cooldown = 0.0

        # Pickups: high frequency (roughly 2–3× faster pacing than the prior tuning).
        base0 = self._baseline_pickup_interval_at(0.0)
        self.next_water_spawn_time = max(0.35, random.uniform(0.5, 1.2))
        self.next_fuel_spawn_time = max(0.9, base0 * 0.35 + random.uniform(0.8, 1.8))

        # Civilian traffic: start later and stay sparser.
        self.next_civilian_spawn_time = 8.0

        # Cop waves (max cop count increases).
        # Swarm: add more cops very frequently.
        # De-clutter: reduce cop spawn rate by 30% (longer intervals).
        self.next_max_cop_time = random.uniform(19.5, 26.0)

    def _baseline_pickup_interval_at(self, elapsed_game_time: float) -> float:
        # Lower baseline so fuel/water schedules stay snappy as difficulty ramps.
        level = int(max(0.0, float(elapsed_game_time)) // 60.0)
        return 2.0 + 1.0 * level

    def _civilian_interval_at(self, elapsed_game_time: float) -> float:
        minutes = max(0.0, float(elapsed_game_time)) / 60.0
        base = 3.0 - 1.2 * minutes
        # ~2× longer gaps vs previous; higher floor so the road stays readable.
        return max(1.55, base * 1.45 * 2.05)

    def _spawn_pickup_ahead(self, player, pickup_type: str) -> pygame.math.Vector2:
        # Pickup spawn locations fix:
        # - X uses absolute boundaries: random.randint(50, SCREEN_WIDTH - 50)
        # - If road is scrolling, spawn off-screen at y=-50 so pickups scroll down.
        x = random.randint(50, SCREEN_WIDTH - 50)
        y = -50.0
        return pygame.math.Vector2(float(x), float(y))

    def _spawn_water_ahead(self, player, water_pickups: pygame.sprite.Group) -> None:
        pos = self._spawn_pickup_ahead(player, pickup_type="water")
        water_pickups.add(WaterPickup(pos))

    def _spawn_fuel_ahead(self, player, fuel_pickups: pygame.sprite.Group) -> None:
        pos = self._spawn_pickup_ahead(player, pickup_type="fuel")
        fuel_pickups.add(FuelPickup(pos))

    def _spawn_civilian_top(self, civilians: pygame.sprite.Group) -> None:
        x = random.uniform(0.0, float(SCREEN_WIDTH))
        y = -80.0
        civilians.add(
            Civilian(pygame.math.Vector2(x, y), civilian_surface=self._civilian_surface),
        )

    def _spawn_cop_near_edges(self, player_pos: pygame.math.Vector2, cops: pygame.sprite.Group) -> None:
        # Spawn cops on an edge, reasonably far from the player.
        margin = 60.0
        attempts = 0

        while attempts < 12:
            attempts += 1
            edge = random.choice(["top", "bottom", "left", "right"])
            x = random.uniform(margin, SCREEN_WIDTH - margin)
            y = random.uniform(margin, SCREEN_HEIGHT - margin)

            if edge == "top":
                y = margin
            elif edge == "bottom":
                y = SCREEN_HEIGHT - margin
            elif edge == "left":
                x = margin
            else:
                x = SCREEN_WIDTH - margin

            spawn_pos = pygame.math.Vector2(x, y)
            if (spawn_pos - player_pos).length() > 250.0:
                cops.add(Cop(spawn_pos, cop_surface=self._cop_surface))
                return

        # Fallback if constraints are too tight.
        cops.add(Cop(pygame.math.Vector2(margin, margin), cop_surface=self._cop_surface))

    def update(
        self,
        dt: float,
        player,
        cops: pygame.sprite.Group,
        fuel_pickups: pygame.sprite.Group,
        water_pickups: pygame.sprite.Group,
        civilians: pygame.sprite.Group,
        elapsed_game_time: float,
    ) -> None:
        dt = max(0.0, float(dt))

        # Water pickups: frequent spawns (~2–3× faster than previous long-gap tuning).
        while float(elapsed_game_time) >= self.next_water_spawn_time:
            self._spawn_water_ahead(player, water_pickups)
            base = self._baseline_pickup_interval_at(self.next_water_spawn_time)
            interval = max(0.35, base * 0.42 + random.uniform(0.25, 0.85))
            self.next_water_spawn_time += interval

        # Fuel pickups: short waits between canisters.
        while float(elapsed_game_time) >= self.next_fuel_spawn_time:
            self._spawn_fuel_ahead(player, fuel_pickups)
            base = self._baseline_pickup_interval_at(self.next_fuel_spawn_time)
            interval = max(0.6, (base + 2.5) * 0.52 + random.uniform(0.35, 0.95))
            self.next_fuel_spawn_time += interval

        # Civilian traffic: dynamic timer gets faster over time.
        while float(elapsed_game_time) >= self.next_civilian_spawn_time:
            self._spawn_civilian_top(civilians)
            self.next_civilian_spawn_time += self._civilian_interval_at(elapsed_game_time)

        # Update dynamic max-cop schedule.
        while float(elapsed_game_time) >= self.next_max_cop_time:
            self.max_cops += 1
            # Swarm: new max cop arrives every 15-20 seconds.
            self.next_max_cop_time += random.uniform(15.0, 20.0)

        # Actually spawn cops up to the allowed max_cops.
        if len(cops) < self.max_cops:
            self._cop_spawn_cooldown -= dt
            if self._cop_spawn_cooldown <= 0.0:
                # De-clutter: reduce cop spawn rate by 30% => longer delays.
                self._cop_spawn_cooldown = random.uniform(1.3, 3.25)
                self._spawn_cop_near_edges(pygame.math.Vector2(player.pos), cops)

