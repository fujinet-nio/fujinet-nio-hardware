# R6 QSPI 01 — flash clock and SD0 review

Derived from the pushed crystal-01 board. Open candidate/integrated-a500-r5.kicad_pro (inherited project name). No authoritative changes. Retain both candidates for comparison.

![Clock, SD0 and SD3 comparison](qspi.png)

## Recommendation

Carry this version forward provisionally. The clock and SD0 stay on F.Cu. The clock has continuous adjacent ground in the sampled geometry. There is a trade-off in SD0 length and coupling. Avoid locking this region until the remaining routes and timing are reviewed.

| Net | Before mm | After mm | Vias before → after | Samples outside adjacent GND before → after |
|---|---:|---:|---:|---:|
| SCLK | 17.43 | 17.34 | 2 → 0 | 345/2133 → 0/2121 |
| SD0 | 13.05 | 14.61 | 2 → 0 | 362/1599 → 72/1797 |
| SD1 | 11.06 | 11.06 | 2 → 2 | 342/1353 → 342/1353 |
| SD2 | 10.35 | 10.41 | 2 → 2 | 368/1266 → 376/1278 |
| SD3 | 22.30 | 22.63 | 2 → 2 | 468/2709 → 448/2757 |
| RP_BOOT_N (chip select) | 14.82 | 14.82 | 2 → 2 | 439/1821 → 439/1821 |

Distances sum planar segments, including the boot resistors' branches on chip select. They exclude via barrels. Samples test trace centres and both edges every 0.025 mm or less against saved In1/In2 fill. They include normal clearance voids around vias. They are not independent defects or a measurement of return current.

The four remaining paired transitions bypass the crowded U20 and U21 fanouts. SD1 and chip select are unchanged. SD2 and SD3 were adjusted locally. No claim that eight vias is a minimum. A front-only solution for all six has not been demonstrated.

## Local effects

Adjusted 3V3, ground, AMIGA_D15 and RP_BOOT_PULL. Restored parallel power via C34 and added local ground connections. Board via count remains 603. No crystal, USB data, regulator switch or core rail rerouting. Three-way checks are in qspi-check.json, planes.json and dc.json.

The rail-power-01 mixed-load screen (650 mA illustrative total, 1 mΩ per via) gives 19.06 → 18.70 mV at U20.64, 22.96 → 22.85 mV at U30.2 and 13.24 → 13.56 mV at flash U21.8. This is the positive-rail DC model only. It cannot establish local decoupling or transient performance.

KiCad 10.0.8 refill, save and recheck passed comparison against crystal-01. Same 71 opens by net, 131 inherited DRC findings by type, severity and affected IDs, zero parity findings. No locked track changes. Placement, pads, stackup, outline, zone outlines, rules and schematic comparisons passed. Conventional through vias, no detected via drill overlaps with pasted pads. No new inner signal tracks.

## Handover

- Review clock/SD0 coupling. The two 0.16 mm traces run parallel with roughly 0.16–0.17 mm edge spacing over parts of the capacitor escape. They are independent signals. Check the SD0 reference gap near the SD2 via at (59.03, 65.61) mm. SD2's sample count worsened slightly.
- SD3 remains the longest signal. Timing depends on the actual flash clock, drive strength, propagation delay and receiver margins. No signal-integrity or timing sign-off. Validate flash reads at intended settings on hardware.
- Next map the outstanding USB paths on a copy before changing copper. Preserve the existing regulator, rail and crystal work. Twenty USB data joins and 51 other joins remain. No fabrication approval.

### Reproduce from the hardware repository root

Requires previously installed r6.py and rail_dc.py, KiCad 10 Python bindings and CLI, matching libraries and NumPy. The first command writes a new comparison directory. The other commands read the packaged projects. Generated UUIDs may differ.

```sh
r=amiga/integrated-a500-r6
t=$r/tools/r6-checks
b=$r/trials/crystal-01/candidate
a=$r/trials/qspi-01/candidate
/usr/bin/python3 "$t/check_qspi.py" "$b" --out /tmp/r6-qspi
/usr/bin/python3 "$t/qspi_plane.py" "$b"/*.kicad_pcb "$a"/*.kicad_pcb
/usr/bin/python3 "$t/rail_dc.py" "$b"/*.kicad_pcb "$a"/*.kicad_pcb
```
