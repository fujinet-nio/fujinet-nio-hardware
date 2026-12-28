# R6 electrical review 02 • U1 ground coverage and control paths

[Review project](candidate/integrated-a500-r5.kicad_pro) · [Verification](er02-check.json) · [USB measurements](usb.json) · [Control paths](controls.json)

Keep Host 10 as the zero-open reference. ER 02 is a separate candidate derived from ER 01. The project retains the inherited R5 filename. No production transfer.

## Near U1

Only Z_UDS_N and GND changed. The two signal vias now sit at (45.990, 70.890) and (46.710, 71.946) mm. The ground via for U1.5 is at (47.000, 72.443) mm. The U43.18 to U20.49 path is 107.262 mm with 16 transitions. ER 01 measured 106.957 mm, Host 10 measured 185.723 mm.

![Refilled ground planes and relevant USB tracks](R6-ER02-USB.png)

White follows each USB centreline over the adjacent inner ground layer. The gold band shows the nominal 0.20 mm track. Teal shows filled ground polygons and navy shows openings.

Relative to Host 10, ER 01 lost 0.592 mm of RP_DM and 0.098 mm of LINK_DP centreline coverage. ER 02 shows zero additional uncovered length at the same 0.025 mm sampling interval across all twelve USB nets and LDS. See [reference.json](reference.json). This compares coverage on unchanged tracks.

The finer U1 scan uses steps of at most 0.005 mm in x = 45–47.5 and y = 71–73 mm. Both centrelines are covered throughout this window. Sampling parallel lines 0.100 mm either side of each segment still shows additional uncovered lengths of 0.948 mm on one RP_DM edge and 0.354 mm on one LINK_DP edge. Offset samples omit curved joins. The nominal separation from the second UDS via centre to the horizontal RP_DM centreline is 0.526 mm. The via radius plus plane clearance is 0.525 mm. This leaves about 0.001 mm of nominal centreline margin, far too little to assume coverage after manufacturing variation. Treat this as a layout improvement with a remaining USB review item. Further tiny via shifts are unlikely to provide robust full-width coverage. Revisit the crossing topology during USB review. No impedance or timing sign-off.

## Which control path next?

![Control paths at the same scale](R6-ER02.png)

| Endpoints | Direct mm | Routed mm | Vias | Outside adjacent GND mm | Longest gap mm |
|---|---:|---:|---:|---:|---:|
| TX_LO_N U72.4 to U44.1 | 76.637 | 172.536 | 10 | 15.519 | 1.419 |
| WAIT_SINK U71.8 to U93.2 | 72.919 | 111.858 | 14 | 23.312 | 1.678 |

Distances follow the pad centres, including offsets up to 0.03 mm inside pads, excluding via barrels. TX_LO_N extends 1.550 mm from U44.1 to R50.2. The direct distances are geometric lower bounds. Ground gaps include the signal's own via clearances. Outside a 0.8 mm radius around those vias the totals are 4.547 and 7.114 mm respectively.

Try TX_LO_N first for length reduction. It takes a large perimeter detour. Preserve the R50 connection and check for new reference losses under neighbouring signals. WAIT_SINK has more transitions and uncovered length, so inspect its return path separately. Neither control trace has been edited here.

## Validation and hold

KiCad 10.0.8 refill and reload confirmed zero open joins, zero schematic parity errors, 894 through vias, no detected drill-in-paste overlap and unchanged DRC identities. Address, data, control and power checks passed, including 117 reachable 3V3 pads. Placements, board edge, zone definitions, locked copper, stackup, schematic and rules were preserved. The inherited 128 findings include four J1 hole clearances, 123 silkscreen findings and one library mismatch. Keep fabrication on hold pending electrical, ERC, mechanical, assembly and four-layer cost review.

## Reproduce from the hardware repository root

Use KiCad 10.0.8 with matching Python bindings and previous R6 helpers. Rebuilt copper UUIDs can vary.

```sh
set -e
r=amiga/integrated-a500-r6
t="$r/tools/r6-checks"
out=$(mktemp -d)
/usr/bin/python3 "$t/check_er02.py" "$r/trials/er-01/candidate" --out "$out"
for p in "$out"/er02-*/candidate/*.kicad_pcb; do
  for check in er01_reference er02_usb; do
    /usr/bin/python3 "$t/$check.py" "$r/trials/host-10/candidate/"*.kicad_pcb "$p"
  done
  for check in er01_paths er02_controls host10_links host09_links host08_links host07_links host06_power; do
    /usr/bin/python3 "$t/$check.py" "$p"
  done
  for check in host02_bus host03_address; do
    /usr/bin/python3 "$t/$check.py" "$p" "$out"/er02-*/er02-check.json
  done
done
```
