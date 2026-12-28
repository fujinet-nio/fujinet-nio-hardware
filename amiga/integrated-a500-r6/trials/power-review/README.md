# R6 · Supervisor and supply review

**Engineering trial only. Do not order, assemble or connect to an Amiga.** The [ER11 baseline](../er-11/candidate/integrated-a500-r5.kicad_pro) is unchanged. [Open the trial](candidate/integrated-a500-r5.kicad_pro) for comparison. [Register](../../FINDINGS.md) · [Value changes](changes.json) · [Full diff](values.diff) · [Calculations](screen.json) · [DRC](drc.json) · [ERC](erc.json)

![Power trade-offs](R6-power-review.png)

## H01 · Keep procurement blocked

The three supervisors must all have **active-low open-drain** outputs. The proposed part is MIC2790N-04VD6-TR, subject to confirmation. Each schematic and PCB value begins with HOLD. The local symbol is named MIC2790_OD_REVIEW to remove the old H designation. Do not strip the hold, substitute H, or omit all supervisors. Omitting them leaves R116 pulling GUARD_OK_RAW high with bus power present.

- The [Micrel ordering table, page 2](https://download.mikroe.com/documents/datasheets/MIC2790_datasheet.pdf) identifies N as active-low open drain (9NB), L as active-low push-pull (9LB) and H as active-high push-pull (9LC). If that table applies, H has both the wrong polarity and incompatible output drive. The H device could also **assert permission when every monitored supply is faulty** if the logic remains powered.
- [Microchip DS20007151A](https://www.microchip.com/bin/mchp/product-ds.MIC2790.pdf), pages 28–29, describes a June 2026 document conversion. Its ordering key reverses H and N relative to Micrel. Its N example describes open drain but uses DG instead of D6. This cannot establish the supplied silicon. An exact marking, polarity and orderable-code reply is still needed. [Ready-to-send enquiry](manufacturer-question.md). No correspondence has been sent.
- TSOT pin order on the candidate matches the intended /RESET, GND, /MR, CTH, SNS and VDD functions. Pins 3 and 6 are on 3V3_BUS. Pin 1 is common, with 10 kΩ R116. Nominal low-state demand at 3.3 V is at most 0.33 mA from that resistor versus the 1 mA test point. Three 1 µA leakage contributions give 30 mV across nominal R116 before U92 leakage. This DC check assumes the correct output type. It cannot establish behaviour during supply ramps.
- [TI TPS3808G01](https://www.ti.com/lit/ds/symlink/tps3808.pdf) has a different 405 mV threshold and about 20 µs typical response. [TPS3808EG01](https://www.ti.com/lit/ds/symlink/tps3808e.pdf) specifies up to 50 µs at 5% overdrive. The MIC specifies 2.2 µs maximum for its 105% to 95% test. Neither TI device has been qualified for this rail decay. Preserve the fast guard until the timing budget is known.

After written confirmation, verify an isolated sample off-board at 3.3 V, /MR high, 100 pF CTH. Use a 10 kΩ pull-up, drive SNS first below 0.4 V then above the rising threshold, allow the release delay and observe low then high. While healthy, replace the pull-up with a 10 kΩ pull-down. A released output follows the pull-down, whereas an actively driven high stays high. Never force the output directly. Verify /MR and fault timing. Test every single-rail fault with simulated supplies before any host connection.

## P01 · Static improvement with a source restriction

Trial assumption only: regulated 5 V supply, 4.75–5.15 V at J1 under load, appropriate Type-C current advertisement per ER10. This upper limit is a project trade-off, not a USB specification. Higher-voltage sources including 5.25 V may cause a perfectly healthy trial board to stay off. The lower limit does not prove downstream load margin. Do not claim general USB compatibility.

[TI TPS259630](https://www.ti.com/lit/ds/symlink/tps2596.pdf) sections 7.5–7.6 give rising 1.17–1.22 V and falling 1.08–1.13 V with ±0.1 µA leakage in the specified range. Use Vtrip = Vpin × (1 + R102/R103) ± Ileak × R102. Sweep opposing resistor corners. Both 0603 parts are specified at 0.1% and at most 25 ppm/K absolute temperature coefficient. With a 65 K excursion from 25°C, screen each at ±0.2625%. The ER11 comparison uses the same assumed drift for fairness. Verify actual parts, ageing, solder drift and thermal range at BOM review.

| R102 with R103 = 10 kΩ | Rising trip V | Falling recovery V | Space below 5.5 V at latest trip |
|---|---:|---:|---:|
| 37.4 kΩ original | 5.519–5.811 | 5.094–5.382 | −311 mV |
| 34.8 kΩ | 5.217–5.491 | 4.815–5.087 | 9 mV |
| **34.4 kΩ trial** | **5.170–5.442** | **4.772–5.041** | **58 mV** |
| 34.0 kΩ | 5.124–5.393 | 4.729–4.996 | 107 mV |

34.4 kΩ leaves 20 mV above the proposed source maximum before the earliest trip and 58 mV below the [U9](https://www.ti.com/lit/ds/symlink/lm66100.pdf) and [U4](https://www.ti.com/lit/ds/symlink/tps22917.pdf) operating ceiling before dynamics. Recovery after a fault can require disconnecting the supply even if it has returned to 5 V. No change to the current limit or UVLO.

**Still on hold.** The quoted 1.3 µs response is typical. Even a 0.05 V/µs rise for that interval adds 65 mV at the input. This illustration is not an output waveform prediction. A divider cannot guarantee transient protection. Confirm a bounded source including hot-plug, cable inductance and ringing or design more headroom. Characterise U8 separately using a representative dummy load and capacitance with downstream parts disconnected. Capture both sides of U8. Do not apply an overvoltage test to the populated board. If 5.25 V acceptance is required, reject this trial and revisit protection architecture.

## P02 · Retain the C6 pads, trial 100 µF

[16SVPC100M](https://industrial.panasonic.com/ww/products/pt/OS-CON/models/16SVPC100M) is 100 µF ±20%, 16 V, 24 mΩ at 100 kHz and 2.49 A ripple at the specified 100 kHz condition. Its C6 case matches the existing 6.3 × 5.9 mm envelope. [6SVPC100M](https://industrial.panasonic.com/ww/products/pt/OS-CON/models/6SVPC100M) at C113 is B6, 5 mm diameter. Do not merge the BOM rows. Verify polarity, actual recommended lands, ripple spectrum, height, endurance, availability and price. Preserve [6SVPC220M](https://industrial.panasonic.com/ww/products/pt/OS-CON/models/6SVPC220M) as the baseline comparison.

The remaining nominal 50.6 µF comprises C8, C24, C40, C42 and 39 × 100 nF. Screen those together at 50–120%, the polymer at 80–120% and L1 at 80–120% of 2.2 µH. These are sensitivity assumptions, not guaranteed effective bounds. Use 1/(2π√LC) for the undamped corner. Charging uses 3.296 V in 1.65 ms. Droop assumes 0.5 A for 10 µs from minimum lumped capacitance alone.

| C117 | Effective µF | LC kHz | Nominal charging A | Ideal droop mV |
|---|---:|---:|---:|---:|
| Omitted | 25–61 | 12.57–23.85 | 0.101 | 198 |
| **100 µF** | **105–181** | **7.29–11.69** | **0.301** | **47** |
| 220 µF | 201–325 | 5.44–8.46 | 0.541 | 25 |

[TI Table 9-2](https://www.ti.com/lit/ds/symlink/tps62130.pdf) checks nominal combinations through 200 µF at 2.2 µH. [SLVA463A Table 1](https://www.ti.com/lit/pdf/slva463) reports a stable 7.6 kHz case and an unstable 5.4 kHz case at 2.2 µH. Their 12 V input, ceramic capacitors, 1 A and selected magnetics differ from this board. This supports testing 100 µF first. It establishes no hard boundary for our mixed capacitors.

ER10 measured 6.046 mm positive and 1.697 mm ground copper to the first ground via. With 35 µm copper and the measured widths, the two traces alone add about 12.7 mΩ at room temperature. A hypothetical 0.5 A step entirely in the new branch gives 18.35 mV from those traces and published ESR, ignoring plane, via and ESL effects. Do not add this blindly to lumped droop. At the ER13 low trip estimate of 3.06265 V, ideal time down to an illustrative 3.0 V at 1 A is only 6.6 µs with the trial minimum capacitance versus 12.6 µs originally. This is why the supervisor speed and bulk capacitor must be reviewed together. The actual safe logic floor, current decay and supervisor response to a ramp remain open.

**Close before ordering** with effective part curves, actual load and hold-up requirements, regulator model or manufacturer review including C8, C124, L1, VOS and feedback routing from ER10. Do not rely on this frequency comparison alone. On an isolated prototype measure startup, ripple, load steps, dropout and guard-to-buffer disable time. Verify the bus releases before loss of valid logic under worst load. Keep J60 open during initial testing.

## Reproduction

KiCad 10.0.8 with configured symbol and footprint libraries. Run from the hardware repo root. The new folder must be at the same depth as the supplied review so the project symbol path resolves. Use a fresh name each time. Reports compare against ER14, with assertions enabled.

```bash
set -eu
r=amiga/integrated-a500-r6
t=$r/tools/r6-checks
w=$r/trials/check-power-local
python3 "$t/power_variant.py" "$r/trials/er-11/candidate" "$w"
p=$w/candidate/integrated-a500-r5
kicad-cli pcb drc --refill-zones --schematic-parity --format json -o "$w/drc.json" "$p.kicad_pcb"
kicad-cli sch erc --format json -o "$w/erc.json" "$p.kicad_sch"
kicad-cli sch export bom -o "$w/local-only.csv" "$p.kicad_sch"
python3 "$t/power_screen.py" "$r/trials/er-14" "$w" "$w/local-only.csv"
diff "$w/screen.json" "$r/trials/power-review/screen.json"
python3 "$t/power_figure.py" "$w"
```

The generator compares PCB bytes outside eight value spans. It includes ER12 R37/R41 and the corrected monitor note. Zero open joins, zero parity findings, all 128 DRC records and 31 ERC items reproduced. The reported values were checked against an exported BOM. No order file is distributed. Existing checks that require an ER11 hash still apply to ER11 only.
