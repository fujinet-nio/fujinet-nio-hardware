# R6 Trial 01 / Trial 02 engineering comparison

**Recommendation: retain Trial 01 as the next development baseline.** Trial 02 improves high-byte host access but redistributes congestion into RP-side data, address and safety/control wiring. Neither is electrically complete or fabrication-ready. No third blanket autorouting trial or copper merge is recommended.

Both used Kelvin 0.2.0/KiCad 10.0.8, identical settings and 211 selected non-USB nets. Trial 02 completed normally in 28m 45s versus 29m 10s. The revised input is b8edca63. Raw and refilled projects remain separate. Independent native refill/DRC/parity and existing manufacturing checks reproduce the runner results; no CAD modified in this review.

## Remaining joins — same functional categories

| Area | Trial 01 | Trial 02 |
|---|---:|---:|
| USB, deliberately excluded | 20 | 20 |
| Host connector/buffers | 20 | 24 |
| RP bus GPIO | 19 | 24 |
| Interlock/recovery control | 12 | 22 |
| RP core power | 3 | 2 |
| USB-C qualification | 1 | 0 |
| **Total** | **75** | **92** |
| Selected/non-USB only | 55 | 72 |

RP core power includes the newly open RP_VREG_AVDD supply; the reused classifier was extended to avoid incorrectly counting that supply as control. Trial 01 categories/counts are unchanged. Ground, main 3V3/3V3_BUS, QSPI and non-USB ESP/SD have no reported opens in either result.

## Bus comparison

| Bus side | Open joins 01 → 02 | Open nets 01 → 02 | Saved copper mm 01 → 02 | Vias 01 → 02 |
|---|---:|---:|---:|---:|
| Host data | 14 → 12 | 14 → 7 | 250.4 → 342.6 | 26 → 21 |
| RP data | 2 → 6 | 2 → 6 | 504.3 → 743.7 | 60 → 58 |
| Host address | 4 → 5 | 4 → 5 | 685.4 → 621.9 | 53 → 37 |
| RP address | 13 → 14 | 11 → 14 | 350.3 → 422.0 | 32 → 44 |

Host D8–D15 now all connect; D0 also closes. However D1/D2 each retain one join, and D3–D7 each have **two**, versus one before. Thus seven open host nets does not mean only seven missing connections. RP-side D2/D3/D10/D13/D15 regress; D6 closes; D1 stays open. Combined host/RP data joins worsen **16 → 18**. The end-to-end bus objective was not achieved despite the better host-side count and lower placement HPWL.

Host address A5 closes, A4/A20 regress, A21–A23 stay open. RP address A8/A10/A14 close; A22/A23 improve from two joins to one; A5/A6/A9/A13/A17/A18 regress. Reset, DTACK and BERR now have six new host-side joins. BUS_ARM/PERMIT/READY, DATA_DRIVE, GUARD_OK_RAW, HOST_RESET, IRQ_REQ and RX enables also regress; BUS_DISABLE and RUN_MODE gain a join each. Some ACK/lane/IRQ-sink/wait controls improve.

**Every individual changed net:** [net-changes.md](net-changes.md), 26 improving and 43 regressing nets. [remaining-connections.csv](remaining-connections.csv) gives all endpoints; [comparison.json](comparison.json) retains counts, lengths and vias for every net.

## Critical copper and manufacturing

| Check / metric | Trial 01 | Trial 02 |
|---|---|---|
| Total saved track length / PCB vias | 8111.5 mm / 577 | 7871.5 mm / 505 |
| Vias in equivalent RP-cell window | 130 | 113 |
| RP power opens | DVDD ×2, LX ×1 | DVDD ×1, VREG_AVDD ×1 |
| RP_LX | Unjoined | 4.04 mm F.Cu, zero vias, 0.20 mm width |
| RP_DVDD partial copper | 23.67 mm, 4 vias | 38.46 mm, 2 vias |
| QSPI SCLK / SD0 / SD1 / SD2 / SD3 | 17.43 / 13.05 / 11.06 / 10.35 / 22.30 mm | 14.20 / 14.09 / 10.76 / 9.56 / 17.45 mm |
| QSPI vias | 2 on each signal; CS also 2 | 2 on each signal; CS now 4 |
| Crystal XIN / XOUT | 16.62 / 7.37 mm; 0 / 2 vias | 8.34 / 6.60 mm; 2 / 2 vias |
| Main buck feedback | 5.16 mm, F.Cu, 0 vias | 5.91 mm, F/B, 4 vias |
| Reference screen: missing / sampled points | 41 / 560 | 51 / 455 |
| Nearest GND PCB via at QSPI/crystal transitions | 0.73–5.46 mm | 2.37–11.37 mm |
| Native schematic parity / increased DRC counts vs own input | 0 / none | 0 / none |

Lengths sum retained copper on branched/incomplete nets, **not** endpoint delay/skew or a like-for-like efficiency score. Fewer total mm/vias partly reflects more missing connections. RP-window comparison uses rigidly transformed 27×36 mm rectangles: (45..72,43..79) versus (50..77,53..89).

- **Power:** main 3V3 is still roughly 0.77 m of branched copper, mostly 0.3004 mm wide, with 27/28 vias. Protected VBUS improves from 69.65 to 36.03 mm but remains 0.20 mm with 10 vias. LX connection is an improvement, not regulator qualification; DVDD/VREG opens and narrow shared supply paths preclude operation. Current capacity/drop, regulator input/output/ground loops and individual decoupling return inductance remain unverified against the 1.2 A allocation.
- **Sensitive routing:** shorter flash/oscillator paths in places do not outweigh all risks. Trial 02 adds crystal-input vias, doubles flash-CS vias and takes buck feedback through four vias. These deserve deliberate local routing, not acceptance merely because DRC passes.
- **References:** screening uses filled adjacent ground planes, samples every ≤0.2 mm and excludes 0.5 mm around own-net vias. Missing samples and distant GND-via transitions flag review locations, not a quantified SI failure. Footprint ground holes are excluded from nearest-via measurements. Neither trial demonstrates clean return paths. Both reserve inner layers for GND; no non-GND inner tracks detected.
- **Manufacturing:** both have 214 unchanged front-side footprint placements during routing, preserved groups/rules/stackup/J40, ordinary through vias, no detected PCB-via drill/paste intersections or filled/capped vias, and no dangling-copper DRC findings. This is not thermal-pad stencil qualification. Trial 02 retains 4 J1 hole-clearance, 1 intentional U30 mismatch and 112 silk findings (Trial 01: 126 silk). ERC remains 31; dispositions still required before fabrication. Cost ceiling remains unquoted.

## Visual assessment and next step

Trial 02 still concentrates crossings beside U20's flash/regulator escape and between U20/U40/U43. New congestion runs south past the crystal into U45/U47 and the U44/U46 low-byte bank; host D3–D7 fragmentation is consistent with difficulty reaching both buffer branches there. Trial 01 has denser local U20 vias and poor long host-data access, but more complete RP/control paths. These observations identify work areas, not proof that placement alone caused the failures: greedy routing order/shove also influences the outcomes.

**Next proposed scope, requiring approval:** use a copy of Trial 01 for a focused engineered critical-routing pass: complete and qualify RP/main power and local returns, crystal, QSPI and USB before repairing ordinary data/control routing. Retain useful copper but permit local rerouting where those priorities conflict. Do not repeat the same broad autoroute.

A limited hybrid using Trial 02's host-facing high-byte bank is worth considering only if that subsequent local work requires moving it; high-byte RP regressions mean it is **not yet justified as an adopted placement**. Do not transplant copper or combine the two placements wholesale. Both allowed milestone experiments are now used; neither passed full routability acceptance.

| View | Trial 01 | Trial 02 |
|---|---|---|
| Overview | [PNG](../01-long-20261227T170611Z-saboxuhu/overview.png) / [SVG](../01-long-20261227T170611Z-saboxuhu/overview.svg) | [PNG](overview.png) / [SVG](overview.svg) |
| RP2350 close-up | [PNG](../01-long-20261227T170611Z-saboxuhu/rp2350-closeup.png) / [SVG](../01-long-20261227T170611Z-saboxuhu/rp2350-closeup.svg) | [PNG](rp2350-closeup.png) / [SVG](rp2350-closeup.svg) |

Red F.Cu, blue B.Cu; plane fills hidden in an export-only temporary copy. Saved boards untouched. Matching analysis, raw output and independent checks are retained alongside this report.
