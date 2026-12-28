# Host 07 • Address bus connectivity complete

Host 06 review copy, 14 → 12 open joins. No authoritative changes. Continue from this candidate for routing trials only.

![Address branches and local crossings](R6-host-07.png)

KiCad's connectivity graph was walked separately on each side of each buffer for A1 through A23. All 46 networks reached exactly the expected pads (links.json). The check does not simulate buffer direction, timing or logic. It checks the pin map carried forward in this design.

| New branch | Pads on connected network | New copper mm | New vias | Centreline outside adjacent GND mm |
|---|---|---:|---:|---:|
| Z_A20 | U20.20, U42.15, U64.3 | 55.009 | 3 | 9.557 |
| Z_A21 | U20.21, U42.14, U66.13 | 54.333 | 5 | 12.643 |

Distances exclude existing copper and via barrels. The branches use 0.125 mm tracks. All ten added vias including two for power are conventional 0.45 mm through vias with 0.20 mm drills. Board total 770 → 780.

## Local changes

- At U64 the 3.3 V feed crosses behind A20 between (68.3, 86.38) and (69.9, 86.38) mm. Removing the feed also passed connectivity, but would have left the area relying on the longer alternate supply path. This revision keeps the feed at 0.300387 mm width. Total 3.3 V trace length rose 1.4112 mm. All 117 pads are reachable from C125.1. Voltage drop and transients remain unverified.
- A20 required changes to Z_AS_N, RP_SWDIO, DATA_VALID, AS_ACTIVE and Z_READ. The address strobe narrows to 0.125 mm for 9.332 mm. Both Z_AS_N and Z_READ still have an open join elsewhere on their networks.
- A21 required changes to A18, A19, A22, A23, RX_HI_N and RP_SWCLK. The rear branch passes beneath Y20. The front debug clock narrows from 0.20 to 0.125 mm and passes just 0.1375 mm from the bounding edge of Y20.3. Check crystal startup and debug activity when assessing this placement.

## Review gates

KiCad 10.0.8 refill and parity comparison passed. The 128 pre-existing findings include four hole clearance findings, 58 silk overlaps, 64 silk over copper, one silk edge clearance and one library footprint mismatch. Keep the hole clearances open for manufacturing review. See host07-check.json for hashes, copper changes and remaining connections.

The centreline screen samples at intervals up to 0.025 mm. Even discounting samples within 0.8 mm of each branch's new vias, 6.079 mm on A20 and 7.486 mm on A21 fall outside adjacent ground in aggregate. These are sums across the branch, not single uninterrupted gaps. Review return current paths, fanout loading and timing before accepting this copper. See fill.json and comparison.json. The latter samples both edges as well as the centre.

The crystal traces retained their sampling counts. SWCLK samples outside adjacent ground rose from 1503 of 13800 to 1646 of 13884. BUS_READY_C copper stayed fixed but outside samples rose from 477 to 512 of 1986. A19, A22 and A23 also show increased exposure. Check these alongside the new branches.

All 32 data nets retained their copper. The following counts of samples outside ground changed after zone refill (data.json).

| Net | Before | After | Samples |
|---|---:|---:|---:|
| /AMIGA_D15 | 1687 | 1728 | 11145 |
| /Z_D2 | 678 | 730 | 4506 |

All 18 monitored USB, boot and QSPI networks retained their ground sampling counts (prior.json).

## Next work

Start with the remaining host-side AS and UDS joins and the buffered AS, UDS, LDS and READ escapes. Keep the new address connectivity check in the regression run. The other six joins are ACK_REQ, ACK_REQ_C, ANY_LANE, WAIT_SINK, IRQ_SINK and TX_LO_N.

## Reproduce

Run from the hardware repository root with KiCad 10.0.8, matching libraries and Python bindings, and the earlier r6-checks helpers. The first command builds a fresh isolated copy from stored geometry. UUIDs may vary. Remaining checks inspect the supplied candidate. The project filename still contains r5.

```sh
r=amiga/integrated-a500-r6
t=$r/tools/r6-checks
b=$r/trials/host-06/candidate
d=$r/trials/host-07
a=$d/candidate
/usr/bin/python3 "$t/check_host07.py" "$b" --out /tmp/r6-host07
for s in host03_address host02_bus; do
    /usr/bin/python3 "$t/$s.py" "$a"/*.kicad_pcb "$d/host07-check.json"
done
for s in host07_links host07_fill host06_power; do
    /usr/bin/python3 "$t/$s.py" "$a"/*.kicad_pcb
done
for s in host07_compare host03_data control_prior; do
    /usr/bin/python3 "$t/$s.py" "$b"/*.kicad_pcb "$a"/*.kicad_pcb
done
```
