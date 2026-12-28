# ER 12 · ESP32-S3, storage and service access

[ER11 remains the working project](../er-11/candidate/integrated-a500-r5.kicad_pro) · [Pads and path measurements](esp.json) · [Proposed changes only](sd-monitor.diff) · [Findings](../../FINDINGS.md)

![Antenna, clock and SD data](R6-ER12.png)

## Recommendation

Keep the placement. Use 10 kΩ SD pulls in the next coordinated candidate. I tested R37 = CAT16-1002F4LF (same value and footprint as R64) and R41 = 10 kΩ 0603 in both schematic and PCB. This also corrects the out-of-date host supervisor note identified in ER13. No geometry changed. The separate test copy reproduced every DRC and ERC entry, with zero opens and parity errors. The diff is evidence only. Do not apply it in place to ER11. Check the array land pattern against the actual part at ER15.

R37 pulls CMD, DAT0, DAT2 and DAT3 high. R41 covers DAT1. [Espressif's SPI requirements](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/sd_pullup_requirements.html) specify 10 kΩ on all five. At a hypothetical 20 pF, the passive RC time constant falls from 940 to 200 ns. A line held low draws about 330 µA instead of 70 µA at 3.3 V. This models idle recovery only. Clock is driven through 33 Ω with no pull-up. GPIO12 to R36 measures 2.19 mm and R36 to card 32.64 mm. Card-side clock has 0.249 mm flagged by ER14. MISO and CS paths measure 23.78 and 35.67 mm. MOSI has 35.54 mm total including branches. The endpoint walker could not resolve MOSI or the J31 UART paths. KiCad connectivity passes. Test cold boot with absent and inserted cards, multiple makes, slow initialisation and read/write verification at the target SPI clock. Test with radio traffic.

## Firmware contract to check against a pinned build

| Function | ESP GPIO or header | Required behaviour |
|---|---|---|
| SPI SD | 9 MISO, 10 CS, 11 MOSI, 12 SCLK | CS high until selected. J30 switch pads 9/10 are NC. Probe the card in software. |
| USB | 19 D−, 20 D+, 21 status | R34/R35 derive about 3.0 V on IO21 from 3V3 even in RUN. It cannot sense a PC or distinguish the selected mode. |
| Boot and reset | 0 pulled high, 45 and 46 pulled low, 3 floating | Check eFuse/JTAG policy. Leave 35–37 reserved for octal PSRAM. R11/C10 give a nominal 10 ms EN time constant. SW3 reset, SW4 boot. |
| LEDs | 4 NET, 5 DISK, active high | PWR follows 3V3. Fit either D13x or a passive LED on J13x per channel. Keep the 1 kΩ resistors. Pin 1 anode, 2 ground. |
| UART J31 | 1 GND, 2 TX GPIO43, 3 RX GPIO44, 4 EN, 5 BOOT | 3.3 V signalling. Cross TX/RX. Leave reset/boot free or use open-drain control. Avoid powering through IO. |
| RP SWD J20 | 1 reference, 2 SWDIO, 3 GND, 4 SWCLK, 5 RUN | Reference only. Verify probe and switch clearance with J31 and the case. |

With both supplies disconnected, fit exactly one J2 shunt. RUN 1–2 connects the processors and isolates PC data. RP 3–4 holds ESP in reset and asserts RP boot. ESP 5–6 holds RP in reset and pulls GPIO0 low with GPIO46 low. Remove power to return to RUN. Use a data host meeting [ER11 power qualification](../er-11/README.md). No firmware revision was validated. Test real boot, USB roles, recovery and reconnect in all modes.

## Mechanical limits

U30's antenna outline spans x −11.75 to −5.75 mm, y 21 to 39 mm. The board starts at x −6 mm, leaving a 0.25 mm overlap with substrate. The copper exclusion covers x −26.75 to −5.75 and y 6 to 54, on all four copper layers. Tracks, vias, pads and pours are prohibited. Footprints are allowed. No native keepout violation appeared. This checks the stored footprint, which also has a library discrepancy. Verify the physical feed boundary, antenna overhang and 15 mm housing clearance target against a real module, enclosure, fasteners and LED harness. Check Wi-Fi in the assembled case. Confirm card travel, finger clearance and removal along the left edge at J30 (y 60.5). No case model was tested.

[Module pinout, straps and PSRAM notes](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) · [Espressif layout guidance](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html)
