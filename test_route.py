import unittest
from math import cos, sin, hypot
from controllers.square.route import GOALS, LIMIT, TOLERANCE, command


def simulate(scale):
    x, y, yaw = -0.2, -0.2, 0.0
    n = 0
    dt = 0.016
    for tick in range(int(LIMIT / dt)):
        a, b, reached = command(x, y, yaw, GOALS[n])
        if reached:
            n += 1
            if n == 4:
                break
        v = (a + b) * 0.02 * scale / 2
        x += dt * v * cos(yaw)
        y += dt * v * sin(yaw)
        yaw += dt * (b - a) * 0.02 * scale / 0.052
    return n, (tick + 1) * dt, hypot(x + 0.2, y + 0.2)


class TestRoute(unittest.TestCase):
    def test_square(self):
        for scale in (0.85, 1.0, 1.15):
            n, seconds, error = simulate(scale)
            self.assertEqual(n, 4)
            self.assertLess(seconds, LIMIT)
            self.assertLessEqual(error, TOLERANCE)

    def test_stalled(self):
        self.assertEqual(simulate(0)[0], 0)

    def test_turn(self):
        a, b, done = command(0, 0, 0, (0, 1))
        self.assertTrue(a < 0 < b and not done)


if __name__ == "__main__":
    unittest.main()
