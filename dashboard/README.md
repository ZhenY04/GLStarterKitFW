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

### Resume the demo after an Ubuntu restart

1. Keep the verified firmware on the board. Connect its matching J4 power supply and Ethernet cable. On the Windows host, verify Wi-Fi Internet Connection Sharing targets the physical adapter connected to the board and gives it `192.168.137.1/24`. The board's Network Screen should show `192.168.137.42` and `ETH on  MQTT on` once connected.
2. In an Ubuntu terminal, open the existing checkout and start the dashboard. On the demo VM, the two files under `~/.config/gl-environment-monitor/` are private local copies that survive a normal reboot. On a different machine, supply the board's actual Device ID and a unique demo object ID as in the previous section.

   ```sh
   cd ~/development/GLStarterKitFW
   dashboard/.venv/bin/python -c 'import flask, paho.mqtt.client'
   DEVICE_ID=$(cat "$HOME/.config/gl-environment-monitor/device-id")
   OBJECT_ID=$(cat "$HOME/.config/gl-environment-monitor/object-id")
   dashboard/.venv/bin/python dashboard/app.py \
     --broker test.mosquitto.org --port 1883 \
     --device-id "$DEVICE_ID" --object-id "$OBJECT_ID"
   ```

   If the venv import fails, install Ubuntu's `python3-venv` package if needed, then repeat [Setup](#setup). Keep the configuration files outside Git.
3. Leave that terminal open. Open http://127.0.0.1:8000 in Ubuntu and wait for **Broker connected**. Press the board's **Reset** button once so the dashboard can receive fresh temperature and humidity. Check both timestamps and compare with the board's Temperature and Humidity Screens using **SW1**. **SW3** returns to the previous Screen.
4. In a second Ubuntu terminal, send one command at a time and observe the results in the browser. The first two commands place and move the marker. The third sends malformed JSON. The page should label and retain the last valid marker. The last command restores the valid state.

   ```sh
   cd ~/development/GLStarterKitFW
   OBJECT_ID=$(cat "$HOME/.config/gl-environment-monitor/object-id")
   dashboard/.venv/bin/python dashboard/gps.py --object-id "$OBJECT_ID" 57.689 11.974
   dashboard/.venv/bin/python dashboard/gps.py --object-id "$OBJECT_ID" 57.704 11.966
   dashboard/.venv/bin/python -c 'import sys; from paho.mqtt.publish import single; single(f"smartcity/objects/{sys.argv[1]}/location", "{", hostname="test.mosquitto.org", port=1883)' "$OBJECT_ID"
   dashboard/.venv/bin/python dashboard/gps.py --object-id "$OBJECT_ID" 57.704 11.966
   ```

The live demo uses the workspace Python venv, the already-flashed board, and Internet access to the workshop broker and map assets. Arm GNU Toolchain, CMake, Ninja, OpenOCD, Mosquitto and GitHub CLI were temporarily unpacked under `/tmp` and may disappear after reboot. They are only needed for tasks such as rebuilding firmware, debugging, running the local-broker smoke test or updating GitHub. Use system or persistent user-space installs for those tasks. If the old build cache points to missing temporary tools, rerun `cmake --fresh --preset debug` with the replacement toolchain before building. If debugging is needed, reattach ST-LINK to Ubuntu in VirtualBox and recheck the USB device permissions. A temporary device ACL applies only to the device node on which it was set.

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
