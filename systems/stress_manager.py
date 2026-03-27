class StressManager:
    """
    Stress rises based on proximity to cops and decreases when the player is clear.

    The intent is:
    - If a cop is within 300px, stress increases faster when the cop is closer.
    - If no cop is within 300px, stress decreases slowly.
    """

    def __init__(self) -> None:
        self.stress_level: float = 0.0  # 0..100

        # Tuning knobs (prototype defaults)
        self.proximity_radius: float = 300.0
        # Reduced by 60% to slow game-over pacing.
        self.max_increase_per_second: float = 8.0
        self.slow_decrease_per_second: float = 3.0

    def update_proximity_stress(self, distance_to_nearest_cop: float, dt: float) -> None:
        dt = max(0.0, float(dt))
        dist = float(distance_to_nearest_cop)

        if dist <= self.proximity_radius:
            # dist=0 => factor=1.0, dist=300 => factor=0.0
            proximity_factor = (self.proximity_radius - max(0.0, dist)) / self.proximity_radius
            increase = self.max_increase_per_second * proximity_factor * dt
            self.stress_level = min(100.0, self.stress_level + increase)
        else:
            # No nearby cops: stress bleeds off slowly
            decrease = self.slow_decrease_per_second * dt
            self.stress_level = max(0.0, self.stress_level - decrease)

    def relieve_stress(self, amount: float) -> None:
        amount = max(0.0, float(amount))
        self.stress_level = max(0.0, self.stress_level - amount)

    def add_stress(self, amount: float) -> None:
        amount = max(0.0, float(amount))
        self.stress_level = min(100.0, self.stress_level + amount)

    def reset(self) -> None:
        self.stress_level = 0.0
