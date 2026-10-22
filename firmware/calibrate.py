"""Interactive steering calibration and motor test.

  python3 calibrate.py

Centres all four steering servos, then lets you nudge each one until its wheel
points straight ahead, and spin each motor to check its direction. Copy the
printed trims/inverts into config.py.
"""

import time

import config
from hardware import Hardware

hw = Hardware()
trims = {n: s["trim"] for n, s in config.SERVOS.items()}


def apply():
    for n in config.SERVOS:
        config.SERVOS[n]["trim"] = trims[n]
        hw.set_steer(n, 0.0)


print(__doc__)
apply()
while True:
    print("\nTrims:", {n: round(t, 1) for n, t in trims.items()})
    c = input("Wheel FL/FR/RL/RR then +/- (e.g. 'FL +2'), 'm FL' to test a motor, 'q' to quit: ").split()
    if not c:
        continue
    if c[0].lower() == "q":
        break
    if c[0].lower() == "m" and len(c) == 2 and c[1].upper() in config.MOTORS:
        n = c[1].upper()
        print(f"{n} forward for 1 s: the wheel should roll the rover forward.")
        hw.set_motor(n, 0.5)
        time.sleep(1.0)
        hw.stop()
        print(f"If it rolled backward, flip MOTORS['{n}']['invert'] in config.py.")
        continue
    if len(c) == 2 and c[0].upper() in trims:
        try:
            trims[c[0].upper()] += float(c[1])
            apply()
        except ValueError:
            print("Use a number, e.g. +2 or -1.5")
        continue
    print("Didn't understand that.")

hw.stop()
print("\nPaste into config.py SERVOS:")
for n, t in trims.items():
    print(f'    "{n}": trim {t:.1f}')
