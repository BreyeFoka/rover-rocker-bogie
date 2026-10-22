"""Rover web server + MQTT bridge.

  python3 server.py         then open http://<rover-ip>:8080 on your phone or PC

HTTP API
  POST /api/drive   {"mode": "drive"|"spin", "speed": -1..1, "turn": -1..1}
  POST /api/stop
  GET  /api/status
  GET  /stream.mjpg  live mast camera

MQTT (when config.MQTT_HOST is set)
  rover/<id>/cmd        same JSON as /api/drive
  rover/<id>/telemetry  status JSON, once a second
"""

import json
import logging
import signal
import sys
import threading
import time

from flask import Flask, Response, jsonify, request, send_from_directory

import config
from camera import Camera
from hardware import Hardware
from rover import Rover

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s: %(message)s")
log = logging.getLogger("server")

app = Flask(__name__, static_folder="static")
rover = Rover(Hardware())
camera = Camera()


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.post("/api/drive")
def api_drive():
    d = request.get_json(silent=True) or {}
    try:
        rover.command(d.get("mode", "drive"), float(d.get("speed", 0)), float(d.get("turn", 0)))
    except (TypeError, ValueError):
        return jsonify(error="speed and turn must be numbers"), 400
    return jsonify(ok=True)


@app.post("/api/stop")
def api_stop():
    rover.stop()
    return jsonify(ok=True)


@app.get("/api/status")
def api_status():
    s = rover.status()
    s["camera"] = camera.available
    return jsonify(s)


@app.get("/stream.mjpg")
def stream():
    if not camera.available:
        return "camera not available", 503

    def gen():
        for frame in camera.frames():
            yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + frame + b"\r\n"

    return Response(gen(), mimetype="multipart/x-mixed-replace; boundary=frame")


def start_mqtt():
    if not config.MQTT_HOST:
        return
    try:
        import paho.mqtt.client as mqtt
    except ImportError:
        log.warning("paho-mqtt not installed: MQTT off")
        return

    base = f"rover/{config.ROVER_ID}"
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=config.ROVER_ID)
    if config.MQTT_USER:
        client.username_pw_set(config.MQTT_USER, config.MQTT_PASSWORD)
    client.will_set(f"{base}/online", "0", retain=True)

    def on_connect(c, _userdata, _flags, reason, _props):
        log.info("MQTT connected (%s)", reason)
        c.subscribe(f"{base}/cmd")
        c.publish(f"{base}/online", "1", retain=True)

    def on_message(_c, _userdata, msg):
        try:
            d = json.loads(msg.payload)
            rover.command(d.get("mode", "drive"), float(d.get("speed", 0)), float(d.get("turn", 0)))
        except (ValueError, TypeError, AttributeError) as e:
            log.warning("bad MQTT command %r: %s", msg.payload[:100], e)

    client.on_connect = on_connect
    client.on_message = on_message
    client.connect_async(config.MQTT_HOST, config.MQTT_PORT)
    client.loop_start()

    def telemetry():
        while True:
            client.publish(f"{base}/telemetry", json.dumps(rover.status()))
            time.sleep(1.0)

    threading.Thread(target=telemetry, daemon=True).start()


def main():
    def shutdown(*_):
        rover.shutdown()
        sys.exit(0)

    signal.signal(signal.SIGTERM, shutdown)
    signal.signal(signal.SIGINT, shutdown)
    rover.start()
    start_mqtt()
    log.info("Rover ready on http://0.0.0.0:%d%s", config.HTTP_PORT,
             " (SIMULATED hardware)" if rover.hw.simulated else "")
    app.run(host="0.0.0.0", port=config.HTTP_PORT, threaded=True)


if __name__ == "__main__":
    main()
