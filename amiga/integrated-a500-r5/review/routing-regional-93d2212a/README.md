# Regional routing recovery checkpoint

Baseline: 93d2212a. The latest reviewable board is `pc-candidate/integrated-a500-r5.kicad_pcb` (19 joins); `accepted-usb/integrated-a500-r5.kicad_pcb` retains the intermediate 22-join checkpoint; the authoritative R5 is unchanged.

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

## Retained shared-PC USB crossover

The PC_DP and PC_DN branches now connect both muxes. The retained candidate has **19 joins**, zero schematic-parity findings, no supply/GND opens and no new geometry violations. All footprints, labels and groups match the 21-join bus checkpoint. The original RP USB, QSPI and regulator placement is retained. The authoritative board remains unchanged.

PC_DP uses a 4.967 mm, 0.35 mm B.Cu crossover with conventional 0.60/0.30 mm through vias at (21.1,74.8) and (24.7,78.1). This reuses the documented 44.39 ohm nominal microstrip geometry from `../routing-2c269d3b/README.md`: B/In2 has the same dielectric/copper construction as the earlier qualified crossover. This is an impedance estimate, not final shared-net signal-integrity sign-off. Two nearby GND return vias are 1.43 mm and 1.30 mm from the transitions, with filled ground confirmed on both inner layers. Native named-area rules constrain the crossover, transitions, short landing and In2 reference region; USB rules elsewhere are unchanged.

The local U1/C1 supply feeds and FLASH_RP, FLASH_ESP, ESP_EN and RP_BOOT_PULL controls were rearranged around the data crossing, then restored and checked. No component relocation was needed for this step. All 214 footprints remain front-side; all vias are ordinary through vias, with no filled/capped vias or drill/paste intersections.

Saved-board native DRC: existing four J1 hole findings, intentional U30 mismatch, 62 dangling-track and 18 dangling-via findings. Those dangling findings remain work, not exemptions. Reference sampling finds no gaps on new PC copper and no new RP gaps. The stricter PC sampler excludes only each net's own transition antipads: it exposes 72 missing PC_DN samples on unchanged D2-area copper (rather than the earlier 37 with broader antipad exclusions). These remain unresolved. Raw summed shared-net lengths must not be used as endpoint skew measurements. LINK_DP/DN and ESP_DP/DN are still open.

See `evidence/pc-after.png`, `pc-drc.json`, `pc-verification.json`, `pc-reference.json` and `pc-rp-reference.json`. Connectivity is a recovery milestone; manufacturing and electrical validation are incomplete.

## End-of-session boundary and next physical work

The final coordinated Z_D0–Z_D7 trial removed 248 regional copper items and rerouted the data group using existing tools. It reported D6/D4 routed, but could not recover six RP2350-side endpoints (U20 pads 25, 26, 27, 28, 37 and 39). An independent D6-only salvage test reduced the join count to 18 but introduced 23 shorts, 20 clearance findings and four track crossings against retained copper. It was rejected. Neither trial modifies the 19-join candidate.

The smallest practical next layout intervention is a coherent RP2350 GPIO escape redesign, including neighboring signal escapes and local passives, rather than further buffer-only moves or single-net retries. North-side A2 salvage specifically collided with the GND stitch at (37.9,54), A3 routing and the AS via at (44.6,48); those must be considered together. South-side D0–D7 failures converge on the 0.4 mm-pitch U20 pad row at y=64.9, rather than the newly spaced buffer bodies. Staggered conventional through-via escape rows and locally relocated bypass feeds are candidates, but their feasibility has not yet been demonstrated. There is no evidence requiring board enlargement or filled/capped vias at this point, and this report does not claim an unavoidable physical impossibility.

The USB PC crossover is retained. Remaining LINK/ESP mux connections require a coordinated crossover/escape plan considering the opposing mux pin ordering and their supply/control escapes. Do not restore the rejected all-front approach or route controls through prospective data crossings first.

`evidence/remaining-joins.json` records all 19 saved-board missing connections and endpoint coordinates. Previously documented ERC dispositions remain applicable because the schematic is unchanged; ERC was not rerun for these copper-only trials. Final USB endpoint timing/skew, existing D2-area reference gaps, dangling copper and complete manufacturing validation remain outstanding. The session stops after bounded regional alternatives ceased giving a further acceptable checkpoint; it does not request a new architectural decision.
