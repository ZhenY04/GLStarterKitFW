import argparse
import json
import re

from paho.mqtt.publish import single


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Publish one simulated GPS reading")
    parser.add_argument("--broker", default="test.mosquitto.org")
    parser.add_argument("--port", type=int, default=1883)
    parser.add_argument("--object-id", required=True)
    parser.add_argument("--name", default="Demo Environment Station")
    parser.add_argument("latitude", type=float)
    parser.add_argument("longitude", type=float)
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_-]+", args.object_id):
        parser.error("--object-id must contain only letters, digits, underscores or hyphens")
    if not args.name.strip():
        parser.error("--name must be nonempty")
    if not (-90 <= args.latitude <= 90 and -180 <= args.longitude <= 180):
        parser.error("Coordinates must be finite and within latitude/longitude bounds")

    payload = json.dumps({
        "id": args.object_id,
        "type": "environment_station",
        "name": args.name,
        "latitude": args.latitude,
        "longitude": args.longitude,
    })
    single(f"smartcity/objects/{args.object_id}/location", payload,
           hostname=args.broker, port=args.port)
    print(payload)
