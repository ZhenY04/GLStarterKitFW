# Demo presentation

## 1. Use case

A station operator wants to locate a wired environmental monitoring station and see its last reported temperature and humidity. The station's identity remains the same as the simulated GPS coordinates change.

## 2. System

The workshop STM32 firmware samples the DHT11 and publishes over Ethernet. The PC simulator publishes GPS updates for one object ID. The dashboard subscribes to the exact object and Device ID topics and renders the latest state with Leaflet and OpenStreetMap. This project reuses the workshop firmware, board drivers and MQTT publisher. The final firmware lowers the MQTT temperature reporting threshold from 1.0 °C to 0.1 °C, matching the board Display. The humidity threshold remains 1 percentage point. The Python tools, dashboard and smoke test are new project code developed with Codex assistance.

```mermaid
sequenceDiagram
    participant Board as STM32 / DHT11
    participant Broker as MQTT broker
    participant GPS as GPS simulator
    participant Dashboard
    Dashboard->>Broker: Subscribe to three configured topics
    Board->>Broker: Publish first reading and later changes
    Broker-->>Dashboard: Temperature and humidity
    GPS->>Broker: Publish first simulated location
    Broker-->>Dashboard: Location JSON
    Dashboard->>Dashboard: Place marker and display readings
    GPS->>Broker: Publish second simulated location
    Broker-->>Dashboard: Location JSON
    Dashboard->>Dashboard: Move marker
```

## 3. Live walkthrough

1. Start the dashboard using the [restart checklist](README.md#resume-the-demo-after-an-ubuntu-restart). Point out the broker indicator, empty climate values and waiting location before the board reset and GPS publications.
2. For the hardware path, reset the board after subscribing and show the first temperature and humidity. For the host-only path, use the local smoke test and show the **Simulated climate** label.
3. Publish the first synthetic coordinate and show the station name and marker. Publish the second and show the new position.
4. Publish malformed location data, point out the last-valid label, then resend the second valid coordinate. Explain that climate values are change-triggered and that last-received timestamps indicate when the dashboard saw each reading.

## 4. Verification and limitations

See [PROGRESS.md](../PROGRESS.md) for the final results and historical checks. Host-only results cover MQTT transport and dashboard behavior with synthetic input. A hardware demo requires a connected board, Ethernet and a reachable broker. The web map requires Internet access.

Firefox host-only evidence: [Waiting](evidence/waiting.png) · [First position](evidence/first.png) · [Second position](evidence/second.png) · [Invalid update, last valid position](evidence/invalid.png). Both climate readings and GPS positions in these captures are synthetic.

Firefox hardware evidence: [Real climate, waiting for GPS](evidence/hardware-waiting.png) · [First position](evidence/hardware-first.png) · [Second position](evidence/hardware-second.png) · [Invalid update, last valid position](evidence/hardware-invalid.png). The STM32 supplied the climate readings. The GPS coordinates were simulated.

The integration screenshots used the original workshop baseline, Windows Wi-Fi Internet Connection Sharing on the board-facing Ethernet adapter, and the public workshop MQTT broker. The board displayed `ETH on  MQTT on` and reported 22.9 °C and 47% relative humidity. The dashboard showed both values with their reception timestamps while the marker moved.

The final 0.1 °C firmware passed the debug build and OpenOCD flash verification. After reset, the running dashboard received 23.9 °C and 45% relative humidity, then showed a fresh 24.0 °C MQTT publication. This confirmed a 0.1 °C update on hardware. GPS remained valid throughout the check.
