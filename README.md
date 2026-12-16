# Rocker-bogie rover

A 6-wheel rover with Perseverance-style rocker-bogie suspension and a
differential bar, so all six wheels stay on the ground over rocks and steps
up to roughly one wheel diameter (~60 mm). Four corner wheels steer, so it can
do car-style turns and spin on the spot.

The same printed parts build two versions:

| | Desk model | IoT rover |
|---|---|---|
| Electronics | none | Pi Zero W, Pi Camera, 6 motors, 4 servos, ultrasonic |
| Wheels | free-spinning on M3 screws | N20 gear motor inside each hub |
| Steering | posable (friction) | servos, web/phone + MQTT control |

Size: about 270 × 232 × 220 mm (L × W × H, with mast). Ground clearance 50 mm.

![render](CAD/Rover_render.png)

---

## 1. Files

```
CAD/Rover_RockerBogie.solidcraft   editable SolidCraft design (parametric timeline)
CAD/Rover_Assembly.step            whole rover for any CAD tool
CAD/STL_print/                     print files (quantity in the name)
firmware/                          Pi Zero W software
v1-arduino/                        the first version: Arduino Mega motor control and a Flask page
```

## 2. Printing

PLA or PETG, 0.2 mm layers, 3 walls, 25 % infill unless noted.

| File | Qty | Orientation / notes |
|---|---|---|
| `Body.stl` | 1 | open side up. Supports only under the side pivot bosses (or none: they bridge fine on most printers) |
| `Deck.stl` | 1 | flat top on the bed |
| `Rocker_L.stl`, `Rocker_R.stl` | 1 each | arm flat on the bed; tree supports for the servo housing |
| `Bogie_L.stl`, `Bogie_R.stl` | 1 each | as the rockers |
| `Fork_x6.stl` | 6 | leg flat on the bed, 40 % infill (it carries the wheel) |
| `Wheel_x6.stl` | 6 | spoke face on the bed. TPU 95A gives great grip on rocks; PLA works too |
| `DiffBar.stl` | 1 | flat |
| `DiffLink_x2.stl` | 2 | desk model only (IoT: use M3 rod ends, see below) |
| `Mast.stl` | 1 | lying on its back, supports for the head |
| `RTG.stl` | 1 | cap down; glue to the rear of the body |

## 3. Bill of materials (IoT version)

| Part | Qty | Notes |
|---|---|---|
| Raspberry Pi Zero W | 1 | + 16 GB microSD |
| Pi Camera v2 (or v1.3) | 1 | + Pi Zero camera cable, 30 cm (22→15 pin) |
| PCA9685 16-channel PWM board | 1 | I²C, drives servos and motor drivers |
| DRV8833 dual motor driver | 3 | one per axle |
| N20 gear motor, 6 V, 100–150 RPM, 3 mm D-shaft | 6 | sits inside each wheel |
| MG90S metal-gear servo | 4 | SG90 fits too, but metal gears survive bumps |
| HC-SR04P ultrasonic sensor | 1 | the "P" runs on 3.3 V, so no level shifter is needed |
| 2S Li-ion pack (2× 18650 + holder) or 2S LiPo 1500 mAh | 1 | 7.4 V |
| USB-C 2S charging module (IP2326-type, 8.4 V) | 1 | fits the slot in the rear wall |
| 5 V buck converter, 3 A (e.g. Mini560) | 2 | one for the Pi, one for the servos |
| 12 mm round toggle/rocker switch | 1 | rear wall hole |
| M8 × 30 bolt + nyloc + 4 washers | 2 | rocker pivots (or 8 mm rod) |
| M6 × 25 bolt + nyloc + washers | 2 | bogie pivots |
| M4 × 20 bolt + nyloc | 1 | differential bar pivot |
| M3 rod ends (RC ball links) + M3 threaded rod ~25 mm | 2 sets | differential links |
| M2 / M2.5 screws, 6–8 mm | ~30 | servos, forks, horns |
| Dupont wires, JST connectors, heat-shrink | as needed | |

## 4. How the suspension works

* Each side has a rocker (front wheel + pivot on the body) and a bogie
  (middle + rear wheel, pivots on the rocker's back end).
* The differential bar on the deck links the two rockers: when the left rocker
  tips up, the right one tips down, and the body sits at the average angle.
  That keeps the body (and camera) level while wheels climb.
* Keep every pivot free, with no tight bolts. Use washers between parts and
  nyloc nuts so they don't loosen. The rover only climbs well if the joints swing easily.

## 5. Assembly

1. Wheels: press each N20 into a fork's motor pocket (gearbox towards the wheel),
   wires out of the hole at the back. Push the wheel onto the D-shaft; a drop of CA glue holds it.
   *Desk model:* use an M3 × 12 screw through the hub as an axle instead.
2. Corner steering (FL, FR, RL, RR): drop a servo into each housing on the rockers/bogies,
   screw it in through the tabs. Centre the servo (run `calibrate.py`, or 1500 µs),
   then screw the servo horn onto the fork's round boss with the wheel pointing straight.
3. Middle wheels: screw the middle forks to the block under each bogie (2 × M2.5).
4. Bogie → rocker: M6 bolt through both pivot holes, washer between them.
5. Rocker → body: M8 bolt through the rocker and the body's side boss, washers each side.
6. Differential: bolt the bar to the deck post (M4), and connect its ends to the
   rockers' small tabs with the M3 rod-end links. Adjust the link length so the bar is
   level when the rover stands on flat ground.
7. Mast: run the camera ribbon down the channel in the mast and through the slot in
   the deck, camera in the head with the lens in the front hole. Glue/screw the mast to the deck.
8. RTG: glue to the rear wall.

## 6. Wiring

```
2S battery ─ switch ─┬─ DRV8833 ×3  VM (7.4 V)
                     ├─ buck #1 → 5 V → Pi Zero W (5V + GND pins)
                     └─ buck #2 → 5 V → PCA9685 V+ (servo power)
USB-C charger module → battery balance/charge leads

Pi Zero W                 PCA9685
  pin 1  3.3V  ────────── VCC (logic)
  pin 3  SDA   ────────── SDA
  pin 5  SCL   ────────── SCL
  pin 6  GND   ────────── GND   (all grounds tied together!)

PCA9685 channels
  0  servo FL      4/5   DRV#1 AIN1/AIN2 → motor FL
  1  servo FR      6/7   DRV#1 BIN1/BIN2 → motor FR
  2  servo RL      8/9   DRV#2 AIN1/AIN2 → motor ML
  3  servo RR      10/11 DRV#2 BIN1/BIN2 → motor MR
                   12/13 DRV#3 AIN1/AIN2 → motor RL
                   14/15 DRV#3 BIN1/BIN2 → motor RR

HC-SR04P (in the front "hazcam" holes)
  VCC → 3.3 V   GND → GND   TRIG → GPIO23 (pin 16)   ECHO → GPIO24 (pin 18)

Pi Camera → camera connector on the Pi Zero W (30 cm Zero ribbon)
```

Wires from each wheel go up the fork leg and along the arm into the body through
the side ports. Leave slack at every pivot so the suspension can move freely.

## 7. Software (on the Pi)

1. Flash Raspberry Pi OS Lite (32-bit, Bookworm) with Raspberry Pi Imager; set Wi-Fi,
   username `pi` and SSH in the imager settings.
2. SSH in, then:
   ```bash
   sudo raspi-config nonint do_i2c 0          # turn on I2C
   sudo apt update
   sudo apt install -y python3-flask python3-picamera2 python3-gpiozero python3-lgpio python3-venv i2c-tools
   python3 -m venv --system-site-packages ~/rover-venv
   ~/rover-venv/bin/pip install adafruit-circuitpython-pca9685 paho-mqtt
   ```
3. Copy the `firmware` folder to the Pi as `~/rover/firmware`
   (e.g. `scp -r firmware pi@<rover-ip>:~/rover/`).
4. Check the PWM board: `i2cdetect -y 1` should show `40`.
5. Calibrate: `cd ~/rover/firmware && ~/rover-venv/bin/python calibrate.py`, then straighten each
   wheel and check each motor's direction, then put the values in `config.py`.
6. Run: `~/rover-venv/bin/python server.py` and open http://<rover-ip>:8080 on your phone.
   Joystick drives, "Spin in place" turns on the spot, WASD/QE on a keyboard.
7. Start on boot:
   ```bash
   sudo cp rover.service /etc/systemd/system/ && sudo systemctl enable --now rover
   ```

### IoT / MQTT
Set `MQTT_HOST` in `config.py` (e.g. a Mosquitto broker or Home Assistant). Then:

* send `{"mode":"drive","speed":0.5,"turn":0.2}` to `rover/rover1/cmd`
* read status from `rover/rover1/telemetry` (once a second)
* `rover/rover1/online` is `1`/`0` (retained)

Commands must keep arriving at least every 0.5 s, or the rover stops by itself.

### Testing without the rover
`python3 server.py` on any computer with Flask installed runs everything in simulator
mode, and `python3 test_kinematics.py` checks the steering maths.

## 8. Safety rules built into the firmware

* Watchdog: stops if commands stop arriving for 0.6 s (lost Wi-Fi, closed tab).
* Obstacle stop: won't drive forward when something is closer than 15 cm.
* Soft start: speed ramps up and down; motors pause while wheels swing to a new angle.
* Motor voltage cap: 6 V motors on a 7.4 V pack are limited to 75 % duty.

## 9. Ideas for next steps

* Pan/tilt for the mast head (an SG90 in the mast base on GPIO18).
* Perseverance-style 5-joint robotic arm on the front.
* Battery voltage readout (ADS1115 on the same I²C bus).
* Autonomous "drive to the open space" using the ultrasonic + camera.

## 10. Version 1

`v1-arduino/` holds the first version of this rover. It used an Arduino Mega to run six encoder motors with PID speed control, with the Pi only serving the control page. See [v1-arduino/README.md](v1-arduino/README.md).
