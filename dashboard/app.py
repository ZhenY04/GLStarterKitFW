import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import re
from threading import Lock

from flask import Flask, jsonify
import paho.mqtt.client as mqtt


def parse_location(payload, object_id):
    def reject_constant(value):
        raise ValueError(f"Invalid JSON constant {value}")

    location = json.loads(payload, parse_constant=reject_constant)
    if not isinstance(location, dict) or location.get("id") != object_id:
        raise ValueError("Location must match the configured object ID")
    for field in ("name", "type"):
        if not isinstance(location.get(field), str) or not location[field].strip():
            raise ValueError(f"Missing location {field}")
    for field, limit in (("latitude", 90), ("longitude", 180)):
        value = location.get(field)
        if type(value) not in (int, float) or not -limit <= value <= limit:
            raise ValueError(f"Invalid {field}")
    return {field: location[field] for field in ("id", "name", "type", "latitude", "longitude")}


def create_app(broker, port, device_id, object_id, climate_source):
    app = Flask(__name__)
    location_topic = f"smartcity/objects/{object_id}/location"
    climate_topics = {f"SBC/{device_id}/{field}": field for field in ("temperature", "humidity")}
    lock = Lock()
    state = {
        "object_id": object_id,
        "broker_connected": False,
        "climate_source": climate_source,
        "temperature": None,
        "humidity": None,
        "location": None,
        "location_status": "waiting",
    }

    def on_connect(client, userdata, flags, reason_code, properties):
        if reason_code.is_failure:
            return
        client.subscribe([(topic, 0) for topic in (*climate_topics, location_topic)])
        with lock:
            state["broker_connected"] = True

    def on_disconnect(client, userdata, flags, reason_code, properties):
        with lock:
            state["broker_connected"] = False

    def on_message(client, userdata, message):
        received_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with lock:
            if message.topic == location_topic:
                try:
                    location = parse_location(message.payload, object_id)
                except (ValueError, RecursionError):
                    state["location_status"] = "invalid"
                else:
                    state["location"] = {**location, "received_at": received_at}
                    state["location_status"] = "valid"
                return

            field = climate_topics.get(message.topic)
            if field is None:
                return
            try:
                value = int(message.payload) if field == "humidity" else float(message.payload)
            except ValueError:
                return
            if field == "humidity" and not 0 <= value <= 100:
                return
            if not math.isfinite(value):
                return
            state[field] = {"value": value, "received_at": received_at}

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_message = on_message
    client.connect_async(broker, port)

    @app.get("/")
    def index():
        return (Path(__file__).parent / "index.html").read_text(encoding="utf-8")

    @app.get("/state")
    def get_state():
        with lock:
            response = jsonify(state)
        response.headers["Cache-Control"] = "no-store"
        return response

    return app, client


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Environmental monitoring dashboard")
    parser.add_argument("--broker", default="test.mosquitto.org")
    parser.add_argument("--port", type=int, default=1883)
    parser.add_argument("--device-id", required=True)
    parser.add_argument("--object-id", required=True)
    parser.add_argument("--simulated-climate", action="store_true")
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9A-F]{24}", args.device_id):
        parser.error("--device-id must contain 24 uppercase hexadecimal characters")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", args.object_id):
        parser.error("--object-id must contain only letters, digits, underscores or hyphens")

    app, client = create_app(
        args.broker, args.port, args.device_id, args.object_id,
        "Simulated climate" if args.simulated_climate else "STM32 climate",
    )
    client.loop_start()
    try:
        app.run(host="127.0.0.1", port=8000)
    finally:
        client.disconnect()
        client.loop_stop()
