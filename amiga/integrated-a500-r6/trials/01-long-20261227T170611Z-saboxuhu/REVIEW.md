# R6 extended Trial 01 — review

**Worth developing further with targeted local corrections. Do not freeze placement or treat this as electrically qualified copper.** The owner-run Kelvin 0.2.0 pass completed normally in **1749.645 s (29m 10s)**: **736 → 75 joins**, 661 closed. Walkaround closed 655; shove added six. Of 716 selected joins, 661 closed (~92%); twenty deliberately excluded USB joins remain. Nothing was transferred to the root R6 board and no routing/placement was changed during review.

## Remaining connections

| Functional area | Joins | Remaining nets / interpretation |
|---|---:|---|
| USB, excluded | 20 | All 12 USB nets: PC_DP/DM five joins each; RP, ESP, LINK and both local USB pairs one each. Not router failures. |
| Host connector → buffers | 20 | AMIGA_A5/A21/A22/A23, AS, UDS; AMIGA_D0–D11, D13, D14. |
| RP bus GPIO → buffers/logic | 19 | Z_A7/A8/A10/A11/A14/A15/A19/A20/A21; A22/A23 two joins each; Z_AS, Z_D1/D6, Z_LDS/UDS/READ. |
| Interlock/recovery controls | 12 | ACK_REQ, ACK_REQ_C, BUS_DISABLE, ANY_LANE, CYCLE_OK, DATA_VALID, LO_ACTIVE, IRQ_SINK, RUN_MODE, TX_LO_N, FLASH_ESP, WAIT_SINK. |
| RP core power | 3 | RP_DVDD two joins; RP_LX one join (U20.63 → L20.1). |
| USB-C qualification | 1 | CC2. |
| Ground, other power rails, QSPI, non-USB ESP/SD | 0 | No reported opens. Connectivity is not power-integrity or timing qualification. |

Full hierarchical net names, endpoints and coordinates: [grouped inventory](remaining-by-area.json), [CSV](remaining-connections.csv). There are **55 selected joins still open**, not 75 failed autoroutes. Protection remains incomplete while BUS_DISABLE/WAIT_SINK/IRQ_SINK and related controls are open.

## Routing quality and electrical concerns

- **U20:** most pins now have real escapes, but 130 PCB vias lie in the reviewed 27 × 36 mm region around the RP/support circuitry. Dense front/back crossings, detours and tightly occupied fan-out remain, especially near the lower regulator/flash side. The remaining address/data joins show that GPIO access is still the dominant signal problem. Kelvin's obstruction reports often cite the intentional inner-ground restriction as well as adjacent pads/traces; they do not prove physical impossibility.
- **RP power:** RP_LX is entirely unjoined and RP_DVDD has two remaining joins. Its existing partial copper is 0.20 mm wide with four vias. This is not an acceptable completed core-supply/regulator loop. Finish and review the complete regulator, core supply and bypass paths together before ordinary signal cleanup.
- **Main power:** main 3V3 is connected but uses about 776 mm of summed branched copper, mostly 0.3004 mm wide, with 27 vias. VBUS_PROTECTED has about 69.7 mm of summed 0.20 mm copper and ten vias; VBUS_C and VBUS_LIMITED are also 0.20 mm. These sums are **not single load-path lengths**, but show why voltage-drop, current-density, inrush and local loop checks are required. DRC does not validate the board's 1.2 A allocation. Ground connectivity is complete; low-impedance return quality is not established.
- **Flash:** SCLK and SD0–SD3 are connected, as is RP_BOOT_N/flash CS. Summed lengths: SCLK 17.43 mm; data 10.35–22.30 mm; CS 14.82 mm. Each has two vias and uses both outer layers. These are usable connectivity results, not delay/skew or signal-integrity approval.
- **Crystal:** XIN sums to 16.62 mm on F.Cu; XOUT 7.37 mm across F/B with two vias. The oscillator and its local returns need a focused layout review; the automatic result should not be accepted just because it connects.
- **References and USB:** both inner ground planes remain signal-free. A 0.2 mm centerline sampling screen found local missing reference copper on QSPI/CS and XOUT, including areas near foreign antipads. Nearest ground PCB-via distances for these transitions range 0.73–5.46 mm (footprint thermal holes excluded). These are screening observations, not compliance thresholds; inspect the continuous return path and transition stitching. USB has no copper and must still fit through the now-populated mux/RP area with the stackup-qualified geometry.

Metrics and screening limits: [critical-routing-metrics.json](critical-routing-metrics.json). Copper sums are not endpoint timing measurements. The read-only analysis script is retained beside the results.

## Validation / manufacture

Fresh independent KiCad 10.0.8 DRC and native read-back confirm **75 joins, parity 0**, unchanged electrical footprint identities, J40 and outline. The runner confirms no placement, field, group, rule or stackup changes. **577 ordinary through vias**, no filled/capped PCB vias, no detected PCB-via drill/paste intersections and no signal tracks on the inner planes. No dangling-track/via findings were reported.

DRC findings are unchanged: four inherited J1 hole-clearance findings, the intentional U30 library mismatch, and 126 silkscreen findings. These remain unresolved. Existing ERC dispositions still apply to the unchanged schematic. The drill/paste checker covers PCB vias, not complete footprint-internal thermal-hole/stencil qualification. Return paths, oscillation margin, bus timing, power integrity, enclosure/card access and the £100 prototype cost remain unqualified.

Evidence: [fresh verification](review-verification.json), [fresh DRC](review-drc.json), [runner preservation](placement-preservation.json), [runner summary](summary.json). Raw Kelvin output remains in project/; independently refilled copper is in checked-project/. Both are experimental.

## Visuals and next review decision

- [Board PNG](overview.png) · [Board SVG](overview.svg)
- [RP2350 PNG](rp2350-closeup.png) · [RP2350 SVG](rp2350-closeup.svg)

Red is F.Cu, blue is B.Cu, yellow is silkscreen. Inner plane fills are omitted for visibility; images do not demonstrate return continuity. Render-only copies were used; the saved experimental PCBs were not edited.

Recommend keeping this as the development checkpoint. Next approval should prioritise the RP regulator/core supply, crystal/flash return paths and USB space as one local layout problem, then finish host/bus/control escapes. Avoid freezing ordinary signal copper before those critical connections are validated. No further routing, placement changes, or revised trial was performed in this review.
