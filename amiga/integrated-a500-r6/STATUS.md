# R6 status — EXTENDED TRIAL REVIEWED; AWAITING NEXT APPROVAL

Milestone 1 now has substantial partial routability evidence: owner-run Kelvin closed 661 of 736 joins in 29m 10s. **75 remain: 55 selected, 20 deliberately excluded USB joins.** Placement is worth developing but is not frozen or production-qualified. No further routing/placement is authorised by this review.

Root candidate: integrated-a500-r5.kicad_pcb / .kicad_pro remains UNROUTED. Early baseline c6c43fbf; placement d37ce2bc; corrected input/scope 22e9d0ea. Do not initialise again or rerun placement scripts.

Experimental checkpoint: trials/01-long-20261227T170611Z-saboxuhu/checked-project/integrated-a500-r5.kicad_pcb. Raw Kelvin project is the adjacent project/ directory. The commit containing this status includes the run and review evidence. Start with trials/01-long-20261227T170611Z-saboxuhu/REVIEW.md for grouped opens, quality concerns, PNG/SVG images and all evidence links.

Checks: 214 front-side footprints; unchanged placement/fields/groups/J40/outline/electrical identities/rules/stackup; parity 0; no increased DRC counts; 577 ordinary through vias; no detected PCB-via drill/paste intersections or filled/capped vias. Fresh native validation agrees with the runner. R5 and root R6 unchanged. No active route process.

Critical outstanding items: RP_DVDD two joins and RP_LX one; CC2; protection/control joins; 39 host/RP bus joins; all USB. Ground and QSPI have no reported opens, but narrow power distribution, crystal routing, QSPI transitions and sampled reference gaps need review. Inherited J1/U30 findings, 126 silk findings, enclosure/thermal-stencil checks and unquoted £100 ceiling remain.

ONE NEXT ACTION: obtain approval for a focused RP power/crystal/flash-return/USB completion scope before further ordinary routing. Preserve this checkpoint and use another disposable candidate. The optional revised-placement trial has not been used. No production transfer or fabrication.
