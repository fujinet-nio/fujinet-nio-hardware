# R6 electrical review 01 • Upper data strobe

[Open the review project](candidate/integrated-a500-r5.kicad_pro) · [Copper comparison](er01-check.json) · [Plane comparison](reference.json)

Host 10 stays the zero-open reference. This candidate changes only Z_UDS_N and GND. The inherited project filename keeps KiCad associations intact. Leave the R6 placement seed and R5 alone.

![Upper and lower data strobes](R6-ER01.png)

## What changed

U43.18 to U20.49 is 78.766 mm shorter. The UDS branch to U20 now joins the rear of the existing junction via. That removes one transition from the shared path while the U64 path still needs the via. The gap in trace length between the two U20 strobes falls from 101.801 to 23.035 mm. This is a physical comparison, not a timing specification.

All dimensions below are mm. Transitions count layer changes along each path. Outside measures the total track centreline without adjacent inner GND fill. Far excludes samples within 0.8 mm of any via on that signal, a diagnostic filter. Longest is the largest contiguous uncovered span on one layer.

| Board | Net | Path | Shared | Branch | Total | Transitions | Outside | Far | Longest |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Host 10 | UDS | U43.18 → U20.49 | 10.990 | 174.734 | 185.723 | 20 | 32.447 | 10.340 | 1.520 |
| Host 10 | UDS | U43.18 → U64.9 | 10.990 | 3.641 | 14.630 | 2 | 2.546 | 0.175 | 0.975 |
| Host 10 | LDS | U43.17 → U20.52 | 17.440 | 66.482 | 83.922 | 18 | 26.034 | 5.099 | 2.193 |
| Host 10 | LDS | U43.17 → U64.5 | 17.440 | 5.761 | 23.201 | 2 | 5.057 | 2.625 | 2.193 |
| ER 01 | UDS | U43.18 → U20.49 | 10.990 | 95.967 | 106.957 | 16 | 24.254 | 4.305 | 1.520 |
| ER 01 | UDS | U43.18 → U64.9 | 10.990 | 3.641 | 14.630 | 2 | 2.546 | 0.175 | 0.975 |
| ER 01 | LDS | U43.17 → U20.52 | 17.440 | 66.482 | 83.922 | 18 | 26.034 | 5.099 | 2.193 |
| ER 01 | LDS | U43.17 → U64.5 | 17.440 | 5.761 | 23.201 | 2 | 5.057 | 2.625 | 2.193 |

Measurements follow the copper tree between pad centres, splitting the LDS tee and bridging the 0.0125 mm offset inside the old UDS annulus. Via barrels are excluded. Values round independently. Samples are at most 0.025 mm apart over In1.Cu for front tracks and In2.Cu for rear tracks. See [before](before-paths.json) and [after](after-paths.json).

## Ground and trade-offs

The route replaces long ground links with local connections, including at U1, C93, C95 and U85. UDS vias fall from 20 to 17 across the whole tree. Ground vias rise from 93 to 99. The board now has 894 vias. Added vias are conventional 0.45 mm through vias with a 0.20 mm drill. The new signal trace is 0.125 mm wide.

Two initial UDS via positions reduced adjacent ground coverage beneath LDS. Moving them restored the sampled coverage. The follow-up comparison checks LDS and the USB nets ending in _DP or _DM at identical points before and after refill. Additional uncovered stretches found across those tracks — RP_DM 0.592 mm, LINK_DP 0.098 mm. This comparison cannot show the actual return current path. Inspect U1 ground access, nearby USB coupling, plane continuity and stitching around the strobe transitions before promotion. The absolute uncovered UDS distance fell while its fraction of the shorter path rose.

## Validation and next work

KiCad 10.0.8 refill and reload gave zero opens, zero schematic parity errors and unchanged DRC identities. Address, data, control and power checks passed, including 117 reachable 3V3 pads. No placement, zone definition, edge, locked copper, stackup, schematic or project rule changes were detected. The drill-in-paste screen passed.

Keep the manufacturing hold. The 128 inherited findings include four J1 hole clearances, 123 silkscreen issues and one footprint library mismatch. Host timing, power, USB, QSPI, crystal, ERC, mechanical fit and the four-layer prototype quote still need review. First inspect the UDS vias at (46.05, 70.97) and (46.64, 71.94) mm next to RP_DM and LINK_DP, along with the U1.5 ground via at (46.99, 72.42) mm. Compare TX_LO_N and WAIT_SINK afterwards. Keep Host 10 available for regression comparisons.

## Reproduce from the hardware repository root

Use KiCad 10.0.8, matching Python bindings and the existing R6 helpers. Rebuilds may assign fresh UUIDs. Compare geometry and results.

```sh
set -e
r=amiga/integrated-a500-r6
t="$r/tools/r6-checks"
h="$r/trials/host-10/candidate"
d="$r/trials/er-01"
out=$(mktemp -d)
/usr/bin/python3 "$t/check_er01.py" "$h" --out "$out"
for p in "$out"/er01-*/candidate/*.kicad_pcb; do
  /usr/bin/python3 "$t/er01_paths.py" "$h"/*.kicad_pcb
  /usr/bin/python3 "$t/er01_paths.py" "$p"
  /usr/bin/python3 "$t/er01_reference.py" "$h"/*.kicad_pcb "$p"
  for check in host10_links host09_links host08_links host07_links host06_power; do
    /usr/bin/python3 "$t/$check.py" "$p"
  done
  for check in host02_bus host03_address; do
    /usr/bin/python3 "$t/$check.py" "$p" "$out"/er01-*/er01-check.json
  done
done
```
