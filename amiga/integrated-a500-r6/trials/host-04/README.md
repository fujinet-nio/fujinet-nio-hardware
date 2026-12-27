# Host 04 • Internal address lines at the RP2350

Review copy from Host 03. Open joins fell from 19 to 17. KiCad track and via adjacency now connects U42 to U20 on all five upper address nets. The third pad on each remains open. Twelve other strobe and control joins remain.

![Internal address routes](R6-host-04.png)

| Net | Connected | Outstanding | U20 to U42 mm | Vias |
|---|---|---|---:|---:|
| Z_A19 | U20.19 to U42.16 | U66.5 | unchanged | 2 |
| Z_A20 | U20.20 to U42.15 | U64.3 | unchanged | 2 |
| Z_A21 | U20.21 to U42.14 | U66.13 | 34.056 | 4 |
| Z_A22 | U20.22 to U42.13 | U66.2 | 35.270 | 4 |
| Z_A23 | U20.23 to U42.12 | U66.1 | 36.484 | 4 |

## Routing decisions

The three shared runs use 0.15 mm tracks at 0.33 mm centres on B.Cu. A21 shortened by 1.70 mm and retained four vias. A18 moved around the new via groups, adding 0.812 mm. Eight signal vias and one ground via bring the board to 759 vias. All new vias are conventional 0.45 mm through vias with 0.20 mm drills.

The 3.3 V track now runs directly from C28.1 to U20.24 (2.325 mm centre to centre) instead of looping around the address pins. The local feed continues under the package. A ground link across the upper fan-out was replaced by a local connection from C56.2 to both ground planes at (64.075, 36.870) mm. Check both changes as part of power and decoupling review. Ground fill at the via centre does not establish loop impedance.

## Return paths and limitations

The added A21, A22 and A23 routes have respectively 4.752, 5.254 and 4.504 mm of aggregate centreline outside the adjacent ground fill. Excluding points within 0.8 mm of their own vias leaves 0.175, 0.494 and 0.000 mm. This distinguishes local via clearances from other gaps. It does not establish electrical performance. Review return currents at transitions, parallel coupling and timing with the remaining branches attached.

Whole-track centre and edge samples outside ground increased from 13.0% to 14.2% for A21 and from 1366 to 1368 of 8880 samples for RX_LO_N. The crystal, SWD and 18 monitored USB/QSPI results were unchanged.

All 32 data nets retained their copper. The following counts of samples outside ground changed after zone refill (data.json).

| Net | Before | After | Samples |
|---|---:|---:|---:|
| /Z_D7 | 991 | 1015 | 6372 |

## Verification and continuation

KiCad 10.0.8 retained all 128 baseline findings, including four hole-clearance findings, with zero parity errors after refill. The checks found no via drills intersecting pasted pads. Placement, outline, zone definitions, rules, stackup and copper outside the six named nets were preserved. The authoritative board is untouched. Do not fabricate.

See host04-check.json for hashes, deltas and remaining joins, links.json for native copper traversal, address.json and bus.json for endpoint audits, and the other JSON files for ground sampling.

Next plan the four U66 branches together and the separate U64.3 approach. A preliminary 0.05 mm grid search with existing copper fixed produced A19 and A21 detours over 180 mm and found no path for the other three. These exploratory results were discarded. They do not prove a physical blockage. Inspect the exits and local obstructions at both ends before trying further full-length routes.

## Reproduce

From the hardware repository root, use KiCad 10.0.8 with matching libraries, Python bindings and the previous r6-checks helpers. The first command creates a fresh isolated candidate from the stored geometry. UUIDs can differ. The subsequent commands inspect the supplied candidate. Its project filename still contains r5.

```sh
r=amiga/integrated-a500-r6
t=$r/tools/r6-checks
b=$r/trials/host-03/candidate
d=$r/trials/host-04
a=$d/candidate
/usr/bin/python3 "$t/check_host04.py" "$b" --out /tmp/r6-host04
for s in host03_address host02_bus; do
    /usr/bin/python3 "$t/$s.py" "$a"/*.kicad_pcb "$d/host04-check.json"
done
for s in host04_links host04_ground host04_fill; do
    /usr/bin/python3 "$t/$s.py" "$a"/*.kicad_pcb
done
for s in host04_compare host03_data control_prior; do
    /usr/bin/python3 "$t/$s.py" "$b"/*.kicad_pcb "$a"/*.kicad_pcb
done
```
