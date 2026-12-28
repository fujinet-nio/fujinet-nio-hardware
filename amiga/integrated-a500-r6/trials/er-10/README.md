# ER 10 · Supply distribution and protection

[Open the ER 10 checkpoint](candidate/integrated-a500-r5.kicad_pro) · [KiCad comparison](er10-check.json) · [Ground sites](sites.json) · [Supply paths](power.json) · [Nearby references](nearby.json)

The ER 07 board had very sparse ground vias around the host power and supervisor circuits. Added 17 standard 0.45/0.20 mm ground vias. Seven land on existing ground tracks. Ten new 0.30 mm front tracks account for 9.834 mm of copper. No other nets, original tracks, footprints, schematic, zone outlines or stackup changed.

![Selected ground distances](R6-ER10.png)

## Ground verification

The picture compares geometric distances to vias, excluding plated component holes. The explicit track lengths below follow connected track endpoints and tees. A dash means the old track model could not follow an overlap, never an open net.

| Ground pad | Old track mm | New track mm |
|---|---:|---:|
| U95 host current switch | 28.536 | 1.257 |
| U96 host LDO | — | 1.050 |
| C110 host input | 24.477 | 0.850 |
| C112 host output | — | 1.107 |
| C113 host bulk | 39.171 | 1.200 |
| U6 always-on LDO | 12.743 | 1.136 |
| C5 always-on output | 17.173 | 1.626 |
| C117 main bulk | — | 1.697 |
| U8 eFuse pin 1 | — | 1.620 |

All added annuli clear pasted pads in the KiCad screen. All 72 samples per plane at 0.28 mm radius around each new via hit ground. No lost samples among 2,367 nearby signal samples on 19 nets. KiCad refill and reload matched the baseline DRC identities with zero opens and parity issues. All seven host reports matched ER 07. ER 09 flash and USB path results also matched. This does not validate the U8 exposed pad's thermal performance.

## Electrical review and open gates

### USB input

J1 → U8 TPS259630 → U9 LM66100 → U6 always-on supply and U4 TPS22917 → U5 main buck. U9 CE is tied to output, ST to ground. C6 connects CT to VIN. U3 FUSB303B uses a low PORT strap and floating ADDR for sink-only GPIO operation. OUT1 floats for no attachment or default current. R6 pulls it high and U7 inverts it, disabling U4. At 1.5 A or 3 A advertisement OUT1 pulls low and enables main power. A default-current USB-A adapter can therefore leave the processors off during programming. Test both orientations and a downgrade while powered. Check for no unintended host drive or backfeed during loss of main power. R4 is 100 kΩ instead of onsemi's 900 kΩ standby recommendation. This increases strap current when driven high.

- R100/R101 give nominal rising UVLO of 4.188 V. R102/R103 give nominal rising OVLO of 5.688 V. With TI pin threshold ranges, 0.1% divider tolerances and ±0.1 µA leakage the approximate rising windows are 4.110–4.266 V and 5.533–5.796 V. Formula is Vpin × (1 + Rtop/Rbottom) ± leakage × Rtop.
- **Protection hold.** U9 and U4 have 5.5 V recommended operating ceilings. A slow input overvoltage can exceed this before U8 trips. This is a protection coordination gap, not a prediction of damage at nominal 5 V. A tighter divider alone cannot guarantee both operation through 5.5 V and disconnection by 5.5 V with threshold spread. Resolve the permitted source range and protection tolerances before release. Check fast transients separately. Do not intentionally overdrive downstream ICs on the prototype.
- R104 = 681 Ω. Schematic target approximately 1.34 A. The current limit is distinct from the USB advertisement. Confirm actual trip, startup, dissipation and latch recovery on a current-limited supply. U8 has no dedicated local thermal via array in this change.

### Main 3V3

R7/R8 with 0.8 V feedback give 3.296 V nominal. L1 = 2.2 µH, C8 = 22 µF. U5.2 to L1 is 3.718 mm. The local C7 PVIN path is approximately 2.813 mm, including a centreline bridge across the wide copper overlap. C124 to AVIN is 2.636 mm. The VOS and feedback routes need bench attention. L1 to VOS is 9.300 mm. U5.5 to R7.2 is 5.157 mm with 1.097 mm outside the adjacent ground sample. The upper divider tap reaches L1 through 16.299 mm and two transitions.

**Stability hold.** C117 adds 220 µF only 6.046 mm of track from L1. Nominal capacitors directly across 3V3 sum to 270.6 µF. TI Table 9-2 checks combinations through 200 µF at 2.2 µH. Distributed capacitance and polymer ESR make lumped capacitance an approximation. This configuration needs a stability check, not an automatic capacitor deletion. At nominal C9 = 3.3 nF, 2.5 µA and 1.25 V, estimated soft start is 1.65 ms. Charging 270.6 µF linearly to 3.296 V in that time alone takes about 0.54 A on the output. Confirm effective capacitance, ESR, regulator stability and start/stop and load steps. Observe input and output simultaneously.

### Host and always-on rails

J40 → U95 TPS2553 → D4 → U96 AP2112K → 3V3_BUS. R110 = 133 kΩ ±1% gives about 174–234 mA with nominal 202 mA using TI equations 1–3. C112 is 2.108 mm from U96.5. The host rail totals 104.5 µF nominal, including C113 reached through 64.307 mm and six vias. U6 has 1.2 µF nominal on 3V3_AON. Check actual LDO headroom after D4, minimum effective bypass, host inrush and supervisor sequencing with isolated bench supplies before an A500 connection. Keep bus arming open. ER 13 owns host safety and timing.

### Manufacturer references

[U8 thresholds and current limit](https://www.ti.com/lit/ds/symlink/tps2596.pdf) · [U9](https://www.ti.com/lit/ds/symlink/lm66100.pdf) · [U4](https://www.ti.com/lit/ds/symlink/tps22917.pdf) · [U3 pin table](https://www.onsemi.com/pdf/datasheet/fusb303b-d.pdf) · [U5 Table 9-2 and Eq. 10](https://www.ti.com/lit/ds/symlink/tps62130.pdf) · [U95 limit equations](https://www.ti.com/lit/ds/symlink/tps2553.pdf)

See [roadmap and reproduction](../../ELECTRICAL-REVIEW.md).
