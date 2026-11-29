# Project progress and verification log
Last updated: 2026-11-29. Full P0 acceptance remains pending hardware verification.

## Current status
- [x] Workshop requirements and public repositories reviewed in planning conversation.
- [x] User forked GLStarterKitFW; fork access and baseline source inspected.
- [x] MVP concept and acceptance criteria documented.
- [x] User reports VirtualBox and Extension Pack downloaded; Ubuntu ISO selected and VM created (4 GiB RAM, 4 vCPU, 60 GiB). Ubuntu boot/install started.
- [x] Ubuntu installation reached the first-run desktop welcome screen (owner screenshot).
- [x] Owner selected baseline-first reduced MVP (3–4-hour target); embedded warning is optional, not required.
- [x] Ubuntu 24.04.4 LTS, Git, curl, Python and Codex CLI available.
- [ ] Install remaining system packages and verify the Arm GNU toolchain and OpenOCD.
- [x] Existing `environmental-monitor` checkout tracks the owner fork and all four submodules are initialized at their pinned revisions.
- [ ] Baseline firmware builds.
- [ ] ST-LINK USB passthrough, flash and hardware sensor readings verified.
- [ ] Board Ethernet and broker connection verified.
- [x] Host-only MQTT and dashboard HTTP state smoke test passed with simulated location and climate.
- [x] Firefox verified the map, live marker movement and last-valid state with simulated input.
- [ ] Integrated hardware demo and evidence captured.
- [x] English run instructions, MQTT contract, use case, sequence diagram and presentation outline in [dashboard/](dashboard/README.md).
- [ ] Final evidence, fork push, owner review and submission.

Optional after P0 and delivery readiness: [ ] one owner-approved embedded extension (temperature warning preferred). It is not a P0 completion criterion.

The firmware application source is unchanged. The host application, smoke test and draft delivery materials were developed with Codex assistance. Host-side climate input in the smoke test is simulated.

## Next action
Complete the privileged Ubuntu package installation and connect the board through VirtualBox ST-LINK USB passthrough. Identify and test the existing board firmware first. Build the baseline with the debug preset. If the installed firmware requires replacement, confirm the target with the owner before flashing. Start the subscriber before resetting the board and record actual climate and broker evidence. Keep P1 deferred until full P0 acceptance and owner approval.

## Evidence log
| Date/time | Stage | Command/test | Result | Evidence / next action |
| --- | --- | --- | --- | --- |
| 2026-11-28 | Planning | GitHub source inspection | PASS (read only) | Base commit 6c598285cb57763566bb6f00131e3a968933fba9 |
| 2026-11-28 | VM setup | User started Ubuntu installer | STARTED | Historical entry |
| 2026-11-29 | VM setup | First-run desktop welcome screen | PASS (installation reached desktop) | Owner screenshot; toolchain and reboot not independently tested |
| 2026-11-29 | Scope | Baseline-first plan approved | PASS (planning only) | 3–4-hour target; P1 deferred |
| 2026-11-29 | Environment | Ubuntu/tool versions, Git status and recursive submodule status | PASS (partial setup) | Ubuntu 24.04.4 LTS, Git 2.43.0, Python 3.12.3, Codex CLI 0.172.0; clean starting branch at `ba3e981`; four pinned submodules present |
| 2026-11-29 | Installation | System tool discovery, `sudo -n true`, Python venv | BLOCKED | CMake, Ninja, Arm toolchain, OpenOCD and Mosquitto missing at initial check; sudo requires an owner password; ensurepip unavailable |
| 2026-11-29 | USB discovery | `lsusb` | FAIL (prerequisite) | Guest sees only root hubs and VirtualBox USB Tablet; no ST-LINK device |
| 2026-11-29 | Broker endpoint | VM TCP connect to `test.mosquitto.org:1883` | PASS (VM only) | TCP connection established; board Ethernet and MQTT session still untested |
| — | Baseline firmware build | cmake --preset debug; cmake --build --preset debug | NOT RUN | — |
| — | Hardware flash / sensors / network | — | NOT RUN | — |
| 2026-11-29 | Host smoke test | `dashboard/smoke_test.py` against loopback aMQTT 0.12.2 | PASS (simulation) | Flask 3.1.3 and Paho MQTT 2.2.0 installed temporarily under `/tmp`. Verified initial waiting, malformed input, rejection of invalid coordinates/identity, last-valid state, second valid update, exact device topic filtering and both climate values/timestamps. Paho emitted disconnect diagnostics from one-shot publishers; all expected messages were observed by the dashboard. |
| 2026-11-29 | Browser map | Firefox 147 WebDriver BiDi, one session with live MQTT updates | PASS (simulation) | Verified waiting without a marker, rendered OpenStreetMap tiles, both simulated climate values, marker move after the second location and label after malformed JSON. Screenshots in [dashboard evidence](dashboard/DEMO.md#4-verification-and-limitations). |
| — | End-to-end board and map demo | — | NOT RUN | Real DHT11 data and hardware integration pending |

## Session handoff template
- Current branch / commit:
- Completed changes and tests (with actual results):
- Hardware evidence vs simulated evidence:
- Known blockers and limitations:
- Next smallest useful task:
- Owner action required:
