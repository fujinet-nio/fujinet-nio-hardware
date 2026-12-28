# R6 electrical review 04 • WAIT_SINK

[Open the review project](candidate/integrated-a500-r5.kicad_pro) · [KiCad checks](er04-check.json) · [Control paths](controls.json) · [Nearby signals](nearby.json) · [Ground links](ground.json)

Use ER 04 as the next review candidate. The inherited project filename retains the R5 stem. This copy derives from ER 03. Both the earlier candidate and Host 10 remain available for comparison. There is no automatic transfer to the root PCB.

## U71 pin 8 to U93 pin 2

| Measurement | ER 03 | ER 04 |
|---|---:|---:|
| Pad-centre path, mm | 111.858 | 107.288 |
| Layer changes | 14 | 12 |
| Centreline outside adjacent ground fill, mm | 23.312 | 14.928 |
| Longest continuous uncovered span, mm | 1.678 | 1.510 |
| Uncovered beyond 0.8 mm from signal vias, mm | 7.114 | 1.149 |

![Signal over adjacent ground at two sections](R6-ER04-ground.png)

Gold shows the 0.125 mm trace over the refilled In1.Cu plane. The ER 03 trace crossed openings around the A18–A20 and A4 vias. ER 04 moves the trace away from their edges. A shorter 106.148 mm trial left 21.049 mm of uncovered centreline. The selected route adds 1.140 mm compared with that trial and reduces the uncovered distance by 6.121 mm.

![Changes at U93 and U71](R6-ER04.png)

Near U93 the signal stays on F.Cu. Two local ground connections replace the surface link between R115.2 and U93.4. R115.2 now has a 0.85 mm trace to a ground via and U93.4 has a 1.05 mm trace. Both traces are 0.30 mm wide. The ground check verifies direct pad-to-via geometry and GND fill at the via positions on both inner layers. Signal vias fell by two and ground vias rose by two. The board still has 896 conventional through vias.

Near U71 the leftward detour is shorter. The more direct path across READ_DRIVE conflicted with interlock copper and was rejected. Only WAIT_SINK and GND copper changed. The circuit, components, J40 geometry, project rules and stackup remain unchanged.

## Evidence and limits

KiCad 10.0.8 zone refill and reload confirmed zero open joins, zero schematic parity errors and the same 128 DRC findings. These include four J1 hole clearances, 123 silkscreen issues and one library mismatch. The drill-in-paste screen passed. Address, data, control and power checks passed, including 117 reachable 3V3 pads.

The ground comparison sampled track centrelines at intervals up to 0.025 mm over the adjacent inner plane. No new uncovered samples were detected on the 29 unchanged non-ground nets checked within 1.5 mm of changed via sites. The U43.18 to U20.49 strobe path gained 0.650 mm of coverage, reducing its uncovered length from 24.126 to 23.476 mm. TX_LO_N and LDS measurements match ER 03. The USB checks match ER 03, including the remaining U1 trace-edge concern.

Lengths exclude via barrels. The pad-centre measurement adds 0.0125 mm inside U71 to the physical trace total. The 0.8 mm exclusion is a diagnostic filter. Neither it nor a filled centreline establishes return-current continuity, timing or signal integrity. Retain the fabrication hold.

## Next review

Check the RP2350 regulator and local ground returns on this exact board, starting at U20, L20, C24 and C25. Compare against the earlier power work before changing copper. Continue with power distribution, clock, flash, USB, host timing, ERC, mechanical and assembly checks, including J1 and the four-layer prototype cost ceiling.

## Reproduce

From the hardware repository root with KiCad 10.0.8, matching Python bindings and the previous R6 helpers. New object UUIDs can vary.

```sh
set -e
r=amiga/integrated-a500-r6
t="$r/tools/r6-checks"
src="$r/trials/er-03/candidate"
out=$(mktemp -d)
/usr/bin/python3 "$t/check_er04.py" "$src" --out "$out"
for p in "$out"/er04-*/candidate/*.kicad_pcb; do
  /usr/bin/python3 "$t/er04_reference.py" "$src"/*.kicad_pcb "$p"
  for check in er01_reference er02_usb; do
    /usr/bin/python3 "$t/$check.py" "$r/trials/host-10/candidate/"*.kicad_pcb "$p"
  done
  for check in er04_ground er01_paths er02_controls host10_links host09_links host08_links host07_links host06_power; do
    /usr/bin/python3 "$t/$check.py" "$p"
  done
  for check in host02_bus host03_address; do
    /usr/bin/python3 "$t/$check.py" "$p" "$out"/er04-*/er04-check.json
  done
done
```
