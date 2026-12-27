# R6 tooling
Source workspace scripts/env.sh before native commands. Installed Kelvin 0.2.0; native KiCad 10.0.8; existing fujinet_kicad MCP is callable (guidance/add_zone successful). No installations.

Baseline project basename remains integrated-a500-r5 inside this R6 folder. Native checks:
```sh
kicad-cli pcb drc --format json --schematic-parity -o evidence/clean-drc.json integrated-a500-r5.kicad_pcb
kicad-cli sch erc --format json -o evidence/clean-erc.json integrated-a500-r5.kicad_sch
```
MCP fill_zones before checks. Native pcbnew for group/lock/zone cleanup and repetitive geometry where no suitable MCP batch exists; retain wrapper references until save.

For each trial save exact command.json, runtime.json, stdout/stderr and complete project, with working directory documented. Kelvin --max-seconds includes checks/save; an external cap can terminate before any output is saved. --force is not implicit; failures must remain visible. Never infer connectivity from a router return code.

Verification must include footprint UUID/pad-net identity, fixed J40, schematic parity, DRC types and opened nets, through-via/drill-in-paste checks, plane/USB return-path limitations and images. Cost/enclosure still unverified.

Milestone scripts: evidence/verify-board.py is a read-only saved-board identity/manufacturing comparison (BOARD DRC_JSON OUTPUT_JSON). evidence/apply-placement.py records the one-shot initial rigid transforms and refuses rerun after U20 moves; subsequent MCP clearance adjustments are in the saved board, which is authoritative. Do not rerun placement scripts to restore a checkpoint. Trial 01 command and scope are saved in trials/01. --force is explicitly enabled only to retain experimental failures.

Full join count: board.BuildConnectivity(); board.GetConnectivity().RecalculateRatsnest(); GetUnconnectedCount(False). DRC output at 499 is truncated, not proof that only 499 joins exist. Trial scope contains 211 non-USB nets and excludes all 12 USB nets.

Trial 01 finished: runtime.json reports timeout at 600.080 s. No process remains and no route result was saved. Post-checks are drc.json and verification.json in trials/01. KiCad 10.0.8 and Kelvin 0.2.0 were confirmed. Both internal and external limits were 600 s; the external watchdog can terminate before the tool emits its final diagnostics. No new infrastructure or tool research was performed.
