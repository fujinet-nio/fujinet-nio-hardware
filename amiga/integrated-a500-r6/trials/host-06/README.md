# Host 06 • A22 and A23 decoder branches

Host 05 review copy, 16 → 14 open joins. Native KiCad track and via traversal confirms all three pads on Z_A19, Z_A22 and Z_A23. The two remaining address joins are U64.3 on A20 and U66.13 on A21. Twelve strobe and control joins remain. Authoritative boards are unchanged.

![Three branches to U66](R6-host-06.png)

| Signal | Verified pads | Added branch mm | New branch vias |
|---|---|---:|---:|
| Z_A22 | U20.22, U42.13, U66.2 | 52.457 | 3 |
| Z_A23 | U20.23, U42.12, U66.1 | 52.521 | 3 |
| Z_A19 | U20.19, U42.16, U66.5 | existing branch revised | 0 net increase |

The new branches use 0.125 mm tracks, the project minimum. The lengths exclude changes to the existing U20–U42 runs. They are branches of separate bus signals. No length matching requirement was assumed. The 0.45 mm through vias use 0.20 mm drills. Six signal vias plus one ground via account for the increase from 763 to 770.

A18 and A21 moved locally to clear the taps. A19 changed course to share the rear passage. DATA_DRIVE, LO_ACTIVE, RX_HI_N and CYCLE_OK were adjusted near the decoder. No data-bus tracks or components moved. See host06-check.json for hashes and net deltas, links.json for traversal, address.json and bus.json for endpoint checks.

## Power and ground changes

![Previous and revised 3.3 V feed](R6-host-06-power.png)

The supply took a long path around U66. A 0.5 mm front trace now connects C125.1 to C70.1 and continues to the existing feed at y = 87.05 mm. The total length of 3.3 V tracks fell by 28.88 mm. Current now takes a different path through the upstream supply. Check the full distribution under load, including voltage drop, before accepting this revision.

Direct outer ground links near U20 and C125 were removed to clear the route. Their endpoints rely on the inner ground planes. A new ground via sits at (40.39, 81.72) mm. A traversal starting at C125.1 reached all 117 pads on /3V3. Both ground layers showed fill at all six checked locations. See power.json and ground.json. These checks establish connectivity and local fill only.

## Return paths and outstanding risks

The added A22 and A23 branches have 3.661 and 3.055 mm respectively outside adjacent ground fill along their centrelines. Excluding points within 0.8 mm of their own vias leaves 0.175 and 0.449 mm. See fill.json entries Z_A22_1 and Z_A23_1. The _0 entries are the local U20–U42 edits. The measures are aggregate estimates at 0.025 mm sample spacing.

Review the long parallel runs for crosstalk and timing, the rear runs beneath the crystal and processor, and the return loops around the moved vias. In particular, whole-net centre and edge samples outside ground rose on A19 from 10.5% to 12.7%, BUS_READY_C from 21.1% to 24.0%, DATA_DRIVE from 12.7% to 14.8%, A21 from 14.2% to 15.3%, RX_LO_N from 15.4% to 15.9% and SWCLK from 10.6% to 10.9%. See comparison.json. The monitored crystal and 18 USB/QSPI ground sampling results are unchanged.

All 32 data nets retained identical copper and ground sampling counts (data.json).

KiCad 10.0.8 retained the same 128 findings, including four hole clearances. Schematic parity returned zero findings. No special vias or via drills intersecting pasted pads were detected. The checks preserved placement, edge geometry, zone definitions, stackup, rules and copper outside the eleven named nets. Review only. Do not fabricate.

## Next pass

U64.3 remains enclosed by 3.3 V, A20_LOW and AS_ACTIVE. Test local exits by adjusting the latter two first. The U66.13 screen found a possible via, but no onward route has been established. See access.json. The grid diagnostic is a search aid, not a clearance or connectivity proof.

## Reproduce

Run from the hardware repository root with KiCad 10.0.8, matching libraries and Python bindings, and the earlier r6-checks helpers. The first command builds a fresh isolated copy from stored geometry. UUIDs may vary. Remaining checks inspect the supplied candidate. The project filename still contains r5.

```sh
r=amiga/integrated-a500-r6
t=$r/tools/r6-checks
b=$r/trials/host-05/candidate
d=$r/trials/host-06
a=$d/candidate
/usr/bin/python3 "$t/check_host06.py" "$b" --out /tmp/r6-host06
for s in host03_address host02_bus; do
    /usr/bin/python3 "$t/$s.py" "$a"/*.kicad_pcb "$d/host06-check.json"
done
for s in host06_links host06_access host06_fill host06_power host06_ground; do
    /usr/bin/python3 "$t/$s.py" "$a"/*.kicad_pcb
done
for s in host06_compare host03_data control_prior; do
    /usr/bin/python3 "$t/$s.py" "$b"/*.kicad_pcb "$a"/*.kicad_pcb
done
```
