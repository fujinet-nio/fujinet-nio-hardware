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

## Standalone extended Trial 01 runner
`./run-trial-01-long.sh` extracts pinned 22e9d0ea Trial 01 into a unique trials/01-long-* directory. Kelvin's internal budget is 43200 seconds; no external timeout. It preserves --shove/--check full/--force and all selected nets, with no retries. It captures versions, exact argv, source hashes, stdout/stderr, monotonic runtime, exit status and received signals. SIGINT/TERM/HUP are forwarded to Kelvin; normal/signal return is followed by validation. Forced process/machine termination can prevent final metadata.

Raw project/ is retained untouched after Kelvin. Native KiCad CLI refills and saves only checked-project/, runs DRC/parity and ERC, then invokes the existing evidence/verify-board.py for full connectivity and manufacturing checks. A read-only native comparison checks placement/fields/locks/groups and unexpected USB copper. summary.json is a review aid, not electrical sign-off; count deltas do not prove identical individual findings. Script exit 0 indicates normal execution, not a clean fabrication DRC.

`--prepare-only` skips routing and exercises extraction and checks. `bash -n run-trial-01-long.sh` plus that mode passed; evidence/long-runner-preflight.json records the result. The actual extended routing has not been executed by the agent.

Owner-run result: trials/01-long-20261227T170611Z-saboxuhu, Kelvin 0.2.0 completed in 1749.645 s. Fresh native review checks reproduce 75 joins/parity 0. REVIEW.md links grouped opens, saved-copper metrics and PNG/SVG exports. review-analysis.py is read-only; screenshots omit plane fills using a temporary rendering copy. No extra router run was made.

## Trial 02 preparation
MCP move_footprint/update_silkscreen/edit_text used for candidate edits; native pcbnew read-back and KiCad CLI refill/DRC/parity/ERC used independently. Full project in trials/02/project; change manifest and comparison evidence alongside. Root placement and Trial 01 remain unchanged. Standalone runner will pin this candidate and reuse Trial 01 settings/validation; agent must not execute routing.

Runner: `./run-trial-02.sh` from R6 (or workspace-relative command in STATUS.md). Uses pinned b8edca63 complete project on a fresh disposable copy, same command as successful Trial 01 except path. No external timeout; --max-seconds 43200. --prepare-only exercises copy and all post-checks without routing. bash -n and preparation-only checks passed; evidence trials/02/runner-preflight.json. Results go to trials/02-long-<UTC>-<random>; state.json/summary.json identify completion. No routing executed by agent.

## Completed Trial 02 review
Owner result: trials/02-long-20261227T180726Z-fw6xcblg; exit 0, 1725.148 s. Reused review-analysis.py, adding RP_VREG_AVDD to RP core power and rigidly transforming the RP via-count window. comparison-analysis.py aggregates both saved outputs; no routing. Native refill/DRC without --save-board, existing verify-board.py and preservation hashes agree with runner. Native SVG export from zone-stripped /tmp copy; rsvg-convert creates PNGs. Both experiment slots used; do not rerun scripts without new scope.
