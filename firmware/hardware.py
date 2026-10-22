"""Hardware drivers: PCA9685 (servos + DRV8833 motor inputs) and the HC-SR04P.

On a machine without the Pi libraries (e.g. your laptop) everything falls back
to a simulator, so the web UI and logic can be tested without a rover.
"""

import logging

import config

log = logging.getLogger("hardware")


class _SimPWM:
    def __init__(self):
        self.duty = [0.0] * 16

    def set(self, channel, fraction):
        self.duty[channel] = fraction


class _PCA9685:
    def __init__(self):
        import board
        import busio
        from adafruit_pca9685 import PCA9685

        self._pca = PCA9685(busio.I2C(board.SCL, board.SDA), address=config.PCA9685_ADDRESS)
        self._pca.frequency = config.PWM_FREQ_HZ

    def set(self, channel, fraction):
        self._pca.channels[channel].duty_cycle = int(max(0.0, min(1.0, fraction)) * 0xFFFF)


def _open_pwm():
    try:
        return _PCA9685(), False
    except Exception as e:  # missing libs, I2C off, board not wired
        log.warning("PCA9685 not available (%s): using simulator", e)
        return _SimPWM(), True


class Hardware:
    def __init__(self):
        self.pwm, self.simulated = _open_pwm()
        self._period_us = 1e6 / config.PWM_FREQ_HZ
        self._sonar = None
        try:
            from gpiozero import DistanceSensor

            self._sonar = DistanceSensor(
                echo=config.SONAR_ECHO_PIN, trigger=config.SONAR_TRIGGER_PIN, max_distance=2.0
            )
        except Exception as e:
            log.warning("Ultrasonic sensor not available (%s)", e)
        self.stop()

    # --- steering ---
    def set_steer(self, name, angle_deg):
        s = config.SERVOS[name]
        angle = max(-config.MAX_STEER_DEG, min(config.MAX_STEER_DEG, angle_deg))
        us = config.SERVO_CENTER_US + (angle * s["invert"] + s["trim"]) * config.SERVO_US_PER_DEG
        us = max(config.SERVO_MIN_US, min(config.SERVO_MAX_US, us))
        self.pwm.set(s["channel"], us / self._period_us)

    # --- wheels ---
    def set_motor(self, name, speed):
        m = config.MOTORS[name]
        s = max(-1.0, min(1.0, speed)) * m["invert"]
        duty = abs(s) * config.MOTOR_MAX_DUTY
        if s > 0:
            self.pwm.set(m["in1"], duty)
            self.pwm.set(m["in2"], 0.0)
        elif s < 0:
            self.pwm.set(m["in1"], 0.0)
            self.pwm.set(m["in2"], duty)
        else:  # coast
            self.pwm.set(m["in1"], 0.0)
            self.pwm.set(m["in2"], 0.0)

    def stop(self):
        for name in config.MOTORS:
            self.set_motor(name, 0.0)

    # --- sensors ---
    def distance_m(self):
        """Distance ahead in metres, or None without a sensor."""
        if self._sonar is None:
            return None
        try:
            return round(self._sonar.distance, 3)
        except Exception:
            return None
