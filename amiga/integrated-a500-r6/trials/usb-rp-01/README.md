# R6 USB from U1 to U20

This review candidate builds on usb-pc-01. Open candidate/integrated-a500-r5.kicad_pro (inherited filename). No changes to the authoritative PCB.

![RP2350 USB routing with the rear sections dashed](rp.png)

## Placement and routing decision

R22 and R23 were facing away from U20 with the opposite pin order. Both were unlocked and ungrouped. Turning each 180° and moving their centres from (54,73) and (56,73) to (57,73) and (54.82,73) mm puts the processor pads on the north side in matching order. No other footprints moved. The U1 side stays on the front. The processor side uses a short rear crossing under D15 and the 3V3 feed. Two local ground vias accompany the transitions.

| Planar copper | D+ via R22 | D− via R23 |
|---|---:|---:|
| U1 to resistor | 10.190 mm | 12.281 mm |
| Resistor to U20 | 8.833 mm | 8.808 mm |
| Total excluding resistor and barrels | 19.023 mm | 21.089 mm |

The processor-side difference is 0.025 mm, while the full branch differs by 2.066 mm. Each leg uses two 0.45/0.20 mm through vias. Only about 4.27 mm of the mux side and 6.06 mm of the processor side run parallel at nominal spacing (0.20 mm width, 0.15 mm edge gap). Review the uncoupled sections and proximity to the regulator. Do not infer impedance or USB performance from trace length.

## Verification

KiCad 10.0.8 refill, save and recheck closed exactly the four RP USB joins. 55 → 51 open joins with no USB opens and zero schematic parity findings. No new DRC findings. Three reference overlaps among R22, R23 and L20 disappeared. 128 findings remain, including four hole clearances, one footprint mismatch and 123 silk findings. Total vias 636 → 647. No locked copper changes, inner signal tracks, special vias or detected via drill intersections with pasted pads.

The initial ground check found short gaps by the existing PC via and core power vias. Small bends moved the pair clear. Final centreline samples at ≤0.02 mm intervals found no adjacent ground fill gaps farther than 0.8 mm from the new USB vias. Local gaps remain at transitions. Nearest ground vias are within 0.98 mm. The previous eight USB and six QSPI nets retain identical sample counts inside and outside adjacent ground at centre and edges. These checks cannot establish return current continuity.

The R24 feed was rerouted with 0.30 mm copper. The 35 µm DC model gives a 0.002 mV increase at R24.1 with a hypothetical 10 mA load for either 1 or 2 mΩ vias. This does not assess switching noise. Other edits cover ground, D15, IRQ_REQ, BUS_READY, HI_ACTIVE, RP_BOOT_PULL, FLASH_RP, RX_HI_N and Z_CFGIN_N. See usb_rp-check.json for changes and remaining joins.

## Handover

Start the next review from this copy. Prioritise remaining host and RP bus escapes, checking changed D15 and control paths together. Preserve the existing crystal, regulator and flash copper. Full USB path review in each mux state, power integrity, fabrication checks and physical testing remain outstanding.

From the hardware repository root with the existing r6.py, qspi.py, KiCad 10 libraries, Python bindings and NumPy, reproduce with the following commands. Regenerated item UUIDs can differ.

```sh
r=amiga/integrated-a500-r6
t=$r/tools/r6-checks
b=$r/trials/usb-pc-01/candidate
a=$r/trials/usb-rp-01/candidate
/usr/bin/python3 "$t/check_usb_rp.py" "$b" --out /tmp/r6-usb-rp
/usr/bin/python3 "$t/rp_geometry.py" "$a"/*.kicad_pcb "$b"/*.kicad_pcb
/usr/bin/python3 "$t/rp_prior.py" "$b"/*.kicad_pcb "$a"/*.kicad_pcb
/usr/bin/python3 "$t/rp_dc.py" "$b"/*.kicad_pcb "$a"/*.kicad_pcb
```
