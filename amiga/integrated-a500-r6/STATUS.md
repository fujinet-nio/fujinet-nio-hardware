# R6 status
Milestone 1: complete provisional placement saved; initial routing trial READY TO RUN.

Clean electrical checkpoint: c6c43fbf. Current unrouted candidate: integrated-a500-r5.kicad_pcb. Validation: evidence/placement-verification.json (736 full native connectivity joins; DRC list capped at 499, parity 0, identities/J40/outline preserved, no pad shorts/clearances/courtyard conflicts). Both inner GND planes filled. Four inherited J1 hole findings and intentional U30 mismatch remain. 126 silkscreen findings remain; labels are not fabrication-ready. R5 unchanged.

Initial trial input/output: trials/01/project/integrated-a500-r5.kicad_pcb (disposable complete project). Exact command: trials/01/command.json. Scope/excluded nets: trials/01/scope.json. Kelvin 0.2.0, --shove, --max-seconds 600, --check full, --force for evidence retention, no retry. An external 600-second timeout also applies. Planned outputs: stdout.json, stderr.log, runtime.json in trials/01. Check runtime.json and the process before resuming; do not launch a second copy. No trial has run as of this commit. Placement checkpoint: d37ce2bc; corrected full-net trial scope is in this follow-up commit.

Next action: execute command.json once, record runtime, refill/DRC/parity/manufacturing-check result, render trial copper and compare against the unrouted checkpoint. Do not transfer trial copper to root. At most one revised placement trial, only for a specific measured obstruction.

Still unverified: USB escape/return geometry, power/ground return loops, QSPI and regulator routing, antenna/card/case access, enclosure fit, total cost (absolute ceiling £100). No schematic or GPIO remapping was made.
