import os
import sys
import math

import pygame


def resource_path(relative_path: str) -> str:
    """Absolute path to resource — dev cwd or PyInstaller extract folder (_MEIPASS)."""
    try:
        base_path = sys._MEIPASS  # type: ignore[attr-defined]
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path.replace("/", os.sep))


from entities.cop import COP_IMAGE_PATH, COP_WIDTH, Cop, SPRITE_ZOOM as COP_SPRITE_ZOOM
from entities.civilian import CIVILIAN_IMAGE_PATH, SPRITE_ZOOM as CIVILIAN_SPRITE_ZOOM
from entities.pickups import (
    CHROMA_KEY,
    CHROMA_TOL,
    DEFAULT_PICKUP_SIZE,
    FUEL_PICKUP_IMAGE_PATH,
    WATER_PICKUP_IMAGE_PATH,
    _hard_chroma_key,
    _scale_to_width_preserving_aspect as scale_pickup_width,
    set_cached_pickup_surfaces,
)
from entities.player import (
    PLAYER_IMAGE_PATH,
    SPRITE_ZOOM as PLAYER_SPRITE_ZOOM,
    Player,
    remove_green_halo,
    _scale_to_width_preserving_aspect,
)
from image_cleaning import remove_green_halo as ui_remove_green_halo
from settings import CAR_WIDTH, SCREEN_HEIGHT, SCREEN_WIDTH, TARGET_FPS, WHITE
from systems.input_lag import InputLag
from systems.fuel_manager import FuelManager
from systems.spawner import Spawner
from systems.stress_manager import StressManager
from systems.environment import EndlessHighway
from ui.hud import FUEL_UI_PATH, HUD, STRESS_UI_PATH

TITLE_IMAGE_PATH = "assets/images/Passenger_Panic.png"
ROAD_BG_PATH = "assets/images/road_background.jpg"

STATE_MENU = "MENU"
STATE_PLAYING = "PLAYING"
STATE_GAME_OVER = "GAME_OVER"

# Final, ready-to-draw surfaces (filled once in preload_assets).
ASSETS: dict[str, pygame.Surface] = {}


def preload_assets() -> None:
    """Load, process, and scale all art once before the game loop."""
    ASSETS.clear()

    ui_w, ui_h = 300, 80

    # --- Cars: dominantly-green removal on full-res sources, then scale once. ---
    try:
        pr = pygame.image.load(resource_path(PLAYER_IMAGE_PATH)).convert_alpha()
        ASSETS["player"] = _scale_to_width_preserving_aspect(
            remove_green_halo(pr), int(CAR_WIDTH * PLAYER_SPRITE_ZOOM)
        )
    except Exception:
        fb = pygame.Surface((CAR_WIDTH, 76), pygame.SRCALPHA)
        fb.fill((70, 130, 255, 255))
        ASSETS["player"] = _scale_to_width_preserving_aspect(
            remove_green_halo(fb), int(CAR_WIDTH * PLAYER_SPRITE_ZOOM)
        )

    try:
        cr = pygame.image.load(resource_path(COP_IMAGE_PATH)).convert_alpha()
        ASSETS["cop"] = _scale_to_width_preserving_aspect(remove_green_halo(cr), COP_WIDTH)
    except Exception:
        fb = pygame.Surface((COP_WIDTH, int(60 * COP_SPRITE_ZOOM)), pygame.SRCALPHA)
        fb.fill((220, 60, 60, 255))
        ASSETS["cop"] = _scale_to_width_preserving_aspect(remove_green_halo(fb), COP_WIDTH)

    try:
        civ_raw = pygame.image.load(resource_path(CIVILIAN_IMAGE_PATH)).convert_alpha()
        civ_scaled = _scale_to_width_preserving_aspect(
            remove_green_halo(civ_raw), int(CAR_WIDTH * 1.2 * CIVILIAN_SPRITE_ZOOM)
        )
        ASSETS["civilian"] = pygame.transform.rotate(civ_scaled, 90)
    except Exception:
        fb = pygame.Surface((CAR_WIDTH, 76), pygame.SRCALPHA)
        fb.fill((160, 160, 160, 255))
        civ_scaled = _scale_to_width_preserving_aspect(
            remove_green_halo(fb), int(CAR_WIDTH * 1.2 * CIVILIAN_SPRITE_ZOOM)
        )
        ASSETS["civilian"] = pygame.transform.rotate(civ_scaled, 90)

    # --- Pickups: same chroma pipeline as before (no remove_green_halo on sprites). ---
    try:
        img = pygame.image.load(resource_path(FUEL_PICKUP_IMAGE_PATH)).convert_alpha()
        img.set_colorkey(CHROMA_KEY)
        img = _hard_chroma_key(img, key_rgb=CHROMA_KEY, tol=CHROMA_TOL)
        ASSETS["fuel_pickup"] = scale_pickup_width(img, DEFAULT_PICKUP_SIZE)
    except Exception:
        fb = pygame.Surface((DEFAULT_PICKUP_SIZE, DEFAULT_PICKUP_SIZE), pygame.SRCALPHA)
        fb.fill((70, 200, 110, 255))
        ASSETS["fuel_pickup"] = scale_pickup_width(fb, DEFAULT_PICKUP_SIZE)

    try:
        img = pygame.image.load(resource_path(WATER_PICKUP_IMAGE_PATH)).convert_alpha()
        img.set_colorkey(CHROMA_KEY)
        img = _hard_chroma_key(img, key_rgb=CHROMA_KEY, tol=CHROMA_TOL)
        ASSETS["water_pickup"] = scale_pickup_width(img, DEFAULT_PICKUP_SIZE)
    except Exception:
        fb = pygame.Surface((DEFAULT_PICKUP_SIZE, DEFAULT_PICKUP_SIZE), pygame.SRCALPHA)
        fb.fill((80, 160, 255, 255))
        ASSETS["water_pickup"] = scale_pickup_width(fb, DEFAULT_PICKUP_SIZE)

    set_cached_pickup_surfaces(ASSETS["fuel_pickup"], ASSETS["water_pickup"])

    # --- HUD (match prior pixel clean + 300×80). ---
    fu = pygame.image.load(resource_path(FUEL_UI_PATH)).convert_alpha()
    ui_remove_green_halo(fu)
    ASSETS["fuel_ui"] = pygame.transform.scale(fu, (ui_w, ui_h))

    su = pygame.image.load(resource_path(STRESS_UI_PATH)).convert_alpha()
    ui_remove_green_halo(su)
    ASSETS["stress_ui"] = pygame.transform.scale(su, (ui_w, ui_h))

    # --- Fullscreen menu title. ---
    title = pygame.image.load(resource_path(TITLE_IMAGE_PATH)).convert_alpha()
    ASSETS["title"] = pygame.transform.scale(title, (SCREEN_WIDTH, SCREEN_HEIGHT))

    # --- Road: display-format blit (fast full-screen). ---
    road = pygame.image.load(resource_path(ROAD_BG_PATH)).convert()
    ASSETS["road_bg"] = pygame.transform.scale(road, (SCREEN_WIDTH, SCREEN_HEIGHT))


def _draw_play_scene(
    screen: pygame.Surface,
    *,
    road_bg: pygame.Surface,
    highway: EndlessHighway,
    fuel_pickups: pygame.sprite.Group,
    water_pickups: pygame.sprite.Group,
    civilians: pygame.sprite.Group,
    cops: pygame.sprite.Group,
    player_group: pygame.sprite.Group,
    hud: HUD,
    fuel_manager: FuelManager,
    stress_manager: StressManager,
) -> None:
    # 1) Static background first.
    screen.blit(road_bg, (0, 0))
    # 2) Scrolling dashed lane overlay.
    highway.draw(screen)
    # 3) World sprites.
    fuel_pickups.draw(screen)
    water_pickups.draw(screen)
    civilians.draw(screen)
    cops.draw(screen)
    player_group.draw(screen)
    # 4) Dynamic HUD bars.
    hud.draw(
        screen,
        current_fuel=fuel_manager.fuel_level,
        max_fuel=fuel_manager.start_fuel,
        current_stress=stress_manager.stress_level,
        max_stress=100.0,
    )

def main() -> None:
    pygame.init()
    pygame.display.set_caption("Getaway Driver (Prototype)")

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    preload_assets()

    clock = pygame.time.Clock()
    highway = EndlessHighway()
    hud = HUD(ASSETS["fuel_ui"], ASSETS["stress_ui"])

    title_img = ASSETS["title"]
    road_bg = ASSETS["road_bg"]

    def new_run():
        stress_manager = StressManager()
        fuel_manager = FuelManager()
        input_lag = InputLag()

        player = Player(
            pygame.math.Vector2(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2),
            stress=stress_manager,
            fuel_manager=fuel_manager,
            input_lag=input_lag,
            player_surface=ASSETS["player"],
        )
        player_group = pygame.sprite.Group(player)

        # Start with two cops; spawner scales up over time.
        cops = pygame.sprite.Group(
            Cop(pygame.math.Vector2(180, 180), cop_surface=ASSETS["cop"]),
            Cop(
                pygame.math.Vector2(SCREEN_WIDTH - 180, SCREEN_HEIGHT - 180),
                cop_surface=ASSETS["cop"],
            ),
        )

        fuel_pickups = pygame.sprite.Group()
        water_pickups = pygame.sprite.Group()
        civilians = pygame.sprite.Group()

        spawner = Spawner(
            civilian_surface=ASSETS["civilian"],
            cop_surface=ASSETS["cop"],
        )
        return player, player_group, cops, fuel_pickups, water_pickups, civilians, stress_manager, fuel_manager, spawner

    player, player_group, cops, fuel_pickups, water_pickups, civilians, stress_manager, fuel_manager, spawner = new_run()
    elapsed_game_time = 0.0
    game_state = STATE_MENU
    game_over_reason = "BUSTED!"
    run_start_ticks = 0
    final_survival_time = 0.0
    survival_timer_color = (255, 235, 100)

    running = True
    font_small = pygame.font.Font(None, 36)
    font_big = pygame.font.Font(None, 96)

    while running:
        dt = clock.tick(TARGET_FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            elif event.type == pygame.KEYDOWN and game_state == STATE_MENU:
                # Any key starts playing and resets all runtime objects.
                player, player_group, cops, fuel_pickups, water_pickups, civilians, stress_manager, fuel_manager, spawner = new_run()
                elapsed_game_time = 0.0
                highway.scroll_offset = 0.0
                run_start_ticks = pygame.time.get_ticks()
                game_state = STATE_PLAYING
                game_over_reason = "BUSTED!"
            elif event.type == pygame.KEYDOWN and game_state == STATE_GAME_OVER and event.key == pygame.K_r:
                game_state = STATE_MENU

        if game_state == STATE_PLAYING:
            elapsed_game_time += dt

            # Proximity-based stress update depends on the nearest cop distance.
            if len(cops) > 0:
                nearest = min((cop.pos - player.pos).length() for cop in cops)
            else:
                nearest = float("inf")

            stress_manager.update_proximity_stress(nearest, dt)
            player_group.update(dt)

            for cop in cops.sprites():
                cop.scale_difficulty(elapsed_game_time)
                cop.update(dt, player.pos, player.is_turning)
                cop.resolve_collision_with_player(player)

            # Spawn pickups/cops over time.
            spawner.update(dt, player, cops, fuel_pickups, water_pickups, civilians, elapsed_game_time)

            # Move pickups down the road (scrolling illusion).
            fuel_pickups.update(dt)
            water_pickups.update(dt)

            # Pickup collisions
            for pickup in pygame.sprite.spritecollide(player, fuel_pickups, dokill=False):
                pickup.apply(player)
            for pickup in pygame.sprite.spritecollide(player, water_pickups, dokill=False):
                pickup.apply(player)

            civilians.update(dt)
            player.handle_civilian_collisions(civilians)
            highway.update(dt, player.is_accelerating, player.is_reversing)

            # Game-over conditions.
            if stress_manager.stress_level >= 100.0:
                game_over_reason = "BUSTED!"
                final_survival_time = (pygame.time.get_ticks() - run_start_ticks) / 1000.0
                game_state = STATE_GAME_OVER
            elif fuel_manager.fuel_level <= 0.0:
                game_over_reason = "OUT OF GAS!"
                final_survival_time = (pygame.time.get_ticks() - run_start_ticks) / 1000.0
                game_state = STATE_GAME_OVER

        # Render
        if game_state == STATE_MENU:
            screen.blit(title_img, (0, 0))

            pulse = 0.65 + 0.35 * math.sin(pygame.time.get_ticks() * 0.006)
            txt_color = (
                int(220 * pulse),
                int(220 * pulse),
                int(220 * pulse),
            )
            prompt = font_small.render("Press Any Key to Drive", True, txt_color)
            prompt_rect = prompt.get_rect(center=(SCREEN_WIDTH // 2, int(SCREEN_HEIGHT * 0.70)))
            screen.blit(prompt, prompt_rect)

        elif game_state == STATE_PLAYING:
            _draw_play_scene(
                screen,
                road_bg=road_bg,
                highway=highway,
                fuel_pickups=fuel_pickups,
                water_pickups=water_pickups,
                civilians=civilians,
                cops=cops,
                player_group=player_group,
                hud=hud,
                fuel_manager=fuel_manager,
                stress_manager=stress_manager,
            )
            current_run_s = (pygame.time.get_ticks() - run_start_ticks) / 1000.0
            timer_live = font_small.render(f"Time: {current_run_s:.1f}s", True, WHITE)
            timer_live_rect = timer_live.get_rect(midbottom=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 18))
            screen.blit(timer_live, timer_live_rect)

        elif game_state == STATE_GAME_OVER:
            _draw_play_scene(
                screen,
                road_bg=road_bg,
                highway=highway,
                fuel_pickups=fuel_pickups,
                water_pickups=water_pickups,
                civilians=civilians,
                cops=cops,
                player_group=player_group,
                hud=hud,
                fuel_manager=fuel_manager,
                stress_manager=stress_manager,
            )

            # Semi-transparent black overlay
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))

            reason = font_big.render(game_over_reason, True, WHITE)
            reason_rect = reason.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40))
            screen.blit(reason, reason_rect)

            survived = font_small.render(
                f"Time Survived: {final_survival_time:.1f} Seconds",
                True,
                survival_timer_color,
            )
            survived_rect = survived.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 12))
            screen.blit(survived, survived_rect)

            restart = font_small.render("Press 'R' to Restart", True, WHITE)
            restart_rect = restart.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 64))
            screen.blit(restart, restart_rect)

        pygame.display.flip()

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
