# R6 status — TRIAL 02 READY FOR OWNER EXECUTION

Owner approved the one optional revised-placement trial after Trial 01 left 14/16 AMIGA_D nets open. No Kelvin execution by the agent.

Input: `trials/02/project/integrated-a500-r5.kicad_pcb` (full project alongside it). Start with [placement rationale and checks](trials/02/README.md); [PNG](trials/02/placement.png) / [SVG](trials/02/placement.svg). Root R6 remains the original unrouted Trial 01 placement. R5 and all Trial 01 results are unchanged.

U20 and its whole support cell move/rotate; both data-buffer banks move near J40's lower contacts. 64 footprint moves. Combined data HPWL falls 45.6%, all bus HPWL 11.0%; RP-side data and non-data bus distances grow, so Trial 02 must be judged on both sides. J40, outline, net assignments, stackup, rules, power-input and ESP/SD placement preserved.

Native verification: 214 front-side footprints; zero copper tracks/vias; 736 full joins; parity 0; no clearance/short/courtyard/keepout errors. Remaining 4 J1 hole-clearance, 1 U30 mismatch and 112 silk findings. ERC unchanged at 31. Critical power/USB/return-path quality and fabrication cost remain unqualified.

NEXT ACTION: owner executes the following from the workspace root:

```sh
repos/fujinet-nio-hardware/amiga/integrated-a500-r6/run-trial-02.sh
```

Input is pinned to **b8edca63**; changes in the working directory cannot silently alter the experiment. Each invocation creates `trials/02-long-<UTC>-<random>/` with a complete disposable project. Same exact Kelvin command as successful Trial 01 except board path: 211 non-USB nets, shove, full checking, force, 43200-second internal budget, no external timeout. Do not run both trials concurrently.

The runner captures command/scope, versions, stdout/stderr, runtime/exit status and hashes; validates a separately refilled copy using native DRC/parity/ERC, identity/manufacturing checks, placement/groups/USB preservation and rule/stackup/protected-file comparisons. `state.json` records completion; inspect `summary.json`, `verification.json`, `placement-preservation.json` and logs. Exit 0 means execution completed, **not** electrical acceptance.

Runner checked with `bash -n` and **--prepare-only**: 736 joins, no increased DRC, parity 0, no preservation changes, Kelvin not executed. Evidence: `trials/02/runner-preflight.json`. The preparation-only scratch copy was removed; the pinned input and evidence remain.

Resume after owner execution: review the new result against Trial 01's 75 joins, grouped by host/RP data, address/control and critical power/return-path quality. Generate routed images and commit results. Do not transfer copper or start another trial automatically.
