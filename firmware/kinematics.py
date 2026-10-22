"""Steering geometry for a 6-wheel rover with 4 steerable corners.

Every manoeuvre is a rotation about a centre point. The middle wheels can't
steer, so that centre always sits on the line through them (x = middle-wheel x):
  - drive: centre far to the side (Ackermann turn; infinitely far = straight)
  - spin:  centre in the middle of the rover (turn on the spot)
Each wheel is then pointed square to its line from the centre, and spun at a
speed proportional to its distance from it.
"""

import math
from dataclasses import dataclass

import config


@dataclass
class WheelCmd:
    angle_deg: float  # steering angle, positive = nose to the left
    speed: float      # -1..1, positive = rolling forward along the wheel's heading


def _clamp(v, lo, hi):
    return max(lo, min(hi, v))


def _middle_x(wheels):
    xs = {x for (x, _y, steer) in wheels.values() if not steer}
    return xs.pop() if len(xs) == 1 else 0.0


def about_centre(cx, cy, omega_sign, magnitude, wheels=None):
    """Wheel commands for rotating about (cx, cy).

    omega_sign: +1 counter-clockwise (seen from above), -1 clockwise.
    magnitude: 0..1, speed of the fastest wheel.
    """
    wheels = wheels or config.WHEELS
    radii = {}
    for name, (x, y, _s) in wheels.items():
        radii[name] = (x - cx, y - cy)
    r_max = max(math.hypot(*r) for r in radii.values()) or 1.0

    cmds = {}
    for name, (rx, ry) in radii.items():
        # Velocity of a point for CCW rotation is (-ry, rx).
        heading = math.degrees(math.atan2(rx, -ry))
        if omega_sign < 0:
            heading += 180.0
        heading = (heading + 180.0) % 360.0 - 180.0  # -> [-180, 180)
        direction = 1.0
        if heading > 90.0:
            heading -= 180.0
            direction = -1.0
        elif heading < -90.0:
            heading += 180.0
            direction = -1.0
        if abs(heading) < 1e-9:
            heading = 0.0
        speed = direction * magnitude * math.hypot(rx, ry) / r_max
        cmds[name] = WheelCmd(heading, speed)
    return cmds


def drive(speed, turn, wheels=None):
    """Car-style driving. speed -1..1 (forward +), turn -1..1 (left +)."""
    wheels = wheels or config.WHEELS
    speed = _clamp(speed, -1.0, 1.0)
    turn = _clamp(turn, -1.0, 1.0)
    if abs(turn) < 0.02:
        return {n: WheelCmd(0.0, speed) for n in wheels}
    radius = config.MIN_TURN_RADIUS / abs(turn)
    cy = math.copysign(radius, turn)  # centre to the left for a left turn
    # Forward + left turn is counter-clockwise.
    omega_sign = math.copysign(1.0, turn) * (1.0 if speed >= 0 else -1.0)
    cmds = about_centre(_middle_x(wheels), cy, omega_sign, abs(speed), wheels)
    if abs(speed) < 1e-6:  # standing still: still point the wheels
        for c in cmds.values():
            c.speed = 0.0
    return cmds


def spin(rate, wheels=None):
    """Turn on the spot. rate -1..1, positive = counter-clockwise (left)."""
    wheels = wheels or config.WHEELS
    rate = _clamp(rate, -1.0, 1.0)
    cmds = about_centre(_middle_x(wheels), 0.0, 1.0 if rate >= 0 else -1.0, abs(rate), wheels)
    return cmds
