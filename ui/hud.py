import pygame

from settings import SCREEN_WIDTH

FUEL_UI_PATH = "assets/images/fuel_UI.jpg"
STRESS_UI_PATH = "assets/images/Stress_UI.jpg"


class HUD:
    def __init__(self, fuel_img: pygame.Surface, stress_img: pygame.Surface) -> None:
        self.ui_width = 300
        self.ui_height = 80
        self.margin = 16

        self.fuel_img = fuel_img
        self.stress_img = stress_img

        self.fuel_pos = (self.margin, self.margin)
        self.stress_pos = (SCREEN_WIDTH - self.ui_width - self.margin, self.margin)
        self.empty_color = (0x22, 0x22, 0x22)

    def draw(
        self,
        surface: pygame.Surface,
        *,
        current_fuel: float,
        max_fuel: float,
        current_stress: float,
        max_stress: float = 100.0,
    ) -> None:
        # Fuel decreases right-to-left by cropping less of the left-anchored image.
        fuel_ratio = 0.0 if max_fuel <= 0 else max(0.0, min(1.0, current_fuel / max_fuel))
        fuel_fill_w = int(self.ui_width * fuel_ratio)

        # Stress increases left-to-right.
        stress_ratio = 0.0 if max_stress <= 0 else max(0.0, min(1.0, current_stress / max_stress))
        stress_fill_w = int(self.ui_width * stress_ratio)

        # Backing casing
        pygame.draw.rect(surface, self.empty_color, pygame.Rect(*self.fuel_pos, self.ui_width, self.ui_height))
        pygame.draw.rect(surface, self.empty_color, pygame.Rect(*self.stress_pos, self.ui_width, self.ui_height))

        # Dynamic cropped draw
        if fuel_fill_w > 0:
            surface.blit(
                self.fuel_img,
                self.fuel_pos,
                area=pygame.Rect(0, 0, fuel_fill_w, self.ui_height),
            )
        if stress_fill_w > 0:
            surface.blit(
                self.stress_img,
                self.stress_pos,
                area=pygame.Rect(0, 0, stress_fill_w, self.ui_height),
            )
