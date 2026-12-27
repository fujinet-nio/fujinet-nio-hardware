# R6 PC USB from D2 to U2

Review copy from usb-mux-01. Open candidate/integrated-a500-r5.kicad_pro (inherited name). This closes the remaining PC_DP and PC_DM joins and keeps existing USB copper. No transfer to the authoritative board.

![Front and rear copper viewed from above, with fills hidden](pc.png)

## Reading the measurements

| Added copper from D2 | End | Planar length | Parallel at nominal spacing | New vias |
|---|---|---:|---:|---:|
| D+ pin 6 | U2 pin 3 | 33.569 mm | 28.254 mm | 2 |
| D− pin 4 | Existing via to U2 pin 7 | 38.858 mm | 28.247 mm | 1 |

The main run uses the back, under the front power feed. Both tracks are 0.20 mm wide with a nominal 0.15 mm edge gap along the coupled section. The D− junction also has an existing 1.447 mm front leg to U2.7. The estimated D2 to U2 pad-centre difference is therefore about 6.74 mm excluding barrel lengths. The complete net copper totals include branches and connector copper and cannot establish path skew. Check both mux selections, unequal fanouts, return paths and impedance before acceptance.

The geometry script identifies added tracks by UUID and samples them every 0.02 mm or less against the adjacent inner ground fill. D+ has 2.128 mm and D− has 2.660 mm outside fill, all within 0.8 mm of PC signal vias. A first pass exposed gaps near the HI_ACTIVE and RUN_MODE vias. Moving those and adjusting CC1 at D2 removed the sampled gaps away from transitions. The nearest-ground distances in geometry.json cover all PC vias including inherited ones. This test cannot establish the quality of current return paths.

## Verification and continuation

KiCad 10.0.8 refill, save and recheck gave 57 → 55 open joins, zero parity findings and the same 131 existing findings compared by type, severity and item IDs. Total vias rose from 626 to 636. Added vias are 0.45/0.20 mm through vias. No drill intersections with pasted pads detected. No inner signal tracks, power feed edits, locked copper edits or placement changes. Local edits include ground, CC1/2, ESP boot and enable, RP run, boot pull, flash controls, HI_ACTIVE, RUN_MODE and SAFE. Check these alongside the outstanding control routes. See usb_pc-check.json for exact changes and seed hash.

Next work starts from this candidate. Four USB joins remain, RP_DP and RP_DM from U1 to R22/R23 and RP_USB_DP and RP_USB_DM onward to U20. Plan both sections together before changing the 51 other open joins. Keep the existing regulator, crystal and QSPI work intact. No fabrication approval.

## Reproduce from the hardware repository root

Use the existing r6.py, matching KiCad CLI, Python bindings and libraries. Generated IDs may differ.

```sh
r=amiga/integrated-a500-r6
t=$r/tools/r6-checks
b=$r/trials/usb-mux-01/candidate
a=$r/trials/usb-pc-01/candidate
/usr/bin/python3 "$t/check_usb_pc.py" "$b" --out /tmp/r6-usb-pc
/usr/bin/python3 "$t/pc_geometry.py" "$a"/*.kicad_pcb "$b"/*.kicad_pcb
```
