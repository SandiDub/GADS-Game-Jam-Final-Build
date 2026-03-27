import pygame

from settings import IDLE_COAST_SPEED, SCREEN_HEIGHT, SCREEN_WIDTH


class EndlessHighway:
    """
    Simple endless-road illusion: scrolling dark background + white lane dividers.

    base_scroll_speed represents coasting speed. When the player accelerates,
    the scroll rate increases to simulate higher speed.
    """

    def __init__(self, *, base_scroll_speed: float = IDLE_COAST_SPEED) -> None:
        self.base_scroll_speed = float(base_scroll_speed)

        self.scroll_offset = 0.0

        # Lane divider tuning (dashed vertical lines).
        self.lane_x = SCREEN_WIDTH * 0.5
        self.lane_width = 8
        self.dash_height = 46
        self.dash_spacing = 86

        self.bg_color = (30, 30, 30)  # dark grey
        self.lane_color = (230, 230, 230)  # near-white

    def update(self, dt: float, player_is_accelerating: bool, player_is_reversing: bool) -> None:
        # If reversing, lane dividers stop scrolling.
        if player_is_reversing:
            speed = 0.0
        else:
            speed = self.base_scroll_speed * (2.5 if player_is_accelerating else 1.0)
        self.scroll_offset += speed * max(0.0, float(dt))
        # Keep values bounded.
        self.scroll_offset %= float(self.dash_spacing)

    def draw(self, surface: pygame.Surface) -> None:
        # Draw dashed lane divider segments over an existing background.
        shift = self.scroll_offset % self.dash_spacing
        x0 = int(self.lane_x - self.lane_width // 2)

        # Range slightly larger than screen to avoid edge gaps.
        y = -self.dash_height - shift
        while y < SCREEN_HEIGHT + self.dash_height:
            pygame.draw.rect(
                surface,
                self.lane_color,
                pygame.Rect(x0, int(y), self.lane_width, self.dash_height),
            )
            y += self.dash_spacing

