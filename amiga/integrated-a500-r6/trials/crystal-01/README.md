# R6 crystal 01 — review candidate

Based on the pushed rail-power-01 project. Open candidate/integrated-a500-r5.kicad_pro (inherited file stem). No authoritative board changes.

![Crystal routing at the same scale](crystal.png)

## Decision

Keep this candidate for the QSPI review. All three 12 MHz oscillator nets now run on F.Cu. XIN no longer goes around C21 and its ground connection. The resistor-to-crystal connection goes directly to C22 and Y20. XOUT takes a longer front path to avoid both layer transitions. Six new ground vias serve C21, C22, Y20, C28 and C29. C39 retains its existing ground via connection. The board total rises from 599 to 603 vias.

| Net | Before, mm | Candidate, mm |
|---|---:|---:|
| RP_XIN | 16.6227 | 8.6259 |
| RP_XOUT | 7.3647 | 8.9317 |
| XTAL_OUT | 8.4772 | 5.3367 |
| Total | 32.4646 | 22.8943 |

These are sums of planar segment lengths, including capacitor branches and excluding via barrels. Only the three crystal nets and local ground copper changed. The diagram hides other back traces and planes.

## Checks and limitations

KiCad 10.0.8 refilled the zones and checked the saved project. Open joins unchanged by net (71 total). Same 131 DRC findings by type, severity and affected item IDs, including four hole clearances, a footprint mismatch and silkscreen findings. Zero schematic parity findings. Placement, pad data, board edges, zone boundaries, stackup, rules and schematic comparisons passed. No locked tracks changed. Through vias only. No via drill overlap detected on pasted pads.

crystal_plane.py samples each segment centre and both edges at intervals up to 0.025 mm against adjacent saved GND fill. Before, 256 of 900 XOUT points were outside fill, including the region at signal via clearances. After, zero of 2,817 samples across all three nets were outside fill. This geometric screen excludes via barrels and does not measure return current, capacitance, noise or oscillator startup.

Keep the existing 1 kΩ R21 and 15 pF C21/C22 values provisional. Review effective load including stray capacitance and coupling along the parallel XIN/XOUT section. Check oscillator startup and frequency on prototypes. The image alone cannot establish margin. No fabrication approval.

## Continue

Use this separate candidate as the input for U20 to U21 QSPI review. Check layer transitions and adjacent reference coverage first. Preserve power work. USB data and bus/control completion remain outstanding.

### Reproduce from the hardware repository root

Requires the existing r6.py and KiCad 10 Python bindings, CLI and matching libraries. The checker writes a new isolated directory. Fresh item UUIDs can change the generated board hash. The second command reads the packaged boards.

```sh
r=amiga/integrated-a500-r6
t=$r/tools/r6-checks
b=$r/trials/rail-power-01/candidate
a=$r/trials/crystal-01/candidate
/usr/bin/python3 "$t/check_crystal.py" "$b" --out /tmp/r6-crystal
/usr/bin/python3 "$t/crystal_plane.py" "$b"/*.kicad_pcb "$a"/*.kicad_pcb
```
