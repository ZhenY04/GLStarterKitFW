# Project progress and verification log
Last updated: 2026-11-28. This is a handoff snapshot, not a completed project report.

## Current status
- [x] Workshop requirements and public repositories reviewed in planning conversation.
- [x] User forked GLStarterKitFW; fork access and baseline source inspected.
- [x] MVP concept and acceptance criteria documented.
- [x] User reports VirtualBox and Extension Pack downloaded; Ubuntu ISO selected and VM created (4 GiB RAM, 4 vCPU, 60 GiB). Ubuntu boot/install started.
- [ ] Ubuntu desktop installation complete (not yet confirmed).
- [ ] Ubuntu toolchain and Codex CLI installed, authenticated and working.
- [ ] Clone development branch and initialize submodules.
- [ ] Baseline firmware builds.
- [ ] ST-LINK USB passthrough, flash and hardware sensor readings verified.
- [ ] Board Ethernet and broker connection verified.
- [ ] Host location simulation and map validated.
- [ ] Embedded alert implemented and verified.
- [ ] Integrated hardware demo and evidence captured.
- [ ] Documentation, presentation, final PR and owner submission.

No firmware or host application changes have been made during planning. No actual build, flash, network, sensor, or hardware test results are available yet. Do not mark any pending item complete without evidence.

## Next action
Complete Ubuntu installation and verify toolchain. Read DEVELOPMENT_GUIDE.md; build the unchanged firmware before editing. If blocked, record exact command, relevant log, attempted fixes and next diagnostic. Parallelize host-only work when practical without claiming hardware success.

## Evidence log
| Date/time | Stage | Command/test | Result | Evidence / next action |
| --- | --- | --- | --- | --- |
| 2026-11-28 | Planning | GitHub source inspection | PASS (read only) | Base commit 6c598285cb57763566bb6f00131e3a968933fba9 |
| 2026-11-28 | VM setup | User started Ubuntu installer | IN PROGRESS | Installation completion unconfirmed |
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
