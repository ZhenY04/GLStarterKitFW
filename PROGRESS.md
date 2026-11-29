# Project progress and verification log
Last updated: 2026-11-29. This is a handoff snapshot, not a completed project report.

## Current status
- [x] Workshop requirements and public repositories reviewed in planning conversation.
- [x] User forked GLStarterKitFW; fork access and baseline source inspected.
- [x] MVP concept and acceptance criteria documented.
- [x] User reports VirtualBox and Extension Pack downloaded; Ubuntu ISO selected and VM created (4 GiB RAM, 4 vCPU, 60 GiB). Ubuntu boot/install started.
- [x] Ubuntu installation reached the first-run desktop welcome screen (owner screenshot).
- [x] Owner selected baseline-first reduced MVP (3–4-hour target); embedded warning is optional, not required.
- [ ] Ubuntu toolchain and Codex CLI installed, authenticated and working.
- [ ] Clone development branch and initialize submodules.
- [ ] Baseline firmware builds.
- [ ] ST-LINK USB passthrough, flash and hardware sensor readings verified.
- [ ] Board Ethernet and broker connection verified.
- [ ] Host location simulation and map validated.
- [ ] Integrated hardware demo and evidence captured.
- [ ] Documentation, presentation, final PR and owner submission.

Optional after P0 and delivery readiness: [ ] one owner-approved embedded extension (temperature warning preferred). It is not a P0 completion criterion.

No firmware or host application changes have been made during planning. No actual build, flash, network, sensor, or hardware test results are available yet. Do not mark any pending item complete without evidence.

## Next action
Start Ubuntu, verify toolchain and Codex, and clone the development branch. Read PROJECT_PLAN.md and DEVELOPMENT_GUIDE.md. Check whether the board already runs suitable firmware; otherwise build the unchanged firmware and flash with owner confirmation. Implement host GPS simulator, MQTT subscriber and map before considering firmware extensions. If blocked by hardware/environment, record exact errors and pivot to host-only MQTT simulation within the timebox. Protect delivery time; no optional features until P0 is verified and delivery ready.

## Evidence log
| Date/time | Stage | Command/test | Result | Evidence / next action |
| --- | --- | --- | --- | --- |
| 2026-11-28 | Planning | GitHub source inspection | PASS (read only) | Base commit 6c598285cb57763566bb6f00131e3a968933fba9 |
| 2026-11-28 | VM setup | User started Ubuntu installer | STARTED | Historical entry |
| 2026-11-29 | VM setup | First-run desktop welcome screen | PASS (installation reached desktop) | Owner screenshot; toolchain and reboot not independently tested |
| 2026-11-29 | Scope | Baseline-first plan approved | PASS (planning only) | 3–4-hour target; P1 deferred |
| — | Baseline firmware build | cmake --preset debug; cmake --build --preset debug | NOT RUN | — |
| — | Hardware flash / sensors / network | — | NOT RUN | — |
| — | Host tests and end-to-end demo | — | NOT RUN | — |

## Session handoff template
- Current branch / commit:
- Completed changes and tests (with actual results):
- Hardware evidence vs simulated evidence:
- Known blockers and limitations:
- Next smallest useful task:
- Owner action required:
