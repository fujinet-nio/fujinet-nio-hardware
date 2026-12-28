# ER 09 · QSPI and RP2350 support

**Keep the flash routes.** Input is the [ER 07 project](../er-07/candidate/integrated-a500-r5.kicad_pro). ER 08 changed no copper. The board hash and exact segments are in [flash.json](flash.json). The same measurements were reproduced on ER 10.

![U20 and U21 routes](R6-ER09.png)

| U20 → U21 | Track mm | Vias | Outside adjacent ground mm | Outside beyond 0.8 mm from own vias |
|---|---:|---:|---:|---:|
| 71 → 6 clock | 17.337 | 0 | 0 | 0 |
| 72 → 5 SD0 | 14.609 | 0 | 0.436 | 0.436 |
| 74 → 2 SD1 | 11.060 | 2 | 2.813 | 0.600 |
| 73 → 3 SD2 | 10.414 | 2 | 3.133 | 0.673 |
| 70 → 7 SD3 | 22.625 | 2 | 3.778 | 1.643 |
| 75 → 1 CS | 10.216 | 2 | 2.632 | 0.500 |

The original Kelvin result with two transitions on every signal is obsolete. The clock stays over ground, and shortening SD3 alone would disturb its escape around the flash. SD3 has the most cumulative missing reference outside via regions. Its longest individual uncovered interval is 0.570 mm. SD2 has the longest individual interval at 0.975 mm. These are review flags, not timing limits. Nearest-via searches exclude plated component holes including the processor exposed pad.

## Decoupling and recovery

C20 is the nominal flash capacitor but its explicit 3V3 track route to U21.8 is 49.12 mm. **C87 is the nearby 100 nF capacitor** on that same rail. Its direct front path to U21.8 measures 3.439 mm. C87.2 and U21.4 reach ground vias in 0.837 and 0.916 mm. Preserve C87 during later changes and assembly. It can serve more than one load. The distance is no guarantee of transient performance.

R20 pulls CS high through 10 kΩ. R13 isolates the BOOTSEL pull-down by 1 kΩ, consistent with [Raspberry Pi hardware guidance, §3](https://datasheets.raspberrypi.com/rp2350/hardware-design-with-rp2350.pdf). The branches from U21.1 to R20 and R13 are 2.100 and 4.601 mm and share copper. SW2 and Q3 assert BOOTSEL. SW1, Q2 and Q5 can pull RUN down with R10 as pull-up. J20 exposes SWD, RUN, ground and the 3V3 reference. Do not power the board from the debug reference. Crystal and regulator reviews remain in ER 08 and ER 05–07.

## Prototype gate

With the A500 disconnected, test normal cold boot, SW2 plus reset and the RP programming shunt. From SRAM repeatedly read a known flash image and compare the bytes in single and quad modes at the intended clock, then under concurrent traffic. Check the rail at C87. If errors occur, reduce the clock and isolate SD3/SD2, chip select, supply noise and sampling delay before editing copper. No measured setup/hold margin is claimed.

## Measurement

Run the shared extraction in [the roadmap](../../ELECTRICAL-REVIEW.md). Lengths are shortest explicit planar track-centre paths, excluding package and barrel lengths. Missing reference is sampled at ≤25 µm under the trace on In1 for front and In2 for rear copper. The 0.8 mm filter is a diagnostic to separate via clearances from other gaps. It is not an acceptance rule.
