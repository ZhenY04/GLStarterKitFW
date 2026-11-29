# Environmental monitoring station

This demo pairs an STM32F407 Discovery station's DHT11 readings with a simulated GPS position. The workshop firmware provides sensor acquisition, FreeRTOS, Ethernet and MQTT publication. The Python GPS publisher, MQTT subscriber, browser dashboard and smoke test were developed for this project with Codex assistance. See [PROGRESS.md](../PROGRESS.md) for observed results.

## Setup

From the repository root on Ubuntu:

```sh
python3 -m venv dashboard/.venv
dashboard/.venv/bin/python -m pip install -r dashboard/requirements.txt
```

### Board and dashboard

1. Confirm the board and network setup using the [development guide](../DEVELOPMENT_GUIDE.md). If running the existing workshop firmware, keep it installed for the first test. Use the board's 24-character uppercase Device ID.
2. In a terminal, run the dashboard with the board's broker and your unique demo object ID. The following values are examples. Replace the dummy Device ID with the actual one and use the same object ID in each GPS command.

   ```sh
   dashboard/.venv/bin/python dashboard/app.py \
     --device-id 000000000000000000000001 --object-id env-demo-unique
   ```

3. Open http://127.0.0.1:8000 in the same Ubuntu guest. Wait for **Broker connected**, then reset the board to capture its initial temperature and humidity. The default broker is `test.mosquitto.org:1883`. Use `--broker` and `--port` on both host tools if the board uses a different reachable broker.
4. From a second terminal in the repository root, publish these synthetic coordinates one at a time and watch the marker move.

   ```sh
   dashboard/.venv/bin/python dashboard/gps.py --object-id env-demo-unique 57.689 11.974
   dashboard/.venv/bin/python dashboard/gps.py --object-id env-demo-unique 57.704 11.966
   ```

The dashboard shows the last reception time for each value. The board publishes the first valid climate readings and subsequent changes of at least 0.1 °C or 1 percentage point relative humidity from the last reported value. The sensor must report a change before the firmware can publish it. A quiet topic can represent steady conditions. The dashboard's broker indicator represents its own MQTT session. Climate readings and locations are cached in memory and publications are non-retained. Resend the GPS reading after restarting the dashboard. Internet access is required for Leaflet and OpenStreetMap tiles. Use synthetic locations and keep the public broker free of sensitive data.

### Host-only smoke test

Use a fresh dashboard and a loopback broker in separate terminals. The default Mosquitto configuration with no config file listens locally when started this way.

```sh
mosquitto -p 18884
```

```sh
dashboard/.venv/bin/python dashboard/app.py \
  --broker 127.0.0.1 --port 18884 --simulated-climate \
  --device-id 000000000000000000000001 --object-id env-smoke-test
```

```sh
dashboard/.venv/bin/python dashboard/smoke_test.py
```

The test uses actual MQTT transport with synthetic data and checks the dashboard's HTTP state. Open the dashboard before running it to inspect the waiting view. For visual checks, publish each GPS coordinate separately with `--broker 127.0.0.1 --port 18884 --object-id env-smoke-test`. To verify the last-valid label after the marker appears, run:

```sh
mosquitto_pub -h 127.0.0.1 -p 18884 -t smartcity/objects/env-smoke-test/location -m '{'
```

## MQTT contract

| Topic | Payload |
| --- | --- |
| `SBC/<Device ID>/temperature` | Decimal degrees Celsius, e.g. `23.0` |
| `SBC/<Device ID>/humidity` | Whole percent, e.g. `45` |
| `smartcity/objects/<object-id>/location` | `{"id":"env-demo-unique","type":"environment_station","name":"Demo Environment Station","latitude":57.689,"longitude":11.974}` |

All three subscriptions use QoS 0. Locations require a matching ID, a nonempty name and type, and numeric latitude and longitude within ±90° and ±180° respectively. Invalid updates leave the last valid marker in place and label it as such. Before the first valid update, the map shows a waiting state.
