# Regional routing recovery checkpoint

Baseline: 93d2212a. The latest reviewable board is `bus-candidate/integrated-a500-r5.kicad_pcb` (21 joins); `accepted-usb/integrated-a500-r5.kicad_pcb` retains the intermediate 22-join checkpoint; the authoritative R5 is unchanged.

| Requirement | Implementation / check | Remaining limitation |
|---|---|---|
| Recover useful regional routing | D2-to-U2 PC_DN completed; C3 moved to (12.5,79), R2 to (22,80.5); local mux supply/ground escapes and FLASH_RP/FLASH_ESP/ESP_EN rerouted together | U1 PC branches, LINK and ESP USB paths remain open |
| Preserve accepted circuitry | All previously connected nets remain connected; no power/GND opens; RP USB copper unchanged; schematics and groups unchanged | Board still has 22 joins (baseline 23) |
| Ordinary four-layer manufacture | Through vias only; no filled/capped vias or drill/paste intersections | Final return-path, impedance and manufacturing review outstanding |
| Independent validation | Native KiCad schematic parity: 0; DRC: no new geometry findings, existing 4 J1 hole findings, U30 library mismatch, 53 dangling tracks and 10 dangling vias | DRC is not electrical sign-off |

The PC reference-plane sampler found 37 missing samples near D2, all already missing at the baseline; no newly missing samples. These require final review/correction, not an exemption. Summed PC copper lengths are not shared-net endpoint skew measurements. RP reference checks likewise found no new missing samples.

See `evidence/usb-verification.json`, `usb-drc.json`, `usb-reference-baseline.json` and before/after PNGs. C3/R2 positions and R6 reference are the only footprint-level changes. All 214 footprints remain front-side. No authoritative transfer or fabrication release.

Independent RP/flash and bus-buffer regional experiments are not accepted and must not replace this checkpoint until all displaced connections and geometry have been validated.

## Retained lower bus region

U44 is at (82,95), U46 at (74,95), both at 0 degrees. Their facing data pins now have matching ordering. C54/C56, R50 and C81 moved locally with them; R111/C86 reference labels were adjusted. Mechanical interfaces, outline and all other placements/groups are unchanged. Local power and BUS_DISABLE escapes were routed together: U46 VCC has a direct 1.6 mm front-layer connection to C56; the disable via is inside that supply path, not across it.

Native saved-board DRC/parity verifies **21 joins, no supply/GND opens, no new short/clearance findings, zero parity findings**. One of the two Z_D3 joins is closed; all previously connected nets remain connected. Existing USB and critical RP/flash/regulator copper is unchanged. Ordinary through vias only, no filled/capped vias or drill/paste intersections. USB reference checks find no new gaps. Existing J1 hole findings and U30 mismatch remain. There are 56 dangling-track and 17 dangling-via findings; these are not waived.

A trial removal of whole DRC-reported dangling segments reopened connections at internal junctions. That cleanup was rejected and the verified copper restored. Further cleanup must split at the last real junction before removing a dead end; a dangling warning alone does not make the entire segment redundant.

See `evidence/bus-after.png`, `bus-drc.json`, `bus-verification.json` and `bus-critical.json`. This is a recovery checkpoint, not a fabrication-ready board or final signal-integrity approval.

## Unretained RP/flash trials

A wider north-side rip-up, moved bypasses and staggered flash fan-out recovered SD0 and the flash clock in a trial, but did not recover all surrounding address connections (A1/A5/A6/A16). Whole-net retries for the displaced address nets did not improve the result. Those changes are not present in the reviewable board. The conflict is at the RP GPIO breakout and adjacent power/QSPI crossings; it does not establish that a larger outline or different fabrication process is necessary. Do not repeat the same locked fan-out attempts.
