# R6 USB mux 01 — inter-mux review

Built from the pushed usb-local-01 project. Open candidate/integrated-a500-r5.kicad_pro (inherited name). Keep this provisional copy separate from the authoritative PCB. No placement change.

![U2 and U1 copper at matching scales](mux.png)

## What is now connected

| Net | Pins | New planar length | Nominal parallel portion |
|---|---|---:|---:|
| LINK D+ | U2.2 to U1.2 | 15.50 mm | 4.62 mm |
| LINK D− | U2.8 to U1.8 | 9.04 mm | 4.62 mm |
| PC D+ | U2.3 to U1.3 | 15.24 mm | 7.27 mm |
| PC D− | U2.7 to U1.7 | 11.75 mm | 7.24 mm |

The PC nets still have disconnected sections at D2. The full net totals in usb_mux-check.json include the previous J1/D2 copper. geometry.json isolates the inter-mux tracks by starting X greater than 25 mm, specific to this checkpoint. No complete host-to-processor path exists yet.

Both D− pins face inwards on each pair. The D+ pins face outwards. Four tracks use the rear through the centre, each with two 0.45 mm diameter, 0.20 mm drill through vias. They are smaller than the USB class preferred 0.60/0.30 mm vias. Both pairs use 0.20 mm traces and 0.15 mm nominal edge spacing on the parallel portions. Substantial uncoupled fanouts remain. The planar differences are about 6.46 mm on LINK and 3.49 mm on PC. Review timing, coupling, via geometry and actual impedance before acceptance.

The sampling check tests centrelines at intervals up to 0.02 mm against adjacent ground fill. All detected gaps are within 0.8 mm of a mux USB via. This does not establish return-current continuity or 90 Ω performance. Some ground stitches are up to 1.68 mm from the nearest corresponding transition.

## Other copper and checks

Local changes include GND, 3V3, AMIGA_D12, BUS_DISABLE, HI_ACTIVE, FLASH_RP, FLASH_ESP and RP_BOOT_PULL. The changes shorten the previous boot pull route and consolidate a section of the 3V3 feed at C125. Total vias 616 → 626. No changes to the earlier ESP pair, J1/D2 tracks, crystal, QSPI or core regulator nets. Review changed control paths with the remaining bus escapes.

KiCad 10.0.8 refill, save and recheck showed 61 → 57 joins. The four named nets each lost one open. Same 131 findings matched by severity, type and affected IDs, zero schematic parity issues. No locked copper edits, placement changes, inner signal tracks, special vias or detected via drill intersections with pasted pads. Board edges, rules, stackup, zone outlines, pad data and schematics compared unchanged. Existing J1 hole clearances, footprint mismatch and silk findings remain.

The DC screen uses the earlier rail model with an extra illustrative 5 mA drawn at each mux, 660 mA total for the mixed case. At 1 mΩ per via, positive-rail loss at U1.10 changed from 5.15 to 4.73 mV and U2.10 from 5.21 to 4.79 mV. Other screened mixed-case drops stayed unchanged to three decimal places. No transient or ground-return validation.

## Next action and tested access

Six USB joins and 51 other joins remain. Start with D2 to U2, then U1 to R22/R23 and the two resistors to U20. R22/R23 have not moved. Review their orientation before routing around the regulator and bus crossings.

A disposable trial tested two local entrances together. Its only extra native DRC findings were the four deliberately open ends in probe-ends.json. The saved candidate excludes all probe changes.

- Incoming PC at X 30.30 mm on B.Cu, D+ Y 72.56 and D− Y 72.91. This reaches U2 through a new D+ via and the existing D− via. The long approach from D2 still needs to cross the supply and control routing west of the muxes. Check the extra D+ transition when selecting that approach.
- Outgoing RP at X 49.50 mm on F.Cu, D− Y 72.15 and D+ Y 72.50. This requires local changes to FLASH_RP, RP_BOOT_PULL, GND and 3V3. AMIGA_D15 and HI_ACTIVE constrain continuation. Neither test proves a complete route.

access-test.diff records the exact experimental generator changes relative to usb_mux.py. Use it only on a scratch copy of the generator against the original usb-local-01 input. It produces deliberately incomplete copper. Do not apply it to the candidate PCB.

### Reproduce from the hardware repository root

Requires the existing r6.py, KiCad 10 Python bindings, CLI and matching libraries, and NumPy for the DC comparison. The checker writes an isolated project. The other commands read the saved boards. Generated item UUIDs may differ.

```sh
r=amiga/integrated-a500-r6
t=$r/tools/r6-checks
b=$r/trials/usb-local-01/candidate
a=$r/trials/usb-mux-01/candidate
/usr/bin/python3 "$t/check_usb_mux.py" "$b" --out /tmp/r6-usb-mux
/usr/bin/python3 "$t/mux_geometry.py" "$a"/*.kicad_pcb
/usr/bin/python3 "$t/mux_dc.py" "$b"/*.kicad_pcb "$a"/*.kicad_pcb
```
