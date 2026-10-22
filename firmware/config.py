"""Rover settings. Edit this file to match your wiring and calibration."""

# --- Geometry (mm, rover frame: x forward, y left) — matches the CAD model ---
# name: (x, y, steerable)
WHEELS = {
    "FL": (105.0, 100.0, True),
    "FR": (105.0, -100.0, True),
    "ML": (-5.0, 100.0, False),
    "MR": (-5.0, -100.0, False),
    "RL": (-105.0, 100.0, True),
    "RR": (-105.0, -100.0, True),
}
# Tightest turn in drive mode (mm). Smaller than ~220 makes the inner front wheel
# steer past 45 degrees.
MIN_TURN_RADIUS = 250.0
MAX_STEER_DEG = 60.0

# --- PCA9685 PWM board ---
PCA9685_ADDRESS = 0x40
PWM_FREQ_HZ = 50  # shared by servos and motor drivers

# Steering servos: PCA9685 channel, direction (+1/-1) and trim in degrees.
# Calibrate: run `python3 calibrate.py`, nudge trim until each wheel points straight.
SERVOS = {
    "FL": {"channel": 0, "invert": 1, "trim": 0.0},
    "FR": {"channel": 1, "invert": 1, "trim": 0.0},
    "RL": {"channel": 2, "invert": 1, "trim": 0.0},
    "RR": {"channel": 3, "invert": 1, "trim": 0.0},
}
SERVO_CENTER_US = 1500
SERVO_US_PER_DEG = 11.1  # SG90/MG90S: ~1000 us over 90 degrees
SERVO_MIN_US = 500
SERVO_MAX_US = 2500

# Wheel motors on DRV8833 inputs: (IN1 channel, IN2 channel), direction (+1/-1).
# Left and right motors face opposite ways, so one side is usually inverted.
MOTORS = {
    "FL": {"in1": 4, "in2": 5, "invert": 1},
    "FR": {"in1": 6, "in2": 7, "invert": -1},
    "ML": {"in1": 8, "in2": 9, "invert": 1},
    "MR": {"in1": 10, "in2": 11, "invert": -1},
    "RL": {"in1": 12, "in2": 13, "invert": 1},
    "RR": {"in1": 14, "in2": 15, "invert": -1},
}
# 6 V N20 motors on a 2S pack (7.4-8.4 V): cap the duty so they see ~6 V.
MOTOR_MAX_DUTY = 0.75

# --- Ultrasonic "hazcam" (HC-SR04P, powered from 3.3 V so no divider is needed) ---
SONAR_TRIGGER_PIN = 23
SONAR_ECHO_PIN = 24
STOP_DISTANCE_M = 0.15  # forward driving stops when something is closer than this

# --- Control loop ---
LOOP_HZ = 20
WATCHDOG_S = 0.6        # stop if no command arrives for this long
ACCEL_PER_S = 2.0       # how fast speed may change (full range per second)
STEER_SETTLE_S = 0.25   # pause motors while wheels swing more than STEER_SETTLE_DEG
STEER_SETTLE_DEG = 20.0

# --- Camera (Pi Camera on the mast) ---
CAMERA_SIZE = (640, 480)

# --- Web server ---
HTTP_PORT = 8080

# --- MQTT (IoT). Leave MQTT_HOST empty to turn it off. ---
MQTT_HOST = ""
MQTT_PORT = 1883
MQTT_USER = ""
MQTT_PASSWORD = ""
ROVER_ID = "rover1"  # topics: rover/<id>/cmd and rover/<id>/telemetry
