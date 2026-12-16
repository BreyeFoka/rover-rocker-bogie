# Version 1: Arduino Mega and a Flask page

The first version of the rover. A Raspberry Pi Zero W serves a web page with drive buttons. Each button sends a one-letter command over I2C to an Arduino Mega, which drives six DC motors with encoders and holds their speed with a PID loop.

Version 2, in the rest of this repo, drops the Mega and runs everything on the Pi.

## Files

| File | What it does |
| --- | --- |
| `controlmotorserial.py` | Flask server on the Pi. Serves the page and forwards each command to the Mega at I2C address `0x08` |
| `templates/`, `static/` | The control page and its button images |
| `motorcontroloverflaskserver/` | The Mega sketch the rover runs: reads I2C commands and drives the motors |
| `basicPIDsketchforwheels/` | PID speed control on one wheel, used to tune the gains |
| `basicmotorcontrolviamonitor/` | The same motor code, driven from the Serial Monitor for bench tests |

## Commands

| Key | Move | Key | Move |
| --- | --- | --- | --- |
| `w` | forward | `s` | reverse |
| `h` | stop | `k`, `i` | wheels straight |
| `j` / `l` | small turn left / right | `u` / `o` | big turn left / right |
| `f` / `r` | diagonal left / right | `a` / `d` | crab left / right |
| `q` / `e` | spin left / right | | |

## Running it

On the Pi:

```bash
sudo apt install python3-smbus
pip install flask
python3 controlmotorserial.py
```

Then open `http://<pi-address>:5001` from a phone on the same Wi-Fi.
