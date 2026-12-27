# R6 USB local 01 — engineering checkpoint

Derived from the pushed qspi-01 project. Open candidate/integrated-a500-r5.kicad_pro (inherited file stem). No authoritative transfer. Continue from this copy with the mux area editable. Keep qspi-01 for comparison.

![USB copper and two details](usb.png)

Coloured pads identify USB polarity, including still-open pads. Dashed lines represent rear USB traces. Copper geometry comes from KiCad. See geometry.json for every USB pad and centre in mm.

## Connection map

| Pair and section | D+ endpoints | D− endpoints | Opens before → after |
|---|---|---|---:|
| Type C duplicate contacts and D2 | J1.A6/B6, D2.1/6 | J1.A7/B7, D2.3/4 | 6 → 0 |
| Shared PC continuation | D2.6, U2.3, U1.3 | D2.4, U2.7, U1.7 | 4 → 4 |
| LINK | U2.2, U1.2 | U2.8, U1.8 | 2 → 2 |
| ESP | U2.4, R30.2 | U2.6, R31.2 | 2 → 0 |
| ESP processor | R30.1, U30.14 | R31.1, U30.13 | 2 → 0 |
| RP | U1.4, R22.2 | U1.6, R23.2 | 2 → 2 |
| RP processor | R22.1, U20.67 | R23.1, U20.66 | 2 → 2 |

The first two rows are parts of the same two PC nets. Join counts describe connectivity. No host-to-processor USB path is complete.

## Changes and trade-offs

- J1 duplicate D+ contacts use a front loop. D− crosses underneath for 1 mm via two 0.45/0.20 mm ordinary through vias. Both D2 pad pairs are bridged. VBUS_C was locally rerouted around the J1 contacts, retaining the downstream feed. D2 ground has a local via. Review the asymmetric crossover, D2 escape, J1 mechanical clearance and VBUS neck before fabrication.
- R30/R31 to U30 use short front escapes of 2.529/2.624 mm. The resistor-to-U2 traces use front, back and front copper with two 0.60/0.30 mm through vias per conductor. Nearby ground stitches are within 0.86 mm of each of those four vias. The bridge passes beneath the 3V3 trunk. The modeled outer dielectrics both specify 0.1855 mm, Dk 4.74. USB90_F_In1 is the project net class. Confirm the actual fabrication stack and both layers before treating this geometry as 90 Ω.
- ESP_DP / ESP_DM planar lengths are 47.020 / 53.054 mm. About 40.35 mm each runs parallel at 0.20 mm width and 0.15 mm edge gap. The D− exit wraps under U2 to the opposite side. The 6.03 mm difference, separated fanouts and rear transitions remain for electrical review. No tuning meanders added. Keep these routes provisional until the shared PC and LINK escapes are proven.
- The DC power tree, crystal, QSPI and existing CC routes were not rerouted. Ground changes are local. Total via count increased from 603 to 616.

## Verification

KiCad 10.0.8 zone refill, save and recheck. Open joins 71 → 61, comprising ten USB and 51 other opens. Zero parity issues. Same 131 findings by type, severity and item IDs, including four J1 hole clearances, a footprint mismatch and 126 silkscreen findings. Placement, pad data, layer stack, outline, zone boundaries, rules and schematics compared unchanged. Only the six listed USB nets plus GND and VBUS_C changed. No locked copper changes, special vias, inner non-ground tracks or detected drill overlaps with pasted pads.

usb_geometry.py samples trace centrelines at intervals up to 0.02 mm, testing parallel overlap on the same layer within 0.005 mm of nominal spacing. It also checks adjacent saved GND fill. All detected gaps lie within 0.8 mm of a USB via. ESP_DP / ESP_DM have approximately 2.90 / 2.59 mm of centreline outside fill, PC_DP / PC_DM 0.93 / 2.63 mm. Review the clearances around those vias. The test omits pad, barrel and trace-edge fields. It does not prove impedance, eye quality or return-current continuity. The PC numbers include branches and cannot be interpreted as end-to-end skew.

## Next action

Plan the shared PC pair and LINK together on a copy. The DM pins face each other across the muxes and the DP pins face outwards. A straight connection of the nearest pads alone leaves no assurance of usable DP access. Evaluate the incoming D2 path across the 3V3 feed and the U2 escape before committing either pair. Preserve CC2 and local supply returns. Then address the U1 to RP path. The RP resistor pads facing the processor are currently on the far side of the footprints, and the approach competes with the 3V3 feed and bus escapes. Compare a local resistor reorientation against retaining the existing placement before forcing a detour. No further whole-board autorouting is needed for this review.

### Reproduce from the hardware repository root

Requires the existing r6.py, KiCad 10 Python bindings and CLI with matching libraries. The checker writes an isolated copy. The geometry script reads the saved board. Fresh track IDs may change generated PCB hashes.

```sh
r=amiga/integrated-a500-r6
t=$r/tools/r6-checks
b=$r/trials/qspi-01/candidate
a=$r/trials/usb-local-01/candidate
/usr/bin/python3 "$t/check_usb_local.py" "$b" --out /tmp/r6-usb-local
/usr/bin/python3 "$t/usb_geometry.py" "$a"/*.kicad_pcb
```
