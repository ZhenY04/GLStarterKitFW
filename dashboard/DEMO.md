# Demo presentation

## 1. Use case

A station operator wants to locate a wired environmental monitoring station and see its last reported temperature and humidity. The station's identity remains the same as the simulated GPS coordinates change.

## 2. System

The workshop STM32 firmware samples the DHT11 and publishes over Ethernet. The PC simulator publishes GPS updates for one object ID. The dashboard subscribes to the exact object and Device ID topics and renders the latest state with Leaflet and OpenStreetMap. The firmware, board drivers and MQTT publisher come from the upstream workshop. The Python tools, dashboard and smoke test are new project code developed with Codex assistance.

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

1. Open the dashboard and point out the broker indicator, empty climate values and waiting location.
2. For the hardware path, reset the board after subscribing and show the first temperature and humidity. For the host-only path, use the local smoke test and show the **Simulated climate** label.
3. Publish the first synthetic coordinate and show the station name and marker. Publish the second and show the new position.
4. Publish malformed location data and point out the last-valid label. Explain that climate values are change-triggered and that last-received timestamps indicate when the dashboard saw each reading.

## 4. Verification and limitations

Use the actual PASS, FAIL and NOT RUN results in [PROGRESS.md](../PROGRESS.md). Host-only results cover MQTT transport and dashboard behavior with synthetic input. A hardware demo requires a connected board, Ethernet and a reachable broker. The web map requires Internet access. See [run instructions](README.md) for the commands used in the walkthrough.

Firefox host-only evidence: [Waiting](evidence/waiting.png) · [First position](evidence/first.png) · [Second position](evidence/second.png) · [Invalid update, last valid position](evidence/invalid.png). Both climate readings and GPS positions in these captures are synthetic.

Firefox hardware evidence: [Real climate, waiting for GPS](evidence/hardware-waiting.png) · [First position](evidence/hardware-first.png) · [Second position](evidence/hardware-second.png) · [Invalid update, last valid position](evidence/hardware-invalid.png). The STM32 supplied the climate readings. The GPS coordinates were simulated.

The verified demo used the unchanged workshop firmware, a cable from the board to the Windows host, Wi-Fi Internet Connection Sharing to the board-facing Ethernet adapter, and the public workshop MQTT broker. The board displayed `ETH on  MQTT on` and reported 22.9 °C and 47% relative humidity. The dashboard showed both values with their reception timestamps while the marker moved.
