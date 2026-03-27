SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
TARGET_FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (40, 40, 40)
GREEN = (70, 200, 110)
RED = (220, 60, 60)
BLUE = (80, 160, 255)

# Player car physics (tuned for "tight" arcade handling)
# Units are pixels and seconds.
ACCELERATION = 1400.0
MAX_SPEED = 620.0
REVERSE_MAX_SPEED = 320.0
FRICTION = 6.5  # higher = stops sooner
TURN_SPEED = 200.0  # degrees/sec at high speed
TURN_SPEED_MIN = 70.0  # degrees/sec when nearly stopped

# Idle coasting / fuel-empty behavior
IDLE_COAST_SPEED = 170.0  # slow forward speed when not accelerating
COAST_FRICTION = 2.3  # friction when coasting (less than FRICTION)

# When fuel is empty, stress increases rapidly as the player cannot accelerate.
FUEL_EMPTY_STRESS_RATE = 22.0  # stress points per second

# Placeholder car sprite size
CAR_WIDTH = 42
CAR_HEIGHT = 76
