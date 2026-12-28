# ER 08 · RP2350B 12 MHz crystal

**Keep the [ER 07 candidate](../er-07/candidate/integrated-a500-r5.kicad_pro) as the working board.** This inspection adds no CAD changes. The remaining concern is coupling from the debug clock during programming and debugging. Check it on a prototype. Fabrication remains on hold.

![Crystal and adjacent debug clock](R6-ER08.png)

## Circuit and placement

The [RP2350 hardware guide, §4 and Figure 10](https://datasheets.raspberrypi.com/rp2350/hardware-design-with-rp2350.pdf#page=14) recommends the [Abracon ABM8-272-T3](https://abracon.com/datasheets/ABM8-272-T3.pdf) with two 15 pF capacitors and 1 kΩ series damping for 3.3 V I/O. R6 uses these values with C0G capacitors. Preserve this part number when sourcing. The two capacitors contribute 7.5 pF in series. Reaching the specified 10 pF load requires about 2.5 pF effective stray capacitance. Raspberry Pi assumes 3 pF in its example. Actual pin and PCB capacitance on R6 is unknown. No retuning is justified by these dimensions alone.

| Front copper | Length |
|---|---:|
| U20.30 XIN to Y20.1 | 6.751 mm |
| Y20.1 to C21.1 | 1.875 mm |
| U20.31 XOUT to R21.2 | 8.932 mm |
| R21.1 to C22.1 | 2.962 mm |
| C22.1 to Y20.3 | 2.375 mm |

Each signal path is unbranched with zero vias. The XOUT copper totals 14.268 mm across the two nets, excluding the resistor body. R21 is at the far end of the first 8.932 mm. Keep that length in mind if startup tests fail. No evidence yet warrants moving it. C21.2 and C22.2 have 0.850 and 1.084 mm tracks to ground vias. Y20.2 and Y20.4 have separate 1.485 and 1.100 mm ground paths. All four via centres intersect both inner fills. The Y20.2 via sits under the body between pads. The board requests tenting on both sides. Check actual mask artwork and factory capability before release.

## Debug clock and address bus

The 0.125 mm wide SWCLK segment at y = 45.800 mm has 0.1375 mm to the edge of Y20.3 and 0.1355 mm to the A21 via on the opposite side. With the 0.125 mm project minimum, a simple northward shift could gain at most 0.0105 mm before consuming the A21 margin. That would still leave only 0.148 mm to the crystal. Avoid moving A21 or trading away clearance for this gain. A different topology was not trialled.

The closest unrelated front copper to XIN is the 3V3 rail at approximately 0.135 mm. XIN and XOUT run parallel over 2.78 mm at 0.38 mm centre spacing (0.20 mm edge gap). Keep these features in the parasitic and interference review. Rear-layer address, data and RX_LO_N traces project beneath the oscillator copper. Both inner ground layers cover all sampled crossings, signal centrelines and all 20,000 samples over the nominal rotated 2.5 × 3.2 mm body. These tests do not quantify coupling, oscillator drive or startup margin.

## Prototype checks

1. Before connecting an A500, repeat power-up and reset on a current-limited bench supply. Log crystal-ready time with an independent timebase and capture failures before switching to a crystal-derived clock.
2. Repeat with the debug probe disconnected, attached but idle, then generating SWD traffic at the intended programming rate. Compare startup and clock stability under bus activity once host-safe operation is established.
3. Measure a buffered crystal-derived clock against an independent reference where available. Avoid loading XIN or XOUT with an ordinary passive probe. Check across intended supply and temperature conditions before changing load capacitors or R21.

## Evidence and reproduction

[Geometry](crystal.json) compares Host 01, ER 04 and ER 07 in that order. The component values, signal polylines, width sets, sampled centreline coverage and measured ground returns match. [KiCad 10.0.8 refill and parity](verification.json) on a temporary copy reproduced zero opens, zero parity errors and the same 128 DRC identities as ER 07. Four J1 hole clearances, 123 silkscreen findings and one library mismatch remain.

Distances use pad centres and track endpoints. Local copper proximity uses KiCad outer polygons with 1 µm approximation and vertex-to-edge distances. The audit samples at intervals up to 25 µm on track centrelines. Rear overlap counts samples within half the rear track width of projected oscillator pad or track copper. Body sampling uses a 20 µm grid. These are stored-fill diagnostics, not a field solution. The native refill check is separate.

From the hardware repository root with KiCad 10 Python bindings and CLI:

```bash
set -e
r=amiga/integrated-a500-r6
w=$(mktemp -d)
/usr/bin/python3 "$r/tools/r6-checks/er08.py" "$r"/trials/{host-01,er-04,er-07}/candidate/*.kicad_pcb > "$w/crystal.json"
diff -u "$r/trials/er-08/crystal.json" "$w/crystal.json"
cp -R "$r/trials/er-07/candidate" "$w/"
kicad-cli pcb drc --refill-zones --schematic-parity --format json -o "$w/drc.json" "$w"/candidate/*.kicad_pcb
```

**ER 09** — inspect U20 to U21 QSPI clock, chip select and four data paths, including layer changes, ground return continuity and local flash supply decoupling. Use ER 07 as input.
