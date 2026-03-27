"""Per-pixel chroma cleanup for AI-generated sprites (green-screen halos)."""

from __future__ import annotations

import pygame


def remove_green_halo(image: pygame.Surface) -> pygame.Surface:
    """
    Walk every pixel; if it is "mostly green" (screen matte / compression fringe),
    set it to fully transparent (0, 0, 0, 0).

    Uses per-pixel alpha — callers should load with .convert_alpha() when possible.
    """
    if not (image.get_flags() & pygame.SRCALPHA):
        work = image.convert_alpha()
    else:
        work = image

    w, h = work.get_size()
    for y in range(h):
        for x in range(w):
            c = work.get_at((x, y))
            if c.r < 50 and c.g > 200 and c.b < 50:
                work.set_at((x, y), (0, 0, 0, 0))
    return work
