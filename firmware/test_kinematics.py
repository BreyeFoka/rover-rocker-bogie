"""Checks for the steering maths. Runs anywhere: python3 test_kinematics.py"""

import math
import unittest

import kinematics as k


class Kinematics(unittest.TestCase):
    def test_straight(self):
        cmds = k.drive(0.8, 0.0)
        for c in cmds.values():
            self.assertEqual(c.angle_deg, 0.0)
            self.assertAlmostEqual(c.speed, 0.8)

    def test_middle_wheels_never_steer(self):
        for cmds in (k.drive(1, 1), k.drive(-0.5, -0.7), k.spin(1), k.spin(-0.3)):
            self.assertEqual(cmds["ML"].angle_deg, 0.0)
            self.assertEqual(cmds["MR"].angle_deg, 0.0)

    def test_left_turn_forward(self):
        c = k.drive(1.0, 1.0)  # tightest left turn, R = 250 mm
        self.assertGreater(c["FL"].angle_deg, c["FR"].angle_deg)  # inner wheel steers more
        self.assertGreater(c["FR"].angle_deg, 0)                 # fronts nose left
        self.assertLess(c["RL"].angle_deg, 0)                    # rears steer opposite
        self.assertAlmostEqual(c["FL"].angle_deg, math.degrees(math.atan2(110, 150)), places=6)
        self.assertGreater(c["MR"].speed, c["ML"].speed)         # outer side faster
        self.assertTrue(all(w.speed > 0 for w in c.values()))
        self.assertAlmostEqual(max(abs(w.speed) for w in c.values()), 1.0)

    def test_right_turn_mirrors_left(self):
        left, right = k.drive(0.6, 0.5), k.drive(0.6, -0.5)
        for a, b in (("FL", "FR"), ("ML", "MR"), ("RL", "RR")):
            self.assertAlmostEqual(left[a].angle_deg, -right[b].angle_deg)
            self.assertAlmostEqual(left[a].speed, right[b].speed)

    def test_reverse_keeps_angles_flips_speed(self):
        fwd, rev = k.drive(0.5, 0.4), k.drive(-0.5, 0.4)
        for n in fwd:
            self.assertAlmostEqual(fwd[n].angle_deg, rev[n].angle_deg)
            self.assertAlmostEqual(fwd[n].speed, -rev[n].speed)

    def test_spin_ccw(self):
        c = k.spin(1.0)
        # Left side rolls backward, right side forward.
        self.assertLess(c["ML"].speed, 0)
        self.assertGreater(c["MR"].speed, 0)
        # Corner wheels sit square to the centre: |angle| = atan(dx/dy).
        self.assertAlmostEqual(abs(c["FL"].angle_deg), math.degrees(math.atan2(110, 100)), places=6)
        for n in ("FL", "FR", "RL", "RR"):
            self.assertLessEqual(abs(c[n].angle_deg), 60)

    def test_angles_within_servo_range(self):
        for s in (-1, -0.3, 0.3, 1):
            for t in (-1, -0.5, 0.5, 1):
                for c in k.drive(s, t).values():
                    self.assertLessEqual(abs(c.angle_deg), 60)


if __name__ == "__main__":
    unittest.main()
