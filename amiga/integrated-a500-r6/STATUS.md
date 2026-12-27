# R6 status — OWNER-RUN EXTENDED TRIAL APPROVED

Milestone 1 routability acceptance is **not met**. Whole-board provisional placement exists; one initial trial timed out without saving copper or diagnostics. No second trial used. Read README.md for the review result and linked evidence.

Current candidate: integrated-a500-r5.kicad_pcb / .kicad_pro (R6 folder, inherited basename). Early clean commit: c6c43fbf. Unrouted placement checkpoint: d37ce2bc; corrected full-net scope/validation checkpoint: 22e9d0ea. Final evidence is in the commit containing this status. Do not initialise again or rerun placement scripts. Root PCB remains unrouted; trial copper must remain separate.

Trial 01: trials/01/project/, command.json, runtime.json, comparison.json and verification.json. Complete: external timeout after 600.080 s, no running process, empty stdout/stderr, saved board byte-identical to input. 211 non-USB nets targeted; 12 USB nets excluded. Full native connectivity 736 → 736; native DRC list capped at 499. Parity 0; all 214 identities, J40 pads and outline preserved; all front-side. R5 unchanged.

Unresolved: routing feasibility (all regions unmeasured), load-qualified power/ground/USB/QSPI/regulator routing, 126 silk findings, inherited J1/U30 findings, enclosure/card/antenna validation and unquoted £100 ceiling. No electrical remapping or outline change proposed.

## Next action — owner runs the approved extension

A repeat of Trial 01 with a longer compute budget is approved. This does not authorise a placement revision or production routing. **Routing has not been launched by the agent.**

From the workspace root:
```sh
./repos/fujinet-nio-hardware/amiga/integrated-a500-r6/run-trial-01-long.sh
```

The executable also works from any directory using its absolute path. Keep the terminal session open. It sources the workspace environment and requires existing git, Kelvin, kicad-cli and /usr/bin/python3 with pcbnew. No software is installed.

It extracts the complete Trial 01 project and scope from pinned commit 22e9d0ea4ec6f803e44907fabd9bf5993def06ca into a new trials/01-long-<UTC>-<unique>/ directory. Same 211 selected nets, 12 excluded USB nets, --shove, --check full, --force and no retry. Only --max-seconds changes to 43200 (12 hours); **no external timeout**. Current root/R5 project files are never routing targets.

## Resume after execution

1. Use the results directory printed at startup. Read state.json: routing/validating means unfinished (check its PID before assuming it is still alive); complete means checks finished. prepared-only identifies a non-routing script test.
2. Read runtime.json for Kelvin's actual elapsed time, exit code/signals; then summary.json, verification.json and placement-preservation.json. Validation-command exit codes and logs are in validation-commands.json. Native DRC's 499-item cap still applies: use verification.json's full joins count.
3. Review project/ for the **unaltered raw Kelvin output**, checked-project/ for the independently refilled board, and drc.json/erc.json for findings. stdout.json and stderr.log retain Kelvin output, including failures. Rules and protected source-file checks are in summary.json. Nothing is automatically accepted, transferred or committed.
4. Compare with Trial 01 and review any manufacturing, electrical, reference-plane or placement changes. Report results before further routing. Do not initialise R6 or repeat the script automatically; each invocation starts a fresh run.

Existing validation and preservation checks were exercised using --prepare-only: 736 joins, parity 0, no changed placement/protected files, no increased DRC counts. Evidence: evidence/long-runner-preflight.json. No Kelvin routing was executed for that test. If the machine is forcibly stopped, retain partial files and inspect state/logs before deciding how to resume; no checkpoint-resume capability is claimed.
