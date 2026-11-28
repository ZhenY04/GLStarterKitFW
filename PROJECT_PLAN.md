# Smart City Environmental Monitoring Station
## One-day MVP — GlobalLogic Embedded Challenge

Status: proposed design, not implemented. Start here after reading AGENTS.md and CONTEXT.md. See DEVELOPMENT_GUIDE.md for the source map and bring-up, and PROGRESS.md for verified status.

## Objective and scope
A single STM32F407 Discovery + GL extension board acts as an environmental monitoring station. Reuse workshop firmware to acquire real temperature and humidity and send MQTT telemetry over Ethernet. Add a small embedded temperature warning state machine and a PC application that associates a simulated location with the board and shows it on an OpenStreetMap-based map. Demonstrate a coherent end-to-end prototype, not a production monitoring or safety system.

The workshop example asks for a uniquely identified city object, simulated GPS, MQTT location publication, a moving map marker and handling of missing/invalid coordinates. Environmental monitoring is an example object. The warning state machine and dashboard design below are our chosen additions, not official mandatory requirements. The delivery target is 29 November 2026; final demonstration and kit return are 30 November.

## Architecture
```mermaid
flowchart TD
    D[DHT11 climate sensor] --> F[Existing FreeRTOS firmware]
    F --> A[New temperature warning logic]
    F --> M[Existing MQTT client]
    A --> M
    M -->|Ethernet TCP MQTT| B[MQTT broker]
    G[PC GPS simulator] -->|MQTT location JSON| B
    B --> H[PC MQTT subscriber and state cache]
    H --> V[Local web dashboard with Leaflet and OSM]
```
Existing firmware: DHT11, HAL, FreeRTOS, Ethernet, TCP/IP, MQTT, board UI, temperature/humidity publishing. New work: on-device warning state, simulated location publisher, host subscriber and map, tests and documentation. The location is explicitly simulated, never presented as hardware GPS. There is no remote-control requirement for the MVP.

## Priority and gates
### P0 — baseline and end-to-end visualization
- Build unmodified firmware, then flash and check board UI, sensor values, Ethernet and MQTT before changing code. Record evidence and exact errors.
- Use a single user-selected Device ID and a matching unique object ID. Map the sensor topics to that object, not other boards on the public broker.
- Implement PC GPS simulator publishing identity/location JSON and a dashboard subscribing to the board's telemetry and that object's location.
- Display name, location, temperature and humidity. A second valid coordinate must move the marker. Missing/invalid data must be explicit.
- Include run instructions, test results, a use case and sequence diagram, and a presentation. Push changes on the development branch and prepare a PR in the fork for owner review.

### P1 — primary original embedded contribution
- Add temperature alert state on the MCU and publish it using existing MQTT client. Keep existing sensors and display working.
- Initial state UNKNOWN until first valid temperature. First valid sample determines NORMAL or WARNING. Example thresholds: enter WARNING at >= 28.0 C, return to NORMAL at < 27.0 C, otherwise hold previous state. Use integer tenths of a degree (280, 270). These are demonstration thresholds, not safety limits; adjust if needed and document.
- Publish initial valid state, state transitions, and periodically or on reconnect so a late subscriber can obtain it. A failed publish must not lose the latest pending state. Do not block the sensor callback or MQTT agent callback. Use existing task/queue patterns.
- Dashboard displays the device-reported alert, not a silently substituted host calculation. Show UNKNOWN if no alert has been received. If fallback is host-derived, explicitly label it and report P1 as not implemented.
- Add deterministic host-side tests for threshold boundaries, hysteresis and initial state (where practical), and run complete firmware build. Validate on hardware if available.

### P2 — defer unless all above pass
LED/display warning, bidirectional MQTT configuration, additional sensors, history graphs, Jira. No database, cloud deployment, TLS redesign, V2X, real GPS, or major refactor for this MVP.

## Interface contract (proposed; verify actual code)
Existing MQTT broker defaults to test.mosquitto.org:1883 (public, unencrypted, QoS 0, no retain).
| Topic | Payload | Source |
| --- | --- | --- |
| SBC/<Device ID>/temperature | decimal Celsius, e.g. 23.0 | existing MCU |
| SBC/<Device ID>/humidity | integer relative humidity %, e.g. 45 | existing MCU |
| SBC/<Device ID>/environment/status | NORMAL or WARNING | new MCU |
| smartcity/objects/<object-id>/location | JSON described below | PC simulator |

Device ID is the MCU's 96-bit UID formatted as 24 uppercase hexadecimal characters. Choose a unique object ID (e.g. env- followed by the selected device ID or a per-project random suffix), never subscribe indiscriminately to other devices for the demo. Existing topic/payload compatibility is mandatory. Host configuration must accept device ID, object ID, broker and port; do not commit actual personal locations, credentials, or device identifiers. Synthetic public coordinates are fine.

Example location payload (illustrative):
```json
{"id":"env-demo-unique","type":"environment_station","name":"Demo Environment Station","latitude":57.689,"longitude":11.974}
```
Validate exact object ID, nonempty name/type and finite numeric latitude/longitude within [-90,90] and [-180,180]; reject booleans and malformed JSON. Do not replace a valid marker with (0,0) or a fabricated location. Show an error or clearly label retained last valid position on invalid updates; show waiting state before first valid message. Use simulated coordinates, not the user's location. Publish location periodically or allow manual resend because QoS 0/non-retained messages can be missed.

Existing climate telemetry is change-triggered, not a heartbeat. Do not infer offline merely from stable readings. Show MQTT connection separately from board data availability; show last-received times and label data as last known. If implementing a periodic status/heartbeat, document its meaning, period, and stale behavior.

## Implementation choices
Prefer minimal changes. Inspect current source and follow AGENTS.md; do not blindly implement earlier suggested filenames. The two DHT11 listener slots are occupied by existing publisher and UI. Prefer computing alert in the existing TemperaturePublisher task (possibly extracting a small pure state-machine header for testing), reusing its queue; if adding a new task or listener, justify it and verify capacity/heap and startup. The existing reporting threshold is 1 C; test boundary behavior with this sampling/reporting behavior or choose an appropriate temperature reporting threshold for alert accuracy without excessive traffic. Never block in DHT11 or MQTT agent callbacks. The MQTT client publish method blocks awaiting its agent's completion and uses task notifications, so preserve queue-based notifications and check buffer/task constraints. Incoming MQTT is not implemented in the baseline application; do not add it just for a demo.

Suggested host stack: Python 3, Paho MQTT, Flask, Leaflet + OpenStreetMap (with attribution). A small Flask endpoint providing latest data for browser polling is adequate; no WebSocket infrastructure required. Use thread-safe state, strict payload validation, dependency versions and clear run commands. GPS simulator may be a separate small script accepting lat/lon arguments. Keep host work isolated under dashboard/ (or another clearly documented folder). If time is tight, keep the UI simple.

## Use case and sequence
Actor: station operator viewing environmental conditions. Preconditions: board connected and running, broker reachable, dashboard subscribed, simulator supplies a location.
1. DHT11 obtains valid temperature/humidity. Firmware publishes existing telemetry.
2. MCU evaluates temperature state and publishes warning when appropriate.
3. Simulator publishes synthetic object location; dashboard associates messages via configured IDs.
4. Dashboard displays marker, telemetry, warning and last-received information.
5. New valid coordinates move marker; invalid coordinates are rejected and indicated.
Alternatives: missing messages show waiting/unknown, broker failures are visible, and simulated telemetry is clearly distinguished from real hardware.

```mermaid
sequenceDiagram
    participant S as DHT11
    participant F as STM32 FreeRTOS
    participant B as MQTT broker
    participant G as GPS simulator
    participant D as Dashboard
    D->>B: Subscribe to selected topics
    G->>B: Publish simulated location
    B-->>D: Location JSON
    S->>F: Valid climate reading
    F->>B: Temperature and humidity on change
    F->>F: Evaluate warning with hysteresis
    F->>B: Initial/changed warning status
    B-->>D: Telemetry and device status
    D->>D: Update marker and values
    G->>B: New valid coordinate
    B-->>D: Location update
    D->>D: Move marker
```

## Acceptance and evidence
| Check | Expected outcome | Evidence |
| --- | --- | --- |
| Baseline and final builds | Debug ELF/HEX/BIN/MAP generated | command and actual output |
| Board bring-up | Existing display and sensors work | photo or recorded observation |
| MQTT | Selected board's real temperature/humidity visible | subscriber output, screenshot |
| Location | Correct marker; second valid location moves it | screenshots or video |
| Invalid/missing location | No misleading marker; explicit error/wait | test cases |
| Alert logic | UNKNOWN, NORMAL, WARNING, hysteresis and recovery match spec | deterministic tests and/or measured demo |
| Integrated demo | Real telemetry + simulated GPS + on-device warning shown | video/screenshot and honest test report |

Record PASS/FAIL/NOT RUN separately for simulated and hardware tests. Never claim hardware success based on compiling or mock data. Avoid heating hardware with unsafe methods; use reasonable demo thresholds or a clearly identified synthetic test input for boundary tests.

## Timebox and fallback
Budget about 7–8 productive hours including setup and delivery; hardware/network bring-up is the largest uncertainty. First get a working baseline (roughly 1–2.5 h with environment setup), then implement/test firmware warning and host app (2–3 h), integrate/test (1–1.5 h), reserve at least 1–1.5 h for documentation, PR and presentation. Stop adding features by late afternoon and preserve working commits.
If Ethernet fails, inspect J4 external power and network setup first. Try a reachable local broker if the public broker is unavailable. Serial-to-MQTT bridging is optional only if actual serial telemetry is verified. If the hardware cannot be brought up in time, demonstrate the host app using explicitly labelled simulated input; disclose the failed/not-run hardware checks. Do not sacrifice the submission window chasing optional work.

## Final deliverables
- Fork and development-branch PR (in the fork unless organizers explicitly require another target; no upstream merge).
- Project concept, use case, sequence diagram and concise English presentation, including actual test results and limitations.
- README extension or separate project README: exact build/flash/run commands, topic contract, demo steps and screenshots/video if available. Preserve upstream attribution and licenses.
- Jira optional; skip if it delays core deliverables. The owner reviews and submits the actual form, verifies deadline/time and PR target with the organizers.
- Record assistance transparently: AI-assisted design/coding/documentation; owner verifies, understands and approves final work. Do not represent unverified output as an independent working implementation.
