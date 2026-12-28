# ER 05 · RP2350B regulator

**Retain the [ER 04 candidate](../er-04/candidate/) unchanged.** This is an inspection record. No new board, routing run or production transfer. The local switching circuit survived the routing passes. The shared core supply and switching noise still need validation.

![Regulator and rear-layer address crossings](R6-ER05.png)

Both views look down from the component side. Gold shows LX, blue the core output and feedback, green ground, pink 3V3 and lilac the filtered analogue supply. The dashed rectangle is the body, not the pad boundary.

## Assembly check before release

Fit L20 (Abracon AOTA-B201610S3R3-101-T, 3.3 µH) with the **dot towards C25 pad 1, on the right-hand DVDD end in this drawing**. Check the assembly preview and first fitted part. Do not assume that the dot means R6 pad 1. Recheck any substitute against the regulator requirements and its own winding convention.

[Raspberry Pi, Hardware design with RP2350, §2.1 and Figure 4](https://datasheets.raspberrypi.com/rp2350/hardware-design-with-rp2350.pdf#page=7) identifies winding orientation as significant. Its dotted output is numbered 1. R6 uses 2 for that same electrical end and 1 for LX. The R6 fabrication mark at (55.70, 68.10) mm and silk mark at (56.40, 67.95) mm both indicate the output. The drawing checks design intent only. Check the actual part and placement rotation separately.

## Local paths

All eight are front copper with zero layer changes. Each measured path matches Host 01 and Host 10. C24 and C25 return directly to PGND without relying on an inner plane. Both also have 0.605 mm ground spurs to local vias. C23, C24 and C25 are nominally 4.7 µF each. R24 is 33 Ω.

| Function | Endpoints | Length mm | Minimum width mm |
|---|---|---:|---:|
| Input | U20.64 – C24.1 | 1.208 | 0.23 |
| Input return | U20.62 – C24.2 | 1.208 | 0.23 |
| Output return | U20.62 – C25.2 | 2.148 | 0.23 |
| Switch | U20.63 – L20.1 | 4.040 | 0.23 |
| Output | L20.2 – C25.1 | 1.727 | 0.44 |
| Feedback | U20.65 – C25.1 | 2.384 | 0.15 |
| Analogue supply | U20.61 – C23.1 | 2.775 | 0.18 |
| Filter | R24.2 – C23.1 | 0.900 | 0.20 |

The thin feedback trace senses voltage. It does not carry the core load. Near the output vias, sampled lengths without adjacent ground fill were approximately 0.29 mm on the output and 0.32 mm on feedback. These samples do not measure loop inductance.

## What remains open

- Rear address lines A19, A21, A22 and A23 pass under the inductor body for approximately 0.96, 2.18, 1.46 and 1.96 mm respectively. They appeared after Host 01 and were already present at Host 10. Both inner ground fills cover all sampled points there. Magnetic coupling remains unquantified. Check address integrity against switching activity during bench testing.
- Two output vias at x = 56.12 mm, y = 67.00 and 67.55 mm share a single 0.32 mm rear trunk. Counting these as two independent supply routes would overstate the available copper.
- **ER 06 priority** — trace the shared 3V3 and DVDD feeds, assess voltage drop with explicit load and copper assumptions, and inspect C37/C39/C38 at the three core pins. From L20.2 the measured routes to U20.10, .32 and .51 are 14.376, 16.905 and 10.767 mm with 2, 4 and 2 transitions respectively. Minimum widths are 0.21, 0.20 and 0.20 mm. These figures alone cannot establish voltage margin.
- Before connecting a prototype to the A500, use an isolated-from-host, current-limited bench setup and check startup, ripple and load steps at C24, C25 and the core decouplers. Electrical release remains open.

## Reproduce from the hardware repository root

Use KiCad 10 Python bindings with the stored fills. The audit is specific to these placements and two explicit track tees. It measures shortest track-centre paths between endpoints, excluding via barrel length, pad spreading and parallel current flow. Midpoint sampling uses intervals up to 25 µm along paths and 5 µm for rear tracks under L20. It does not simulate fields or prove continuous plane coverage across the full track width.

```bash
r=amiga/integrated-a500-r6
t="$r/tools/r6-checks"
work=$(mktemp -d)
/usr/bin/python3 "$t/er05.py" "$r"/trials/{host-01,host-10,er-04}/candidate/*.kicad_pcb > "$work/regulator.json"
diff -u "$r/trials/er-05/regulator.json" "$work/regulator.json"
cp -R "$r/trials/er-04/candidate" "$work/"
kicad-cli pcb drc --refill-zones --schematic-parity --format json -o "$work/drc.json" "$work"/candidate/*.kicad_pcb
```

[Verification](verification.json) records the candidate hash and KiCad results. Zero opens and zero parity findings. The same 128 findings by category remain, including four J1 hole clearances, 123 silkscreen findings and a U30 library mismatch. Seven host reports reproduced byte for byte. This is not fabrication approval.
