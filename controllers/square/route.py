from math import atan2, cos, hypot, sin

GOALS = [(0.2, -0.2), (0.2, 0.2), (-0.2, 0.2), (-0.2, -0.2)]
TOLERANCE = 0.015
LIMIT = 45.0


def command(x, y, yaw, goal):
    dx, dy = goal[0] - x, goal[1] - y
    distance = hypot(dx, dy)
    if distance <= 0.010:
        return 0.0, 0.0, True
    angle = atan2(dy, dx) - yaw
    error = atan2(sin(angle), cos(angle))
    turn = max(-2.5, min(2.5, 6 * error))
    speed = min(4.0, 90 * distance) if abs(error) < 0.12 else 0
    return speed - turn, speed + turn, False
