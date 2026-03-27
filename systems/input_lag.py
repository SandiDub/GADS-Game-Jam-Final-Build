from __future__ import annotations

import random
from collections import deque


def _clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else hi if v > hi else v


class InputLag:
    """
    Converts immediate inputs into delayed/jittered controls based on stress.
    - stress > 50: adds a small frame delay (sticky steering feel)
    - stress > 80: adds random steering jitter (panic)
    """

    def __init__(self) -> None:
        self._queue: deque[tuple[float, float]] = deque()
        self._last_delay_frames: int = 0

    def reset(self) -> None:
        self._queue.clear()
        self._last_delay_frames = 0

    def process(
        self,
        raw_steer: float,
        raw_throttle: float,
        stress_level: float,
        fuel_critical: bool = False,
    ) -> tuple[float, float]:
        stress = float(stress_level)

        delay_frames = 0
        if stress > 50.0:
            delay_frames = 3  # subtle but noticeable at 60fps
        if stress > 70.0:
            delay_frames = 5

        # Critical fuel makes the vehicle feel "worse" to control (sticky inputs)
        if fuel_critical:
            delay_frames = max(delay_frames, 6)

        # If delay regime changes, reset so it feels responsive rather than "snapping"
        if delay_frames != self._last_delay_frames:
            self._queue.clear()
            self._last_delay_frames = delay_frames

        if delay_frames <= 0:
            steer, throttle = raw_steer, raw_throttle
        else:
            self._queue.append((raw_steer, raw_throttle))
            while len(self._queue) > delay_frames + 1:
                self._queue.popleft()
            steer, throttle = self._queue[0]

        if stress > 80.0:
            jitter = random.uniform(-0.35, 0.35)
            steer = _clamp(steer + jitter, -1.0, 1.0)

        return steer, throttle

