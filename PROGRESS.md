# Project progress and verification log
Last updated: 2026-11-29. P0 hardware and host acceptance verified. The fork branch is pushed, its review PR is open, and the owner reported completing the remote code review.

## Current status
- [x] Workshop requirements and public repositories reviewed in planning conversation.
- [x] User forked GLStarterKitFW; fork access and baseline source inspected.
- [x] MVP concept and acceptance criteria documented.
- [x] User reports VirtualBox and Extension Pack downloaded; Ubuntu ISO selected and VM created (4 GiB RAM, 4 vCPU, 60 GiB). Ubuntu boot/install started.
- [x] Ubuntu installation reached the first-run desktop welcome screen (owner screenshot).
- [x] Owner selected baseline-first reduced MVP (3–4-hour target); embedded warning is optional, not required.
- [x] Ubuntu 24.04.4 LTS, Git, curl, Python and Codex CLI available.
- [x] Arm GNU toolchain, CMake, Ninja, OpenOCD and Mosquitto available through temporary, user-space installs.
- [x] Existing `environmental-monitor` checkout tracks the owner fork and all four submodules are initialized at their pinned revisions.
- [x] The original workshop baseline and the final 0.1 °C MQTT threshold build both passed with the debug preset.
- [x] ST-LINK USB passthrough verified in Ubuntu (`0483:374b`, ST-LINK/V2.1).
- [x] OpenOCD SWD access and STM32 Device ID read verified.
- [x] Previous Flash backed up locally and unchanged workshop baseline flashed and verified.
- [x] Final 0.1 °C firmware flashed and verified. A 23.9 to 24.0 °C MQTT update reached the live dashboard.
- [x] Real DHT11 temperature and humidity received over MQTT.
- [x] Board Ethernet and broker connection verified.
- [x] Host-only MQTT and dashboard HTTP state smoke test passed with simulated location and climate.
- [x] Firefox verified the map, live marker movement and last-valid state with simulated input.
- [x] Integrated hardware demo and evidence captured.
- [x] English run instructions, MQTT contract, use case, sequence diagram and presentation outline in [dashboard/](dashboard/README.md).
- [x] Final hardware evidence and submission materials prepared.
- [x] Owner walkthrough completed. Humidity changed during the manual test; a fresh temperature publication was not reproduced during that step.
- [x] `environmental-monitor` pushed to the owner fork and [PR #1](https://github.com/ZhenY04/GLStarterKitFW/pull/1) opened against the fork's `main`. The PR remains open and unmerged.
- [x] Owner reported that the remote code review found no obvious delivery-blocking defects.

Optional after P0 and delivery readiness: [ ] one owner-approved embedded extension (temperature warning preferred). It is not a P0 completion criterion.

The final firmware reuses the workshop application and lowers its MQTT temperature reporting threshold from 1.0 °C to 0.1 °C. Humidity reporting remains at 1 percentage point. The host application, smoke test and delivery materials were developed with Codex assistance. Host-side climate input in the smoke test is simulated.

## Next action
Preserve the verified P0 firmware and follow the [restart checklist](dashboard/README.md#resume-the-demo-after-an-ubuntu-restart) before the next live demo. Keep PR #1 open for review. Event submission status was not recorded here.

## Evidence log

Entries record the result at the time of each check. Later entries record the resolution of earlier blockers and the final hardware verification.
| Date/time | Stage | Command/test | Result | Evidence / next action |
| --- | --- | --- | --- | --- |
| 2026-11-28 | Planning | GitHub source inspection | PASS (read only) | Base commit 6c598285cb57763566bb6f00131e3a968933fba9 |
| 2026-11-28 | VM setup | User started Ubuntu installer | STARTED | Historical entry |
| 2026-11-29 | VM setup | First-run desktop welcome screen | PASS (installation reached desktop) | Owner screenshot; toolchain and reboot not independently tested |
| 2026-11-29 | Scope | Baseline-first plan approved | PASS (planning only) | 3–4-hour target; P1 deferred |
| 2026-11-29 | Environment | Ubuntu/tool versions, Git status and recursive submodule status | PASS (partial setup) | Ubuntu 24.04.4 LTS, Git 2.43.0, Python 3.12.3, Codex CLI 0.172.0; clean starting branch at `ba3e981`; four pinned submodules present |
| 2026-11-29 | Installation | System tool discovery, `sudo -n true`, Python venv | BLOCKED | CMake, Ninja, Arm toolchain, OpenOCD and Mosquitto missing at initial check; sudo requires an owner password; ensurepip unavailable |
| 2026-11-29 | User-space tooling | CMake 3.31.10, Ninja 1.13.2, Arm GNU 13.2.Rel1 (GCC 13.2.1), OpenOCD 0.12.0 and Mosquitto 2.0.18 | PASS | Tools verified under `/tmp`; use a standard system install for persistence. Dashboard venv created in the ignored `dashboard/.venv/` directory. |
| 2026-11-29 | USB discovery | `lsusb -d 0483:` and OpenOCD ST-LINK/STM32F4 probe | FAIL (prerequisite) | No STMicroelectronics USB device. OpenOCD loaded configs and reported `Error: open failed`. Owner asked to connect ST-LINK and attach it to the VM. |
| 2026-11-29 | Broker endpoint | VM TCP connect and `mosquitto_sub -d` on `test.mosquitto.org:1883` | PASS (VM only) | Successful CONNACK and QoS 0 SUBACK; the diagnostic subscriber timed out waiting for data on the unused test topic. Board Ethernet and MQTT session still untested. |
| 2026-11-29 | Baseline firmware build | `cmake --preset debug`; `cmake --build --preset debug`; `arm-none-eabi-readelf -h`; `arm-none-eabi-size` | PASS | Produced ELF, HEX, BIN and MAP under `build/debug/`. ARM ELF32 hard-float, text 168164 B, data 120 B, BSS 79624 B. Four unused-parameter warnings from fetched FreeRTOS+TCP and coreMQTT Agent sources. BIN SHA-256: `46dd607b771d6a095d8b9b2787fceb1531a5a7cca3e9db92a03831f0352d718d`. |
| 2026-11-29 | Firmware tests | `ctest --test-dir build/debug --output-on-failure` | NO TESTS CONFIGURED | CTest ran and found no firmware test cases. Hardware verification is recorded below. |
| 2026-11-29 | Host smoke test | `dashboard/smoke_test.py` against loopback aMQTT 0.12.2 | PASS (simulation) | Flask 3.1.3 and Paho MQTT 2.2.0 installed temporarily under `/tmp`. Verified initial waiting, malformed input, rejection of invalid coordinates/identity, last-valid state, second valid update, exact device topic filtering and both climate values/timestamps. Paho emitted disconnect diagnostics from one-shot publishers; all expected messages were observed by the dashboard. |
| 2026-11-29 | Browser map | Firefox 147 WebDriver BiDi, one session with live MQTT updates | PASS (simulation) | Verified waiting without a marker, rendered OpenStreetMap tiles, both simulated climate values, marker move after the second location and label after malformed JSON. Screenshots in [dashboard evidence](dashboard/DEMO.md#4-verification-and-limitations). |
| 2026-11-29 | Mosquitto confirmation | Local Mosquitto 2.0.18, dashboard venv with Paho 2.1.0, smoke test, Firefox and broker restart | PASS (simulation) | Final smoke test and Firefox checks passed, including rejection of nonstandard JSON constants. The one-shot disconnect diagnostics observed under Paho 2.2.0 were absent. Restart test verified disconnected status, preserved location and a new humidity message after reconnect. |
| 2026-11-29 | USB passthrough and SWD | `lsusb`; OpenOCD `init; targets; shutdown` | PASS (USB), BLOCKED (SWD) | Ubuntu enumerated ST-LINK/V2.1 `0483:374b`. OpenOCD reported `LIBUSB_ERROR_ACCESS`; owner asked to grant a temporary ACL on the specific USB node. |
| 2026-11-29 | Hardware connections | Owner report and schematic v1.1 review | PENDING | External power and Ethernet were disconnected. The schematic labels the DC 12 V connector J3 and the development guide refers to J4. Verify the actual board and supplied adapter before energizing the external input. |
| 2026-11-29 | SWD access and identity | USB node ACL check; OpenOCD `init` and `read_memory` | PASS | Temporary ACL verified. OpenOCD detected a Cortex-M4 r0p1 and read three factory UID words. Confirmed the 24-character Device ID locally without putting it in the repository. No reset or flash was performed. |
| 2026-11-29 | Real telemetry subscription | Prepare exact Device ID subscriptions | BLOCKED | Execution approval rejected sending a hardware Device ID in a topic to the default public broker. Owner asked to approve that specific destination or select a private broker. |
| 2026-11-29 | Board network setup | Owner connected board Ethernet to Windows ICS | READY (owner report) | Windows Wi-Fi provides Internet; board-facing Ethernet is `192.168.137.1/24`. Owner confirmed the physical 12 V input is marked J4. |
| 2026-11-29 | Real telemetry subscription | Mosquitto subscriber on the owner-approved public broker | PASS (subscription only) | MQTT CONNACK and SUBACK received for both exact board climate topics. Dashboard connected and waiting for real readings. Owner notified to connect the matching J4 supply. |
| 2026-11-29 | Existing firmware after J4 power | Owner observation, OpenOCD reset/run, SWD snapshot, VM TCP probe and MQTT subscription | PENDING | Owner reported Display backlight with no characters and no steady Ethernet LED before reset. On-board MCU resumed in Thread mode with clear CFSR/HFSR and enabled Ethernet MAC clocks. The installed reset vector differs from the baseline ELF's reset vector. VM TCP port 5000 timed out over VirtualBox NAT and neither board climate topic delivered a reading. Check the Windows Ethernet link and subnet directly next. |
| 2026-11-29 | Existing application and Windows route | Owner Display report and Windows `Get-NetAdapter`, `ping`, `Test-NetConnection` | BLOCKED | Display showed a music-player application after reset. Windows reported Ethernet links at 100 Mbps and 1 Gbps, but the test to `192.168.137.42:5000` selected WLAN with source `192.168.1.52` and timed out. Identify the board-facing adapter and fix the ICS route separately. Owner asked to approve a local backup followed by baseline flashing. |
| 2026-11-29 | Baseline flash | OpenOCD Flash readback, `program ... verify reset exit`, and PC-to-ELF mapping | PASS | With owner authorization, backed up the full 1,048,576-byte prior image locally. ELF checksum matched. OpenOCD reported `Verified OK` and reset. A runtime PC mapped to FreeRTOS `prvIdleTask` with clear fault registers. |
| 2026-11-29 | Baseline network state | SWD UI snapshot and Windows IPv4/route report | PASS (Ethernet link), BLOCKED (broker) | Baseline UI link flag was true and its broker flag false. Windows assigned `192.168.137.1/24` to interface 46, but routed `192.168.137.42` through the WLAN default route. Confirm the physical board-facing adapter and recheck ICS. Dashboard still had no climate samples. |
| 2026-11-29 | Windows ICS and board Ethernet | Owner cable test, `Get-NetIPAddress`, `Find-NetRoute`, Display; guest ICMP and TCP echo | PASS (hardware) | Cable test identified interface 38 as board-facing. Wi-Fi ICS was moved to it. The owner confirmed `192.168.137.1/24` and a direct route on that interface, with `ETH on  MQTT on` on the Display. Ubuntu received 2/2 ping replies and the board echoed `hello\n` on TCP 5000. |
| 2026-11-29 | DHT11 via MQTT | Exact-topic Mosquitto subscriber and dashboard `/state` | PASS (hardware) | At 18:01:43 UTC the board delivered `SBC/[Device ID]/temperature 22.9` and `SBC/[Device ID]/humidity 47`. Both showed in dashboard state as STM32 climate with reception timestamps. |
| 2026-11-29 | Hardware dashboard integration | Firefox WebDriver BiDi, `dashboard/gps.py`, public MQTT broker | PASS (hardware climate, simulated GPS) | One browser session verified real climate shown with no initial marker, marker movement from (57.689, 11.974) to (57.704, 11.966), and preservation of the second position with a last-valid label after malformed JSON. [Screenshots](dashboard/DEMO.md#4-verification-and-limitations). |
| 2026-11-29 | Owner acceptance walkthrough | Live dashboard, board buttons, sensor change, two valid GPS updates and malformed GPS update | PASS (display, controls, humidity update and GPS behavior); NOT OBSERVED (manual temperature update) | Owner confirmed the dashboard, board buttons, humidity updates, marker movement and invalid-location handling. The attempted manual temperature change did not produce a new reading the owner could observe. A subsequent dashboard check showed a cached STM32 temperature of 24.8 °C at 18:27:15 UTC; this reading was not attributed to the manual stimulus. Valid GPS was restored and the dashboard remained connected. |
| 2026-11-29 | Temperature threshold adjustment | Debug configure and build with 0.1 °C MQTT threshold | PASS (build) | Changed the climate publisher's subscription threshold from 10 to 1 tenth of a degree. At this stage the dashboard was still connected to the previously flashed P0 firmware. The subsequent row records the new firmware on hardware. |
| 2026-11-29 | 0.1 °C firmware hardware verification | SWD board identity check, OpenOCD program/verify/reset, runtime threshold reads and live dashboard | PASS (hardware) | OpenOCD reported `Verified OK`. Runtime MQTT and Display temperature thresholds both read as 1 tenth of a degree. After reset, the existing dashboard received fresh readings of 23.9 °C and 45% relative humidity at 18:49:04 UTC, then displayed a fresh 24.0 °C publication at 18:49:37 UTC. GPS remained valid throughout. |
| 2026-11-29 | Fork delivery and remote review | Git push, GitHub PR verification and owner review report | PASS | Pushed the full branch to the owner fork and verified PR #1 targets its `main` from its `environmental-monitor` branch. Remote head at initial delivery was `b064a36`. The owner reported no obvious delivery-blocking defects. |
| 2026-11-29 | Restart preparation | Existing venv import check and private demo configuration | PASS (prerequisites checked) | Flask 3.1.3 and Paho MQTT 2.1.0 were available in the workspace venv. Demo identity was saved in the Ubuntu user's private configuration outside Git. The live dashboard remained online. A full Ubuntu reboot rehearsal was not performed. |

## Session handoff template
- Current branch / commit:
- Completed changes and tests (with actual results):
- Hardware evidence vs simulated evidence:
- Known blockers and limitations:
- Next smallest useful task:
- Owner action required:
