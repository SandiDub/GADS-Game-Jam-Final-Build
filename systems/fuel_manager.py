class FuelManager:
    """
    Tracks fuel_level in [0..start_fuel].

    Fuel does NOT drain automatically. Fuel is consumed only when the player
    is actively accelerating (W/UP held).
    """

    def __init__(self, *, start_fuel: float = 150.0, drive_seconds: float = 45.0):
        self.start_fuel = float(start_fuel)
        self.fuel_level: float = float(start_fuel)
        # Fuel burns only while accelerating, so treat this as the "accelerating drain" rate.
        # Chaos curve: burn faster by ~25% when accelerating.
        self._burn_per_second: float = (self.start_fuel / max(0.01, float(drive_seconds))) * 1.25

    def add_fuel(self, amount: float) -> None:
        amount = max(0.0, float(amount))
        self.fuel_level = min(self.start_fuel, self.fuel_level + amount)

    def burn_fuel(self, dt: float) -> None:
        """
        Consume fuel based on elapsed time while accelerating.
        """
        dt = max(0.0, float(dt))
        burn = self._burn_per_second * dt
        self.fuel_level = max(0.0, self.fuel_level - burn)

    def reset(self) -> None:
        self.fuel_level = float(self.start_fuel)
