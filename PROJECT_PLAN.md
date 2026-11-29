# Smart City Environmental Monitoring Station
## Baseline-first MVP — GlobalLogic Embedded Challenge

Updated 2026-11-29: this reduced scope replaces the earlier 7–8-hour plan. Target 3–4 hours of focused work, not a guarantee. Read AGENTS.md, CONTEXT.md, DEVELOPMENT_GUIDE.md and PROGRESS.md before starting.

## Goal
Build a small, demonstrable end-to-end system using the workshop STM32F407 Discovery + GL extension board. Reuse the existing FreeRTOS firmware for DHT11 temperature/humidity acquisition and MQTT publishing over Ethernet. Develop a PC-side simulated GPS publisher and a simple MQTT-driven OpenStreetMap dashboard. The owner should understand, operate, test and explain the system and distinguish reused firmware from new AI-assisted code.

The workshop example requires a uniquely identified city object, simulated GPS, MQTT location publication, a map marker that moves when coordinates change, and explicit handling of missing/invalid location. An environmental monitoring station is a suggested object. Actual climate telemetry is our chosen integration. No firmware feature extension is required for the reduced MVP. Submission target: 29 November 2026; final demonstration and kit return: 30 November.

## P0 — required baseline, in this order
1. Verify environment and inspect existing firmware. If the board already runs suitable workshop firmware, first test it without reflashing. Otherwise build the unchanged firmware, confirm target and flash. Validate real climate data, Ethernet and MQTT. Record actual evidence.
2. Implement a small host application: simulated GPS publisher, MQTT subscriber, object identity and map dashboard. Use existing temperature/humidity topics unchanged. Implement location validation and marker updates. Host-only testing may proceed while hardware is blocked.
3. Integrate real board telemetry with simulated location using one configured device ID and object ID. Display name, temperature, humidity, last-known values and location. Verify marker moves after a second valid MQTT location; invalid/missing input must not create a misleading marker.
4. Capture evidence (screenshots, logs, short demo if possible), document exact run steps, actual test results and limitations, and prepare a concise English presentation, use case, sequence diagram and fork/branch submission. Reserve time for owner walkthrough and submission before any extension.

P0 should remain a working standalone milestone. Do not change firmware application logic for P0 unless a narrowly scoped fix is necessary for baseline operation. No need to rewrite working drivers, RTOS, networking or MQTT.

## Architecture (P0)
```mermaid
flowchart TD
    D[DHT11 climate sensor] --> F[Existing STM32 FreeRTOS firmware]
    F -->|Ethernet TCP MQTT| B[MQTT broker]
    G[New PC GPS simulator] -->|MQTT location JSON| B
    B --> H[New PC subscriber and state cache]
    H --> V[New local web dashboard: Leaflet and OSM]
```
Reused: board support, DHT11, FreeRTOS, display, Ethernet, TCP/IP and MQTT client/publishers. New: object/location publisher, host MQTT integration, map/UI, validation and documentation. Physical bring-up and end-to-end testing are meaningful engineering work even if firmware is unchanged. Do not claim reused upstream features as new development.

## MQTT interface
Default existing broker: test.mosquitto.org:1883 (public, plain TCP, QoS 0, no retain). Use a reachable local broker if necessary.
| Topic | Payload | Source |
| --- | --- | --- |
| SBC/<Device ID>/temperature | decimal Celsius, e.g. 23.0 | existing MCU |
| SBC/<Device ID>/humidity | integer relative humidity %, e.g. 45 | existing MCU |
| smartcity/objects/<object-id>/location | JSON below | new PC simulator |

Device ID is 24 uppercase hexadecimal characters derived from MCU UID. Configure the selected board ID and a unique object ID; do not mix telemetry from other boards. Configure broker/port as needed. Do not commit personal locations, credentials or actual board identifiers.

```json
{"id":"env-demo-unique","type":"environment_station","name":"Demo Environment Station","latitude":57.689,"longitude":11.974}
```
Use synthetic coordinates and a unique object ID for the actual demo. Validate matching ID, nonempty name/type, finite numeric lat/lon in [-90,90] and [-180,180]; reject booleans and malformed JSON. Before valid location show waiting; on invalid update show error or clearly labelled last valid location, never invent (0,0). Allow repeated publication or manual resend, since MQTT messages are non-retained.

Existing climate telemetry is change-triggered, not a heartbeat. Subscribe before resetting board to capture initial readings; show last-received values and timestamps, broker connection and data availability separately. Do not infer board offline solely from unchanged readings. Clearly label simulated GPS and any simulated climate input.

## Implementation
Suggested simple stack: Python 3, Paho MQTT, Flask, Leaflet/OpenStreetMap with attribution. A local Flask JSON endpoint and browser polling are enough; alternatively use a simpler equivalent if verified. Keep host files under dashboard/, use a Python virtual environment and small dependency list. A standalone GPS script or small CLI that publishes two test locations is sufficient. No databases, WebSocket servers, cloud deployment, accounts or elaborate frontend. Verify malformed input, two valid locations and telemetry mapping. Keep the dashboard usable even when board data are absent.

## Use case and sequence (P0)
Actor: station operator. The board reports environmental readings; a PC simulator supplies the station location. The operator sees the station marker, temperature and humidity. Changing simulated coordinates moves the marker. Missing/invalid data is labelled and does not produce a fake reading.
```mermaid
sequenceDiagram
    participant S as DHT11
    participant F as STM32 FreeRTOS
    participant B as MQTT broker
    participant G as GPS simulator
    participant D as Dashboard
    D->>B: Subscribe to configured topics
    G->>B: Publish simulated object location
    B-->>D: Location JSON
    S->>F: Valid temperature/humidity
    F->>B: Publish telemetry on first reading/change
    B-->>D: Climate telemetry
    D->>D: Display marker and last-known values
    G->>B: Publish second valid location
    B-->>D: Location update
    D->>D: Move marker
```

## Acceptance and evidence
| Check | Expected |
| --- | --- |
| Baseline | Existing firmware runs or unchanged firmware builds and flashes; record which path |
| Real hardware | Selected board reports actual temperature/humidity over MQTT |
| Location | Correct marker with name; second valid MQTT coordinate moves marker |
| Missing/invalid data | Explicit waiting/error/last-valid state; no misleading marker |
| Integration | Dashboard shows board readings and simulated GPS together |
| Delivery | Reproducible instructions, actual test results, demo evidence and concise presentation |

Record PASS/FAIL/NOT RUN separately for hardware and simulation. If hardware cannot be brought up, host-only MQTT simulation is a partial fallback, not a passed full MVP. Do not fabricate results, silently substitute mock data or claim a hardware test from a successful build.

## P1 — optional, only after P0 verified and delivery ready
Choose at most one small extension with owner approval and enough remaining time. Preferred: MCU temperature warning with hysteresis, because it demonstrates original embedded application development. Example NORMAL to WARNING at >= 28.0 C, return to NORMAL at < 27.0 C; initial UNKNOWN until first valid reading. Use integer tenths (280,270), demonstration thresholds only. Publish on SBC/<Device ID>/environment/status (NORMAL/WARNING), make latest state available after reconnect or periodically, preserve pending state on failure, and show device-reported status on dashboard. Test state transitions, compile and verify hardware if possible. Do not use a host-derived status as if it came from MCU.

The DHT11 listener slots are occupied; prefer reusing TemperaturePublisher task and its queue, do not block sensor or MQTT agent callbacks. Check existing reporting threshold and its effect on boundary detection. See DEVELOPMENT_GUIDE.md for constraints. If this extension threatens the working P0 or delivery, skip or revert only the extension. Other possibilities (LED/display changes, remote control, motion sensors, history graphs, Jira) are deferred; do not implement without a new owner decision.

## Timebox and fallback
Target roughly 3.5 hours, adjusted to actual start/deadline:
- 60 min: environment, clone, baseline build if needed.
- 45 min: board bring-up and MQTT verification.
- 45 min: host simulator and map MVP (can begin sooner if bring-up blocked).
- 30 min: integration, validation and evidence.
- 30 min: docs, presentation outline, review and submission; protect additional owner understanding time if necessary.
Stop unproductive environment debugging at the timebox, log errors and move to host-only work. Check J4 external power and correct network topology first for Ethernet; local broker is an option if reachable from both endpoints. No speculative serial bridge or major firmware refactor. Stop all optional work before final delivery window. A reliable small demo is preferred over feature count.

## Deliverables
- Push meaningful commits to environmental-monitor in the user's fork; prepare PR for owner review if required, no upstream merge. Owner verifies submission form, deadline and PR target.
- Minimal run instructions, topic contract, use case, sequence diagram, actual test evidence/limitations and concise English presentation.
- Record AI assistance transparently; owner performs real verification and understands and approves final work.
- Preserve upstream license notices and attribution; do not publish private event attachments.
