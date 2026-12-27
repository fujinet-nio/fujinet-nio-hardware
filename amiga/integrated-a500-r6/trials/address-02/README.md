# R6 address 02 • U20 to U40

Review candidate derived from address-01. Keep the inherited project filename. No authoritative transfer.

![Front and rear copper viewed from above](address02.png)

KiCad 10.0.8 after refill reports 41 → 39 open joins. Only Z_A7 and Z_A8 closed. Z_A1 through Z_A18 now have no reported opens on the processor side. Host-side AMIGA_A5 and upper address connections remain open. See address02-check.json for hashes and the complete remaining list.

| Net | Length | Width | Through vias |
|---|---:|---:|---:|
| Z_A7 | 17.555 mm | 0.15 mm | 2 |
| Z_A8 | 15.959 mm | 0.15 mm | 2 |

The rear routes pass beneath the C26 area. To make space, the patch adjusts A3–A6, A9, A10, SWDIO, host A19 and BUS_PERMIT. The only new 0.13 mm sections are on A5 (1.77 mm rear), A6 (1.89 mm rear) and A9 (2.06 mm front). Check fabrication tolerances before ordering. Total via count rises from 670 to 674.

Placement, board edges, zone boundaries, stackup, rules, locked copper and all unrelated tracks and vias are preserved. Schematic parity is clean. The same 128 DRC findings remain, including four hole-clearance findings. This board is incomplete.

## Ground review

The 18 previously monitored USB and QSPI nets give identical results in prior.json. Local coverage is mixed. comparison.json samples whole tracks at both edges and the centre every 0.025 mm or less, including via clearances. The share outside adjacent ground increases on A9 (14.2% → 19.6%) and A5 (14.5% → 19.2%), while A6 improves (17.2% → 14.8%). These are sample fractions, not electrical loss estimates.

fill.json checks the new segments only. A7 has about 0.62 mm of centreline outside adjacent ground more than 0.8 mm from its route vias, A8 has none by that test and A9 has 0.90 mm. The distance filter only considers vias in the supplied paths. Inspect these gaps and ground continuity around the layer changes before accepting this layout. Keep address-01 available for comparison.

## Reproduce

From the hardware repository root using KiCad 10 with matching libraries, CLI, Python bindings and the previously committed r6.py, qspi.py and control_prior.py. Generated item UUIDs may differ.

```sh
r=amiga/integrated-a500-r6
t=$r/tools/r6-checks
b=$r/trials/address-01/candidate
a=$r/trials/address-02/candidate
/usr/bin/python3 "$t/check_address02.py" "$b" --out /tmp/r6-address02
/usr/bin/python3 "$t/address02_fill.py" "$a"/*.kicad_pcb
/usr/bin/python3 "$t/address02_compare.py" "$b"/*.kicad_pcb "$a"/*.kicad_pcb
/usr/bin/python3 "$t/control_prior.py" "$b"/*.kicad_pcb "$a"/*.kicad_pcb
```
