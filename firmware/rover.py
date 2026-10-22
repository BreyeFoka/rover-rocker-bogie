"""Rover controller: turns drive commands into wheel angles and speeds.

A background loop runs at config.LOOP_HZ and handles the safety rules:
stop when commands stop arriving (watchdog), stop driving forward into
obstacles, ramp speed smoothly, and let the wheels finish steering before
driving after a big change (e.g. switching to spin mode).
"""

import threading
import time

import config
import kinematics


class Rover:
    def __init__(self, hardware):
        self.hw = hardware
        self._lock = threading.Lock()
        self._cmd = {"mode": "drive", "speed": 0.0, "turn": 0.0}
        self._cmd_time = 0.0
        self._speed = 0.0                      # ramped speed actually applied
        self._angles = {n: 0.0 for n in config.SERVOS}
        self._settle_until = 0.0
        self.distance = None
        self.blocked = False
        self._running = False

    # --- public API (thread-safe) ---
    def command(self, mode="drive", speed=0.0, turn=0.0):
        mode = mode if mode in ("drive", "spin") else "drive"
        with self._lock:
            self._cmd = {"mode": mode, "speed": float(speed), "turn": float(turn)}
            self._cmd_time = time.monotonic()

    def stop(self):
        self.command("drive", 0.0, 0.0)

    def status(self):
        with self._lock:
            return {
                "mode": self._cmd["mode"],
                "speed": round(self._speed, 3),
                "steer": {n: round(a, 1) for n, a in self._angles.items()},
                "distance_m": self.distance,
                "blocked": self.blocked,
                "simulated": self.hw.simulated,
            }

    def start(self):
        self._running = True
        threading.Thread(target=self._loop, daemon=True).start()

    def shutdown(self):
        self._running = False
        self.hw.stop()

    # --- control loop ---
    def _loop(self):
        dt = 1.0 / config.LOOP_HZ
        while self._running:
            t0 = time.monotonic()
            self._step(dt)
            time.sleep(max(0.0, dt - (time.monotonic() - t0)))

    def _step(self, dt):
        now = time.monotonic()
        with self._lock:
            cmd = dict(self._cmd)
            fresh = now - self._cmd_time < config.WATCHDOG_S
        if not fresh:
            cmd["speed"] = 0.0
            cmd["turn"] = 0.0 if cmd["mode"] == "drive" else cmd["turn"]

        self.distance = self.hw.distance_m()
        target = cmd["speed"]
        self.blocked = (
            cmd["mode"] == "drive"
            and target > 0
            and self.distance is not None
            and self.distance < config.STOP_DISTANCE_M
        )
        if self.blocked:
            target = 0.0

        # Ramp speed so the rover doesn't jerk or brown out the battery.
        step = config.ACCEL_PER_S * dt
        self._speed += max(-step, min(step, target - self._speed))

        if cmd["mode"] == "spin":
            wheels = kinematics.spin(self._speed)
            if abs(self._speed) < 1e-3:  # keep wheels in spin pose while stopped
                wheels = kinematics.spin(1e-3 if cmd["speed"] >= 0 else -1e-3)
                for w in wheels.values():
                    w.speed = 0.0
        else:
            wheels = kinematics.drive(self._speed, cmd["turn"])

        # Steering first; hold motors while wheels swing a long way.
        biggest = 0.0
        for name in config.SERVOS:
            angle = wheels[name].angle_deg
            biggest = max(biggest, abs(angle - self._angles[name]))
            self._angles[name] = angle
            self.hw.set_steer(name, angle)
        if biggest > config.STEER_SETTLE_DEG:
            self._settle_until = now + config.STEER_SETTLE_S

        if now < self._settle_until:
            self.hw.stop()
        else:
            for name, w in wheels.items():
                self.hw.set_motor(name, w.speed)
