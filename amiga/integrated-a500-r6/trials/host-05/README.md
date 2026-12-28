# Host 05 • A19 decoder branch

Host 04 review copy. Open joins fell from 17 to 16. KiCad native connectivity traversal from U20.19 now reaches both U42.16 and U66.5. See links.json for all five upper address signals. Four decoder branches and twelve other strobe and control joins remain.

![A19 branch](R6-host-05.png)

## Route selection

The new branch taps the existing A19 track near U42 at (70.990, 46.7225) mm. It crosses to the rear beneath the processor area and returns to the front beside U66. The 0.125 mm width is the project minimum. Four ordinary 0.45/0.20 mm through vias bring the board to 763. DATA_DRIVE, LO_ACTIVE and RX_HI_N changed locally to open a passage by U98. The 3.3 V feed beside U66 shifted by up to 0.2535 mm in X while retaining its 0.300387 mm width.

| A19 branch | Length mm | Vias | Outside ground mm | Outside away from vias mm |
|---|---:|---:|---:|---:|
| First connected trial, discarded | 69.257 | 4 | 10.942 | 7.067 |
| Retained candidate | 59.445 | 4 | 5.060 | 1.313 |

These are aggregate estimates along the added centreline using approximately 0.025 mm sampling. The last column omits samples within 0.8 mm of the branch's vias. See fill.json and first-fill.json. Only the shorter geometry is included. Both trial layouts had 16 joins and 128 DRC findings.

## Review before acceptance

The branch is long. Review loading, timing and coupling, especially near SWCLK, the processor and the neighbouring bus traces. Check the supply jog and fabrication margins at U66. The ground screen does not measure impedance or demonstrate timing. Whole-net centre and edge samples outside ground on A20 rose from 331 to 381 of 3354. LO_ACTIVE went from 1452/8688 to 1466/8730. Crystal, SWD and the 18 monitored USB/QSPI ground sample counts stayed unchanged.

All 32 data nets retained identical copper and ground sampling counts (data.json).

KiCad 10.0.8 retained the baseline DRC findings including four hole-clearance findings and returned zero schematic parity issues. No drill-in-paste or special via was detected. No changes to placements, outline, zone definitions, stackup, project rules or copper outside the five named nets. See host05-check.json for hashes and copper counts. Authoritative boards untouched. Do not fabricate.

## Where to work next

The new local access check searches an 8-neighbour grid with 0.025 mm spacing in a 4 mm square around each pad. It tests front-layer trace clearance and possible through-via positions using KiCad hit tests. For trapped pads it repeats the screen while omitting one net's tracks and vias at a time, retaining all pads. This is an approximate diagnostic. It does not test an onward route, zone fills, rule areas or complete DRC. No copper is removed from the board by this check.

| Pin | Net | Screen result |
|---|---|---|
| U66.1 | A23 | No exit found. Only omitting local 3.3 V copper revealed a via position. |
| U66.2 | A22 | No exit found. Inspect 3.3 V and IO_TOP. |
| U66.13 | A21 | Possible local via, onward passage unresolved. |
| U64.3 | A20 | No exit found. Inspect 3.3 V, A20_LOW and AS_ACTIVE. |

Next test A22 and A23 escapes together by reshaping the feed at the bottom of U66 while retaining its width and A19 access. Check both ends of the proposed path before adding long tracks. See access.json.

## Reproduce

From the hardware repository root use KiCad 10.0.8 with matching libraries, Python bindings and earlier r6-checks helpers. The first command builds a fresh isolated candidate from the retained route geometry. UUIDs may vary. The other commands check the supplied candidate. Its project filename inherits r5.

```sh
r=amiga/integrated-a500-r6
t=$r/tools/r6-checks
b=$r/trials/host-04/candidate
d=$r/trials/host-05
a=$d/candidate
/usr/bin/python3 "$t/check_host05.py" "$b" --out /tmp/r6-host05
for s in host03_address host02_bus; do
    /usr/bin/python3 "$t/$s.py" "$a"/*.kicad_pcb "$d/host05-check.json"
done
for s in host05_links host05_access host05_fill; do
    /usr/bin/python3 "$t/$s.py" "$a"/*.kicad_pcb
done
for s in host05_compare host03_data control_prior; do
    /usr/bin/python3 "$t/$s.py" "$b"/*.kicad_pcb "$a"/*.kicad_pcb
done
```
