# R6 data 01 • U46 to RP2350

Review copy of address-02. Keep the inherited KiCad project stem. The authoritative PCB is unchanged.

![Before and after on the rear, with the front connections at right](data01.png)

KiCad reports 39 → 37 open joins after refill. Only Z_D1 and Z_D6 closed. All sixteen processor-side data nets now have no reported opens. Fourteen separate AMIGA_D connections remain open on the host side, including all eight low bits. Review those eight as a group next.

| Added branch | Endpoints | Added length | Width | Added vias |
|---|---|---:|---:|---:|
| Z_D1 | U46.17 to U20.26 | 20.099 mm | 0.15 mm | 2 |
| Z_D6 | U46.12 to U20.38 | 19.549 mm | 0.18 mm | 2 |

The existing U44 connections remain. The pink RP_RUN detour around D5 disappeared when the reset via moved to the other side of the D7 route. Total reset copper fell from 197.703 to 168.696 mm with the same five vias. D7 also lost 1.632 mm. D0, D2, D3, D4 and D5 gained between 0.15 and 0.96 mm each. All rerouted data sections use 0.15 or 0.18 mm tracks. See data01-check.json for whole-net lengths, input and output hashes and remaining joins.

## Validation and limitations

KiCad 10.0.8 found zero parity issues and the same 128 DRC findings, including four hole-clearance findings. Board via count rose from 674 to 678. The through-via and pasted-pad drill checks passed. The comparison preserved placement, zone boundaries, board edges, stackup, rules, locked copper and tracks and vias outside Z_D0–7 and RP_RUN. The USB and QSPI ground sample counts match on all 18 monitored nets (prior.json).

Ground coverage needs review. In comparison.json the fraction of whole-net centre and edge samples outside adjacent ground rose on D7 from 14.5% to 15.6% and D5 from 7.8% to 8.7%. RP_RUN has fewer outside samples but a higher fraction after shortening. In fill.json the new D1 and D6 centrelines have approximately 0.10 and 0.30 mm outside ground more than 0.8 mm from the vias listed in each new path. D7 has 1.27 mm by that test. Inspect the transitions and nearby plane gaps before accepting. These geometric screens cannot establish timing, signal integrity or fabrication readiness.

## Reproduce

From the hardware repository root using KiCad 10 with matching libraries, CLI, Python bindings and the previously committed r6.py, qspi.py and control_prior.py. Generated item UUIDs may differ.

```sh
r=amiga/integrated-a500-r6
t=$r/tools/r6-checks
b=$r/trials/address-02/candidate
a=$r/trials/data-01/candidate
/usr/bin/python3 "$t/check_data01.py" "$b" --out /tmp/r6-data01
/usr/bin/python3 "$t/data01_fill.py" "$a"/*.kicad_pcb
/usr/bin/python3 "$t/data01_compare.py" "$b"/*.kicad_pcb "$a"/*.kicad_pcb
/usr/bin/python3 "$t/control_prior.py" "$b"/*.kicad_pcb "$a"/*.kicad_pcb
```
