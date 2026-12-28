# Host 09 • Seven control connections

Host 08 had ten open joins. This review candidate closes seven, leaving Z_READ, ACK_REQ and Z_UDS_N at U20. See host09-check.json for hashes, deltas and DRC results.

![New routes](R6-host-09.png)

| Net | Connected pads | Added mm | Added vias | Outside adjacent ground mm |
|---|---|---:|---:|---:|
| AMIGA_AS_N | J40.74, U42.9 | 78.785 | 3 | 5.101 |
| AMIGA_UDS_N | J40.72, U43.2 | 24.161 | 5 | 5.231 |
| ACK_REQ_C | U84.1, U98.2 | 31.674 | 6 | 8.471 |
| ANY_LANE | U79.4, U84.2 | 27.109 | 4 | 5.311 |
| IRQ_SINK | U82.4, U93.6 | 56.371 | 4 | 6.535 |
| TX_LO_N | R50.2, U44.1, U72.4 | 172.495 | 10 | 15.53 |
| WAIT_SINK | U71.8, U93.2 | 111.846 | 14 | 22.641 |

Track lengths exclude via barrels. The last column sums samples outside ground at intervals up to 0.025 mm. Review TX_LO_N's long excursion around the board, WAIT_SINK's fourteen transitions, the AS run beside D0, and changed ground connections at U94, U40 and U41. Four local ground vias replace sections of outer copper. The project uses 0.45 mm through vias with 0.20 mm drills. Copper edits also affected IRQ and acknowledgement logic, the processor core rail and the U71 supply escape. Check return currents, timing, power drop and coupling before fabrication.

KiCad refill and parity comparison passed with 128 inherited findings including four hole clearance findings. Total vias rose from 814 to 864. The seven completed networks, 46 address networks, both Host 08 strobes and 117 pads on 3V3 passed connectivity checks.

## Reproduce

From the hardware repository root with KiCad 10.0.8, matching Python bindings and the preceding R6 helpers, run

```sh
r=amiga/integrated-a500-r6
/usr/bin/python3 "$r/tools/r6-checks/check_host09.py" "$r/trials/host-08/candidate" --out /tmp/r6-host09
for check in host09_links host09_fill host08_links host07_links host06_power; do
  /usr/bin/python3 "$r/tools/r6-checks/$check.py" "$r/trials/host-09/candidate/"*.kicad_pcb
done
```
