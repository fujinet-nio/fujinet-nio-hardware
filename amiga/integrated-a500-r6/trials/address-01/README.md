# R6 address routing 01 — U20 to U41

Review copy from control-01. Open candidate/integrated-a500-r5.kicad_pro (inherited name). No transfer to the authoritative PCB.

![Address routing on both outer layers](address.png)

## Why route the group together?

The previous single-line trial for Z_A15 needed 38.37 mm and six vias. Its shorter alternative displaced Z_A13. This design uses the space on both sides of U20's pad row for vias and staggers the transitions near U41. Rerouting Z_A9, Z_A12 and Z_A13 and adjusting rear segments of Z_A3 and Z_A6 opened the space for four more lines. Each of the five neighbours still connects and retains its previous via count.

| New signal | Planar length | Width | Through vias |
|---|---:|---:|---:|
| Z_A10 | 18.94 mm | 0.15 mm | 2 |
| Z_A11 | 20.89 mm | 0.15 mm | 2 |
| Z_A14 | 19.85 mm | 0.15 mm | 2 |
| Z_A15 | 20.18 mm | 0.15 mm | 2 |

## Checks and review points

KiCad 10.0.8 refill, save and recheck gave 45 → 41 open joins, exactly the four listed. Zero parity findings. The same 128 DRC findings matched by item IDs, type and severity. Total vias 662 → 670. Added vias use 0.45 mm diameter and 0.20 mm through drills. No detected drill intersections with pasted pads. No footprint, rule, schematic, stackup, zone outline, edge, locked copper or non-address routing changes. See address01-check.json for net totals, hashes and the remaining opens.

The four new lines showed no centreline samples outside the adjacent ground fill beyond 0.8 mm of their own vias. Sampling interval ≤0.025 mm. This screen excludes transition areas from that metric. See fill.json for total gaps. On A3 and A6 the file covers only the changed segments, with no new vias in those segments.

The wider check in comparison.json samples both edges and the centre along each complete trace. A9 had 298 of 2295 points outside fill before and 339 of 2379 after (13.0% → 14.2%). Its final centreline gaps are local to the transitions. The other four rerouted neighbours improved by this measure. Review A9 transitions and the parallel address runs for coupling and timing before acceptance. The sample counts for all 12 USB and six QSPI nets match control-01 in prior.json. These checks do not demonstrate electrical readiness.

## Continue

Use this candidate as the next input. Investigate Z_A7 and Z_A8 between U20 and U40 together, especially the space beside C26 and the SWD and AMIGA_A19 crossings near U40. Preserve the completed lines and verify any changes against this checkpoint. The existing hole, footprint and silkscreen findings and power and return path reviews remain open.

## Reproduce

From the hardware repository root using KiCad 10 with matching libraries, CLI, Python bindings and the previously committed r6.py, qspi.py and control_prior.py. Generated item UUIDs may differ.

```sh
r=amiga/integrated-a500-r6
t=$r/tools/r6-checks
b=$r/trials/control-01/candidate
a=$r/trials/address-01/candidate
/usr/bin/python3 "$t/check_address01.py" "$b" --out /tmp/r6-address01
/usr/bin/python3 "$t/address01_fill.py" "$a"/*.kicad_pcb
/usr/bin/python3 "$t/address01_compare.py" "$b"/*.kicad_pcb "$a"/*.kicad_pcb
/usr/bin/python3 "$t/control_prior.py" "$b"/*.kicad_pcb "$a"/*.kicad_pcb
```
