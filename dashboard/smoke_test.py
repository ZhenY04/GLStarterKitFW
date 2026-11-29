"""Exercise the running dashboard over MQTT and HTTP using synthetic data."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
from time import monotonic, sleep
from urllib.request import urlopen

from paho.mqtt.publish import single

DEVICE_ID = "000000000000000000000001"
OBJECT_ID = "env-smoke-test"


def wait_for(check):
    deadline = monotonic() + 5
    while monotonic() < deadline:
        with urlopen("http://127.0.0.1:8000/state", timeout=2) as response:
            state = json.load(response)
        if check(state):
            return state
        sleep(0.1)
    raise AssertionError(f"Unexpected dashboard state: {state}")


def run(port):
    def publish(topic, payload):
        single(topic, payload, hostname="127.0.0.1", port=port)

    def gps(latitude, longitude):
        subprocess.run(
            [sys.executable, str(Path(__file__).with_name("gps.py")),
             "--broker", "127.0.0.1", "--port", str(port),
             "--object-id", OBJECT_ID, str(latitude), str(longitude)],
            check=True,
            timeout=5,
        )

    topic = f"smartcity/objects/{OBJECT_ID}/location"
    state = wait_for(lambda state: state["broker_connected"])
    assert state["object_id"] == OBJECT_ID and state["climate_source"] == "Simulated climate"
    assert state["location_status"] == "waiting" and state["location"] is None
    assert state["temperature"] is None and state["humidity"] is None
    publish(topic, "{")
    assert wait_for(lambda state: state["location_status"] == "invalid")["location"] is None
    print("PASS: Missing and malformed locations leave the location empty")

    gps(57.689, 11.974)
    first = wait_for(lambda state: state["location_status"] == "valid")["location"]
    assert (first["latitude"], first["longitude"]) == (57.689, 11.974)
    assert first["id"] == OBJECT_ID and first["name"] == "Demo Environment Station"

    invalid_updates = [
        {"id": "other"}, {"name": "  "}, {"type": None},
        {"latitude": True}, {"latitude": 91}, {"longitude": -181},
        {"longitude": float("nan")}, {"longitude": float("inf")},
        {"extra": float("nan")},
    ]
    for invalid_fields in invalid_updates:
        publish(topic, json.dumps({**first, **invalid_fields}))
        assert wait_for(lambda state: state["location_status"] == "invalid")["location"] == first
        gps(57.689, 11.974)
        first = wait_for(lambda state: state["location_status"] == "valid")["location"]
    gps(57.704, 11.966)
    second = wait_for(lambda state: state["location"]["latitude"] == 57.704)["location"]
    assert second["longitude"] == 11.966
    print("PASS: Invalid updates preserve the last valid location and a second valid update moves it")

    publish("SBC/000000000000000000000002/temperature", "99.0")
    publish(f"SBC/{DEVICE_ID}/humidity", "45")
    state = wait_for(lambda state: state["humidity"] is not None)
    assert state["humidity"]["value"] == 45 and state["temperature"] is None
    publish(f"SBC/{DEVICE_ID}/temperature", "-12.3")
    state = wait_for(lambda state: state["temperature"] is not None)
    assert state["temperature"]["value"] == -12.3
    assert state["temperature"]["received_at"] and state["humidity"]["received_at"]
    assert state["location"] == second
    print("PASS: Exact device topics, units, timestamps and combined simulation state")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=18884)
    run(parser.parse_args().port)
