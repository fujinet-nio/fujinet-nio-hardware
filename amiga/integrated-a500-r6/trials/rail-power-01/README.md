# R6 rail power 01 — 3.3 V distribution review

Derived from main-power-01. Open candidate/integrated-a500-r5.kicad_pro (inherited project name). This isolated copy is a proposed starting point for the crystal and QSPI review. No authoritative PCB changes.

![3.3 V network before and after](rail.png)

## Decision and trade-offs

Keep the existing routes and add a parallel supply from C8.1 to the ESP32 / SD branch. The original supply takes a long path through the logic and processor area. A second route cuts the shared resistance. Aggregate rail length increases from 770.54 to 826.96 mm. The central route uses four additional conventional through vias (595 to 599 board total), with two at each transition. It has its own connections at C8 so the R7 sense branch is separate.

- 0.70 mm back feed, 1.15 mm front trunk, 0.975 mm front lateral section and 0.96 mm on most of the ESP diagonal. Narrow necks remain near pads. Widths are in mm.
- Local rear detours of FLASH_RP and RP_BOOT_PULL make space. RP_BOOT_PULL grows by 3.32 mm. No component moves or USB data edits.
- This occupies central routing space. Check USB access before locking the feed. If it conflicts, revisit the crossing locally. Do not lock the entire rail based on this result.

## DC screening

| Positive supply loss from C8.1 | Main power 01 | Rail power 01 |
|---|---:|---:|
| ESP32 U30.2, ESP alone at 350 mA | 97.3 mV | 16.8 mV |
| ESP32 U30.2, mixed | 147.9 mV | 23.0 mV |
| SD J30.4, mixed | 136.0 mV | 19.5 mV |
| RP2350 VREG_VIN U20.64, mixed | 92.1 mV | 19.1 mV |
| Flash U21.8, mixed | 58.0 mV | 13.2 mV |
| Buffer U40.20, mixed | 87.4 mV | 19.5 mV |

Mixed scenario draws 350, 100, 150, 25 and 25 mA respectively at those five pads, 650 mA total. These are illustrative point loads chosen to compare layouts. They do not represent measured behaviour, maximum demand or USB source authorisation. At 2 mΩ per via instead of 1 mΩ, mixed ESP loss is 152.6 versus 23.5 mV.

rail_dc.py reads KiCad connectivity for the 117 supply pads. It projects contacts onto trace centrelines, splits at junctions and solves the linear resistive network including parallel paths. Assumptions include 35 µm nominal outer copper per stackup, 0.01724 Ω mm²/m copper resistivity, ideal pads and contacts, nominal barrel resistance, and a fixed C8.1 source. Contact projections, overlapping traces and pad spreading are approximations. This model assumes endpoint and T contacts and no 3V3 pours. Review those assumptions again if topology changes.

The comparison excludes ground return, regulator tolerance, voltage transients, heat, coupling, current limits and real device load profiles. Check these separately and scope the supply under simultaneous radio, SD and bus activity on prototypes. The DC model alone cannot establish stability or safe operating margins.

## Verification and continuation

KiCad 10.0.8 zone refill and saved-project recheck. Same 71 opens by net, 131 inherited findings matched by type, severity and affected IDs, zero parity issues. Four hole clearance issues, one footprint mismatch and 126 silk findings remain. Placement, pad data, stackup, zone outlines, edges, rules and schematic comparison passed. Only the three named nets changed track geometry. No locked copper edits, inner signal tracks, special vias or detected via drill overlaps with pasted pads. See railpower-check.json for hashes and dc.json for scenarios.

Next check the U20 crystal loop and QSPI layer transitions against the ground reference. Keep the input, main regulator and RP regulator work. Twenty USB data and 51 other joins remain. No production approval.

### Reproduce from the hardware repository root

Requires existing r6.py, KiCad 10 Python bindings, kicad-cli with matching libraries, and NumPy for the DC model. The first command generates an isolated comparison. The second reads the two packaged projects. Fresh UUIDs can change the regenerated PCB hash.

```sh
r=amiga/integrated-a500-r6
t=$r/tools/r6-checks
b=$r/trials/main-power-01/candidate
a=$r/trials/rail-power-01/candidate
/usr/bin/python3 "$t/check_railpower.py" "$b" --out /tmp/r6-rail
/usr/bin/python3 "$t/rail_dc.py" "$b"/*.kicad_pcb "$a"/*.kicad_pcb
```
