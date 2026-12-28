# ER 06 · Positive supply distribution and DC voltage drop

**Keep [ER 04](../er-04/candidate/) unchanged.** These results do not justify ripping up either supply for DC resistance alone. Investigate the ground returns at C37 and C38 next. No electrical or fabrication release.

![DC drop on both supply networks](R6-ER06.png)

## Reading the estimates

The figures are positive copper losses from the respective inductor output pad, relative to an ideal source at that pad. Each rail is solved independently. Do not add the two figures across the switching regulator. These are illustrative loads, not measured consumption, maximum ratings or a complete budget.

| From | To | 20 °C drop | 60 °C sensitivity |
|---|---|---:|---:|
| L1.2 | U30.2 ESP32 | 24.24 mV | 28.05 mV |
| L1.2 | J30.4 microSD | 20.93 mV | 24.22 mV |
| L1.2 | U20.64 regulator input | 20.24 mV | 23.42 mV |
| L1.2 | U46.20 buffer | 23.95 mV | 27.72 mV |
| L20.2 | U20.10 | 2.20 mV | 2.55 mV |
| L20.2 | U20.32 | 3.54 mV | 4.09 mV |
| L20.2 | U20.51 | 2.61 mV | 3.02 mV |

- **3V3** — 660 mA total. ESP 350 mA, SD 100 mA, U20.64 100 mA, 50 mA split evenly across the other eleven U20 3V3 pads and 10 mA each at U40–43, U46 and U47. All other sinks set to zero. The ESP case approximates the 355 mA transmit example in [Espressif's module datasheet, active RF current table](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf). Treating that burst as steady tests resistance only. ESP alone drops 17.24 mV at its pad and 6.60 mV at U20.64, illustrating how much copper the two feeds share.
- **Core** — 150 mA split equally across three pins. The feedback pad U20.65 is only 0.175 mV below L20.2. Pin 32 is therefore about 3.36 mV below feedback. Concentrating the full 150 mA at pin 32 raises its source-relative loss to 6.09 mV. This is a sensitivity test. Actual internal current sharing is unknown.
- **Shared trunk** — the straight 3.33 mm rear section between y = 67.00 and 63.67 at x = 56.12 has an ideal strip resistance of 5.13 mΩ at 0.32 mm width and 35 µm thickness. Even if it carries all 150 mA, doubling its width would save only about 0.38 mV at 20 °C. This estimate excludes via pads and spreading. It is already represented in the network totals.

## Local decoupling and follow-up

| Core pin | Part | Front positive path | Explicit front ground track to via |
|---|---|---:|---:|
| 10 | C37 100 nF | 1.825 mm | 7.117 mm |
| 32 | C39 4.7 µF | 2.822 mm | 2.235 mm |
| 51 | C38 100 nF | 2.408 mm | 5.101 mm |

All three positive paths stay on the front face. Ground lengths follow connected track endpoints to the first reachable via by shortest length. Both stored ground fills cover each selected via centre. The graph can miss connections through pad area or copper overlap. No ground via centre lies within 4 mm of either C37.2 or C38.2. These distances are a reason to investigate high-frequency loop geometry, not a measured inductance.

**ER 07** — inspect ground pads, shared returns and nearby obstacles. Try conventional ground vias closer to C37 and C38 on a disposable copy, outside pasted pads. Verify plane connection, antipads, clearance, parity, open joins and unaffected routes before accepting any edit. Keep the existing candidate if the trade is poor.

## Method and limits

The solver rasterises KiCad pad and track polygons on both outer faces and joins neighbouring cells with sheet conductance. Plated holes tie the faces through ring contacts and cylindrical copper walls. Assumptions are 35 µm copper per board stackup, 20 µm assumed plating, 1.6 mm barrel, 0.01724 Ω mm²/m copper at 20 °C. The 60 °C column scales resistance by 1 + 0.00393 × 40. No self-heating calculation. Sources contact a 60 µm radius region at pad centre. Sinks distribute current over equivalent regions. Open headers have no external straps.

For combined cases the largest pad change from 25 to 15 µm grid spacing was 0.216 mV or less on 3V3 and 0.077 mV or less on core. This is a numerical sensitivity check, not a physical accuracy bound. A 9 mm × 0.30 mm test strip reproduced 14.777 mΩ at both resolutions. Reciprocity and superposition checks passed.

Excluded are ground loss, input and regulator limits, other rails including 3V3_BUS and AON, connector resistance, inductor DCR, fabrication tolerances, transients and capacitor impedance. Before host use check startup and simultaneous radio, SD and processor activity under current-limited bench power. Probe at local capacitors with short ground springs and compare with the regulator output.

## Reproduce from the hardware repo root

Use KiCad 10 Python bindings for extraction. The solver uses Python, NumPy, SciPy and Matplotlib. Run without Python optimisation so assertions remain enabled. The diagram annotations are specific to this checkpoint. The numeric reports include the PCB SHA-256.

```bash
set -e
r=amiga/integrated-a500-r6
t="$r/tools/r6-checks"
w=$(mktemp -d)
/usr/bin/python3 "$t/er06_extract.py" "$r"/trials/er-04/candidate/*.kicad_pcb > "$w/rails.json"
OPENBLAS_NUM_THREADS=1 python3 "$t/er06.py" "$w/rails.json" "$w"
python3 "$t/er06_test.py" "$w"
python3 "$t/er06_plot.py" "$w"
python3 -c 'import json,sys;print(json.dumps(json.load(open(sys.argv[1]))["returns"],indent=2))' "$w/rails.json"
```

See [3V3](3V3.json), [core](RP_DVDD.json) and [ground paths](returns.json). The board hash matches ER 05. Its native checks still apply to that identical board. No new DRC run or CAD edit was required for this analysis.
