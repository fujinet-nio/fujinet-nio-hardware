# R6 electrical review 03 • TX_LO_N

[Open the review project](candidate/integrated-a500-r5.kicad_pro) · [Comparison](er03-check.json) · [Control paths](controls.json) · [Adjacent ground audit](nearby.json)

Start from ER 02. Keep Host 10 as the original zero-open reference. The KiCad project in this directory retains the inherited R5 filename. This is an isolated candidate for review.

![TX_LO_N on ER 02 and ER 03 with detail of the A11 and A22 crossing](R6-ER03.png)

## Routing decision

The long perimeter route went down the left side and across the bottom. ER 03 uses the connector side. Moving one via each on the host sides of A11 and A22 opened the passage. A11 changes layers at (87.65, 52.52) mm and A22 at (88.35, 53.55) mm. Both retain their original widths. R50 and its 1.55 mm connection are unchanged. The new TX_LO_N trace is 0.125 mm wide. New vias are conventional 0.45 mm through vias with 0.20 mm drills.

A shorter trial around 104 mm needed 14 layer changes and brought several vias close to other signals. The selected path uses 12 and gives nearby traces more room. An early A11 via location reduced coverage under A10. Moving it by 0.17 mm restored the sampled coverage.

| U72.4 to U44.1 | ER 02 | ER 03 |
|---|---:|---:|
| Pad-centre length, mm | 172.536 | 109.271 |
| Layer changes | 10 | 12 |
| Total outside adjacent ground fill, mm | 15.519 | 16.195 |
| Longest continuous gap, mm | 1.419 | 0.972 |
| Outside fill beyond 0.8 mm from own vias, mm | 4.547 | 3.297 |

The route is 63.265 mm shorter. Two extra transitions increase total uncovered centreline distance. Both the longest gap and the amount away from via openings decrease. The 0.8 mm filter is diagnostic. It does not demonstrate a suitable return path for the layer changes. Check ground stitching and coupling along the connector-side approach, especially the parallel run by RP_SWDIO, and verify bus timing before release.

## Whole-net copper

The table below sums every physical track, including the R50 extension. The path above follows pad centres, including the small in-pad offsets. Both exclude via barrels.

| Net | ER 02 mm | ER 03 mm | Vias | Outside adjacent ground fill, mm |
|---|---:|---:|---:|---:|
| AMIGA_A22 | 59.971 | 59.992 | 6 → 6 | 10.167 → 8.790 |
| AMIGA_A11 | 18.335 | 19.015 | 1 → 1 | 2.893 → 2.758 |
| TX_LO_N | 174.045 | 110.781 | 10 → 12 | 15.519 → 16.195 |

## Verification

KiCad 10.0.8 refill and reload confirmed zero open joins and zero schematic parity issues. The same 128 DRC findings remain, including four J1 hole clearances, 123 silkscreen findings and one library mismatch. The board now has 896 vias. All are through vias and the drill-in-paste screen passed. Only the three listed nets changed. J40, footprint placements, edges, zones, locked copper, stackup, rules and schematics were preserved.

Address, data, control and power checks passed, including 117 reachable 3V3 pads. WAIT_SINK, UDS and LDS path results match ER 02. Ground fill was sampled at intervals up to 0.025 mm over In1.Cu or In2.Cu as appropriate. Across 41 unchanged non-ground nets sampled within 1.5 mm of changed via sites, no additional uncovered centreline samples were found. This is a local screen. It cannot establish impedance, edge coverage or signal integrity.

The full USB and LDS comparison against Host 10 found no new centreline losses. The finer U1 check is unchanged from ER 02. Its trace-edge concern remains open. Keep fabrication on hold pending electrical, ERC, connector, mechanical, assembly and cost checks.

## Next

Use ER 03 as a working candidate. Inspect WAIT_SINK from U71.8 to U93.2, currently 111.858 mm, 14 transitions and 23.312 mm outside adjacent ground fill. Prioritise fewer transitions and better return coverage. Keep ER 02 as a fallback.

## Reproduction

From the hardware repository root with the existing R6 helpers, KiCad 10.0.8 and matching Python bindings. Fresh object UUIDs may differ.

```sh
set -e
r=amiga/integrated-a500-r6
t="$r/tools/r6-checks"
src="$r/trials/er-02/candidate"
out=$(mktemp -d)
/usr/bin/python3 "$t/check_er03.py" "$src" --out "$out"
for p in "$out"/er03-*/candidate/*.kicad_pcb; do
  /usr/bin/python3 "$t/er03_reference.py" "$src"/*.kicad_pcb "$p"
  for check in er01_reference er02_usb; do
    /usr/bin/python3 "$t/$check.py" "$r/trials/host-10/candidate/"*.kicad_pcb "$p"
  done
  for check in er01_paths er02_controls host10_links host09_links host08_links host07_links host06_power; do
    /usr/bin/python3 "$t/$check.py" "$p"
  done
  for check in host02_bus host03_address; do
    /usr/bin/python3 "$t/$check.py" "$p" "$out"/er03-*/er03-check.json
  done
done
```
