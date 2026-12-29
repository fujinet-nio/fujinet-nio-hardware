# R6 · Option C · two firmware buttons

Extract at the hardware repository root. Open candidate/integrated-a500-r6.kicad_pro in KiCad 10. The symbol table uses the repository libraries. This review copy leaves development and earlier trials intact. Rebase the library path if promoting. R6-buttons-C-grouped.png shows the new routes.

Left to right from the component side, the order is **RP RESET (SW1), ESP RESET (SW3), A (SW2), B (SW4)**. SW2 and SW3 exchanged positions. All mounting holes stay fixed. Relative to the first Option C trial, A gains 13 mm and one via, while ESP_EN loses approximately 13 mm. The schematic is identical to that trial.

Keep all four switches fitted. SW1 still resets the RP and SW3 still resets the ESP. SW2 now grounds BTN_A_N (U30 GPIO6), SW4 grounds BTN_B_N (U30 GPIO7). The independent momentary BOOTSEL and GPIO0 overrides are gone. No additional parts or firmware changes are included.

## Programming and recovery

Use **one** J2 shunt. Disconnect the Amiga and USB before moving it. For standalone flash tests use a USB data source that advertises at least 1.5 A as required by R6.

| J2 | Expected cold-start behaviour |
|---|---|
| 1–2 RUN | RP and ESP communicate internally. PC USB data isolated. |
| 3–4 FLASH_RP | USB to RP. Q1 holds ESP in reset. Q3 pulls RP flash select low through R13 for BOOTSEL. |
| 5–6 FLASH_ESP | USB to ESP. Q2 holds RP in reset. Q4 pulls GPIO0 low for ROM download. |

J20 RP SWD (3V3 reference only) and J31 ESP 3.3 V UART, EN and BOOT remain available. The netlist confirms these paths. It cannot establish cold-start timing or successful programming.

Bench gate before relying on J2 alone on future builds. For each flash mode cold plug, check the intended ROM enumerates and the other processor stays in reset, flash and verify a known image. Check reset while selected. Remove power, restore RUN and confirm both images start and the internal link works. Repeat with A and B held. Verify J20 and J31 recovery access independently.

## Firmware and bench checks

Reserve ESP GPIO6/7 as active-low inputs with internal pull-ups. Initialise before reading. Sample held A early in application startup after 20–30 ms stable. Debounce both edges. B can request a coordinated restart if both firmwares support it. A hung ESP cannot process a button request.

Check idle levels and log false events during Wi-Fi transmission, SD traffic and power cycling. The longer B route uses a weak internal bias. Consider external pull-ups if measurements show inadequate margin. Check for interference with nearby signals. Confirm enclosure legends and assembly switch part mapping before release.

## Evidence

KiCad 10.0.8 refill.json and saved.json show zero reported violations, opens or parity differences under existing project rules. erc.json retains 31 baseline findings. changes.json records board hashes, the four changed pins, 212 unchanged placements and 5,705 unchanged tracks/vias outside the affected nets. New drill edges clear baseline pad bounding boxes by at least 0.25 mm. No physical or firmware tests performed.

From this directory with the original ER17 development board and KiCad Python bindings installed, reproduce the comparison using

```sh
kicad-cli sch export netlist --format kicadxml -o /tmp/r6-before.xml ../../development/integrated-a500-r6.kicad_sch
kicad-cli sch export netlist --format kicadxml -o /tmp/r6-after.xml candidate/integrated-a500-r6.kicad_sch
python3 verify.py /tmp/r6-before.xml /tmp/r6-after.xml
kicad-cli pcb drc --refill-zones --schematic-parity --format json -o /tmp/r6-buttons-drc.json candidate/integrated-a500-r6.kicad_pcb
```
