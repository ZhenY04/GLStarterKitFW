# Development guide and source map
This is an original engineering summary for the environmental monitoring prototype, not a redistribution of event attachments. Follow AGENTS.md and CONTEXT.md. PROJECT_PLAN.md defines the scope; PROGRESS.md records evidence.

## Start in the Ubuntu guest
Windows host with VirtualBox, Ubuntu 24.04.4 Desktop AMD64 selected; initial VM configuration 4 GiB RAM, 4 vCPU, 60 GiB virtual disk. Ubuntu installation reached its first-run desktop welcome screen (owner screenshot); environment tools and hardware are not yet verified. Use the host's actual account and local settings.

Official environment references:
- [Workshop firmware](https://github.com/SBCVika/GLStarterKitFW)
- [Workshop environment bootstrap](https://github.com/SBCVika/VMGLStarterKit) (README references [embedded-dev-bootstrap](https://github.com/dhariach/embedded-dev-bootstrap); inspect scripts before running)
- [Codex CLI](https://developers.openai.com/codex/cli)
- [VirtualBox](https://www.virtualbox.org/wiki/Downloads)

Check git, CMake >= 3.24, Ninja, Arm GNU Toolchain (gcc/g++/ar/ranlib/objcopy/size), OpenOCD and Python 3. Use official Ubuntu bootstrap instructions if needed; ask owner before privileged installs, large downloads or system/network changes. VM Internet: NAT initially; board-facing network can use a second bridged adapter per workshop guidance. USB 3 controller and ST-LINK USB passthrough need verification; avoid taking unrelated USB devices. User must connect physical hardware.

```sh
git clone --recurse-submodules --branch environmental-monitor https://github.com/ZhenY04/GLStarterKitFW.git
cd GLStarterKitFW
git submodule update --init --recursive
git status
git --version
cmake --version
ninja --version
arm-none-eabi-gcc --version
arm-none-eabi-g++ --version
openocd --version
cmake --preset debug
cmake --build --preset debug
ls -lh build/debug/embedded_workshop.*
```
For an existing clone: fetch origin and switch to environmental-monitor (track origin/environmental-monitor if no local branch). Do not reset or overwrite local changes. First configure requires Internet and pulls pinned dependencies. Keep build/ and dependencies untracked. Upstream AGENTS.md states there is no configured automated test suite.

## Board bring-up
P0 is baseline-first: if the board already runs the appropriate firmware, verify its behavior before reflashing. Build the unchanged firmware when needed; make no application feature changes until P0 is working and delivery is ready.

Hardware: STM32F407VGT6 Cortex-M4F, GL extension board, DHT11 climate sensor, WH1602W Display, ST-LINK/V2, KSZ8081 Ethernet PHY. LSM9DS1 motion sensor and other extension peripherals are possible but not needed here. Check actual connectors against schematic/photos; the event's Ethernet troubleshooting guidance identifies J4 as requiring external power for PHY initialization. Verify correct supplied power and polarity before plugging anything in; do not guess voltage or pinout. The board and extension are borrowed hardware; no destructive modifications.

- Connect correct ST-LINK data cable, capture ST-LINK in VM and confirm with lsusb; ensure appropriate udev permissions.
- Use .vscode/launch.json Debug STM32F407 or an equivalent OpenOCD command validated against the installed OpenOCD version and config paths. Do not flash until owner confirms correct target is connected. Official config uses interface/stlink-v2.cfg, target/stm32f4x.cfg and adapter speed 1800. Flash the ELF, reset/run; inspect board display and console.
- Baseline static IPv4: board 192.168.137.42/24, gateway/DNS 192.168.137.1; TCP echo port 5000. Windows Internet Connection Sharing is the upstream README's expected topology. Connect the board via Ethernet to the appropriate host adapter; check that the shared interface actually has .1 and that the VM can reach board/broker. Avoid conflicting addresses. If using DHCP, first verify the network has a DHCP server and review config/FreeRTOSIPConfig.h (ipconfigUSE_DHCP) plus endpoint/UI assumptions. Do not change DHCP solely because the VM itself uses NAT.
- If Windows has multiple Ethernet adapters, compare `Get-NetAdapter` with the board cable unplugged and plugged in to identify the board-facing adapter. Share the Internet-facing adapter to that Ethernet adapter. Verify that `Get-NetIPAddress` shows `192.168.137.1/24` on it and `Find-NetRoute -RemoteIPAddress 192.168.137.42` selects its on-link route.
- Baseline diagnostics: ping 192.168.137.42 from a host with a route; printf 'hello\n' | nc 192.168.137.42 5000; use mosquitto_sub or MQTT Explorer on the same reachable broker. Broker default test.mosquitto.org port 1883. Identify the actual board Device ID before filtering. Prefer subscribing before reset so initial non-retained messages are captured.
- If PHY assertion or configure_ksz8081 failure occurs, check external J4 power first. If public broker unavailable, use a local broker reachable by both the board and PC; verify bind interface, firewall and settings. Do not assume localhost in VM is reachable by MCU. Keep private credentials outside git. Do not run the public test broker with sensitive telemetry.

## Actual source snapshot inspected
Fork base commit: 6c598285cb57763566bb6f00131e3a968933fba9. Reinspect current local files before editing; documentation can lag source.

| File | Purpose / observed behavior |
| --- | --- |
| README.md | Build commands, existing MQTT topics, network settings, pinned dependencies |
| AGENTS.md | Coding conventions, minimal diffs, verification, no third-party/generated edits |
| CONTEXT.md | Domain terminology; some motion-sensor/UI descriptions may be ahead of actual main.cpp; verify code |
| src/main.cpp | Constructs and starts UI, keyboard, Ethernet, MQTT, climate publishers and DHT11; registers listeners before sensor start |
| src/temperature_publisher.cpp, include/temperature_publisher.hpp | ITemperatureListener, length-one overwrite queue, dedicated publishing task, retry 1 s on failure; signed int16 in tenths C |
| src/humidity_publisher.cpp | Analogous humidity queue/task, uint8 whole percent |
| platform/stm32f407/include/stm32f407/dht11.hpp and src/dht11.cpp under same platform | DHT11 on PD11, 2 s sample period, checksum, first valid + threshold-triggered listener reporting; two listeners per reading, both occupied |
| include/settings.hpp | Static network, broker, 0.1 °C / 1 percentage point publishing thresholds; UI thresholds separate |
| include/mqtt_client.hpp, src/mqtt_client.cpp | Blocking publish in caller task, task notification for completion, internal coreMQTT agent, reconnect backoff, 256-byte network buffer; broker listener callbacks run in agent task |
| CMakeLists.txt / CMakePresets.json | Explicit source list, C++17, debug Ninja preset; register added .cpp if necessary |
| platform/stm32f407/src/ethernet.c | Board-specific PHY and RMII initialization |
| .vscode/launch.json | OpenOCD/ST-LINK debug configurations and ELF path |

Optional P1 reference only — do not implement a warning feature during P0. The DHT11 listener callbacks run in the sensor task. Both temperature listener slots are already used (TemperaturePublisher and UI); do not simply register another. Existing MQTT publisher uses task notification for completion; never use the same notification for another event without redesign. Keep new state publication in a task that can block safely. Check whether reconnect notification or periodic publishing is simplest, avoiding blocked broker callbacks. The existing code uses QoS 0, clean sessions, no retain and ignores incoming publishes. Do not promise remote configuration without implementing receive path.

## Additional public resources
Primary: [firmware hardware docs directory](https://github.com/SBCVika/GLStarterKitFW/tree/main/docs) contains extension-board schematic, Discovery manual, STM32F407 datasheet/reference manual, DHT11, LSM9DS1 and KSZ8081 docs. File presence was confirmed; binary PDF content was not fully retrieved by the connector. Read the relevant page locally before changing electrical connections/pinouts.
Supplementary (older projects, not the build baseline): [GL-SK-BSP](https://github.com/GlobalLogicEdu/GL-SK-BSP), [GL-SK-FWLIB](https://github.com/GlobalLogicEdu/GL-SK-FWLIB), [gl-sk-waterer](https://github.com/GlobalLogicEdu/gl-sk-waterer), [GL-SMARTCITY](https://github.com/GlobalLogicEdu/GL-SMARTCITY). They use different stacks and should not be copied blindly. Preserve licensing and attribution. Do not upload original event slides, email, Slack attachments or personal data to this public fork.

## Coding-agent workflow
1. Read AGENTS.md, CONTEXT.md, PROJECT_PLAN.md, this guide and PROGRESS.md. Confirm current branch and clean status; inspect files before edits.
2. Work in small verified stages: baseline, host simulator/map, integration, evidence and delivery. Only after P0 passes and delivery is ready, consider one owner-approved optional extension if time remains. Record actual command output and failure status, commit meaningful milestones locally. Respect the 3–4-hour target and timeboxes in PROJECT_PLAN.md; pivot to explicitly labelled host simulation if bring-up is blocked.
3. Ask owner for physical connections, permission-sensitive commands, UI validation or decisions with material tradeoffs. Don't disable safeguards or make unrelated system changes.
4. Update PROGRESS.md after each stage. Distinguish source inspection, build, host simulation and actual hardware tests. Never invent results or hide blockers.
5. Preserve upstream README/AGENTS/CONTEXT; add project-specific docs and cross-links as needed. Before pushing, inspect git diff and ensure no secrets, real IDs, internal documents or generated files are included. Owner reviews PR and submission.
