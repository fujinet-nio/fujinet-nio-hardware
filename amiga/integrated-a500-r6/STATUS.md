# R6 status — PAUSED FOR MILESTONE 1 REVIEW

Milestone 1 routability acceptance is **not met**. Whole-board provisional placement exists; one initial trial timed out without saving copper or diagnostics. No second trial used. Read README.md for the review result and linked evidence.

Current candidate: integrated-a500-r5.kicad_pcb / .kicad_pro (R6 folder, inherited basename). Early clean commit: c6c43fbf. Unrouted placement checkpoint: d37ce2bc; corrected full-net scope/validation checkpoint: 22e9d0ea. Final evidence is in the commit containing this status. Do not initialise again or rerun placement scripts. Root PCB remains unrouted; trial copper must remain separate.

Trial 01: trials/01/project/, command.json, runtime.json, comparison.json and verification.json. Complete: external timeout after 600.080 s, no running process, empty stdout/stderr, saved board byte-identical to input. 211 non-USB nets targeted; 12 USB nets excluded. Full native connectivity 736 → 736; native DRC list capped at 499. Parity 0; all 214 identities, J40 pads and outline preserved; all front-side. R5 unchanged.

Unresolved: routing feasibility (all regions unmeasured), load-qualified power/ground/USB/QSPI/regulator routing, 126 silk findings, inherited J1/U30 findings, enclosure/card/antenna validation and unquoted £100 ceiling. No electrical remapping or outline change proposed.

ONE NEXT ACTION at review: approve a partial-result routability test with existing tooling/staged scope before selecting a revised placement. Do not repeat the same whole-board Kelvin run or consume the optional revised-placement trial without measured congestion. Stop here; no production routing or fabrication.
