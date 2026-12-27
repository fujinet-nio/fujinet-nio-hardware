# R6 control routing 01

Use this isolated candidate for the next routing study. The inherited project name is candidate/integrated-a500-r5.kicad_pro. The source is usb-rp-01. No authoritative transfer.

![Six additions with front and back segments shown separately by line style](control.png)

## What changed

| Signal | Added mm | Width mm | New vias | Centreline outside ground beyond 0.8 mm of added vias, mm |
|---|---:|---:|---:|---:|
| LO_ACTIVE | 24.54 | 0.20 | 2 | 0.00 |
| CYCLE_OK | 19.46 | 0.20 | 2 | 0.65 |
| BUS_DISABLE | 40.49 | 0.20 | 3 | 0.00 |
| FLASH_ESP | 44.74 | 0.15 | 3 | 2.00 |
| RUN_MODE | 52.19 | 0.20 | 3 | 1.30 |
| DATA_VALID | 31.33 | 0.15 | 2 | 2.23 |

Lengths cover added copper only. I searched both outer layers on a 0.05 mm grid, allowing attachment along existing connected copper. Accounting for proximity to existing via clearances improved LO_ACTIVE and BUS_DISABLE ground coverage. The replay tool uses the selected coordinates. It does not repeat the experimental path search.

The first DATA_VALID path needed eight vias. The two-via alternative shifts the local Z_READ and HI_ACTIVE transitions and removes one 4.67 mm rear GND track between ground vias at (68.3125,99.1) and (65.0125,95.8). Both ground vias remain connected to the planes. Existing Z_READ opens are unchanged. No power rail, USB data, crystal, regulator or QSPI copper edited.

## Checks and limits

KiCad 10.0.8 refill, save and recheck confirmed 51 → 45 joins, exactly the six above, zero schematic parity errors and identical 128 DRC findings matched by item IDs, severity and type. Vias 647 → 662. All new vias use 0.45 mm diameter and 0.20 mm through drills. No detected drill intersections with pasted pads, inner signal tracks, locked copper changes or placement changes. Rules, project, schematics, stackup, zone outlines and edges checked unchanged.

The adjacent ground fill sample counts across the centre and edges of all 12 USB and six QSPI nets were unchanged. See prior.json. The new control traces were sampled at intervals up to 0.025 mm in fill.json. The 0.8 mm radius separates transition areas for reporting only. Review the gaps on DATA_VALID, CYCLE_OK and the adjusted HI_ACTIVE route (1.09 mm outside that radius), plus the recovery controls. Check timing and return currents before accepting this routing. Existing hole, silk and footprint findings remain.

## Next investigation

Start from control-01. Treat the U20 to U41 address lines as a group. The rejected Z_A15 route ran 38.37 mm with six vias for roughly 18.6 mm straight-line distance. Releasing Z_A13 in a search model allowed a 19.26 mm two-via route but displaced another signal. Keep the existing Z_A12 and Z_A13 connections until a replacement accounts for the whole group, including nearby C27 and the SWD traces. No address-bus trial copper was retained.

## Reproduction

From the hardware repository root with the existing r6.py and qspi.py, matching KiCad libraries, CLI and Python bindings. New copper IDs vary.

```sh
r=amiga/integrated-a500-r6
t=$r/tools/r6-checks
b=$r/trials/usb-rp-01/candidate
a=$r/trials/control-01/candidate
/usr/bin/python3 "$t/check_control.py" "$b" --out /tmp/r6-control
/usr/bin/python3 "$t/control_fill.py" "$a"/*.kicad_pcb
/usr/bin/python3 "$t/control_prior.py" "$b"/*.kicad_pcb "$a"/*.kicad_pcb
```
