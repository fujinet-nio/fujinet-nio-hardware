# ER 14 · Board-wide regression and electrical decision

**Retain ER11. Hold fabrication.** [Findings and closure tests](../../FINDINGS.md) · [DRC](drc14.json) · [ERC](erc14c.json) · [All route samples](screen.json) · [Calculations](../er-13/model.json)

![Selected reference gaps](R6-ER14.png)

## Native checks

KiCad 10.0.8, ER11 PCB SHA-256 `dcac52dfe420949615c8411a18c4c8924783ded0cb413c402b62426732fa8b02`. After zone refill, zero open joins, zero parity errors. All 128 violation records matched the previous ER11 run, including items and coordinates. The [SD and note variant](../er-12/sd-monitor.diff) also matched those records and the full ERC sheet results. Test PCB hash `b4a21fe43e374f192f2c8eba5f5c8cdf1647bee02bba2588d4b4081b595fc8b4`.

- J1 has four hole clearances at 0.1944 mm against 0.2500 mm. Resolve mechanically with the fabricator. Keep the global rule.
- 64 silk over copper, 58 overlapping silk, one silk edge, one U30 footprint difference. Inspect the U30 changes before any library update.
- 30 ERC undriven pins correspond to J40 address A1–A23 and seven host controls (46, 53, 66, 68, 70, 72, 74). The external host drives these. Confirm mapping and off-host input behaviour. The last error is U9 ST against ground, which [TI pin 5](https://www.ti.com/lit/ds/symlink/lm66100.pdf) explicitly permits when unused. Proposed dispositions only. No global exclusions.

## Reference review

223 track-bearing net names, 920 vias. Every straight outer track sampled at intervals up to 0.05 mm against the adjacent stored In1 or In2 ground fill. The figure highlights misses more than 0.8 mm from any via of the same net. The exclusion is a screening heuristic to separate expected local antipads. It can hide real gaps. 154 nets including supplies and ground have some remaining samples. These are neither DRC errors nor a failure count. JSON stores [x mm, y mm, layer 0 front or 1 back]. Via distance uses via centres, excluding component holes.

| Net | Total track mm | Vias | Flagged mm |
|---|---:|---:|---:|
| AMIGA_AS_N | 78.785 | 3 | 1.962 |
| Z_AS_N | 121.566 | 19 | 9.283 |
| AS_ACTIVE | 35.076 | 4 | 1.398 |
| CYCLE_OK | 49.863 | 8 | 0.949 |
| WAIT_SINK | 107.276 | 12 | 1.149 |
| WAIT_OE_N | 10.752 | 4 | 0.349 |
| AMIGA_XRDY | 19.459 | 1 | 0.148 |
| QSPI_SCLK | 17.337 | 0 | 0 |
| QSPI_SD3 | 22.625 | 2 | 1.642 |

Totals include branches and disconnected sample intervals. Do not sum these lengths to predict flight time. The graph cannot follow all copper overlaps. A flag measures neither current diversion nor impedance. Prioritise strobe and wait timing, then Z_A21 (8.585 mm flagged), Z_A20 (7.205), RX_LO_N (6.340), setup at the RP and SD3 at the flash. Check RP_RUN, ESP_EN and boot nets for susceptibility to spurious reset. Validate USB as paired traces using ER11. No layout change is justified by a total alone.

## C117 decision study

[Panasonic 6SVPC220M](https://industrial.panasonic.com/ww/products/pt/OS-CON/models/6SVPC220M) lists 27 mΩ at 100 kHz. That single value cannot establish regulator phase margin. [TI Table 9-2](https://www.ti.com/lit/ds/symlink/tps62130.pdf) shows checked 2.2 µH combinations through 200 µF nominal. Intermediate values still require assessment. The fitted 220 µF plus the nominal 50.6 µF elsewhere is beyond those examples. Keep the footprint. Carry a 100 µF alternative for evaluation, pending ESR, ripple, voltage, land pattern, actual hold-up need and cost.

| C117 µF | Nominal total µF | Ideal charging A | Ideal time for 100 mV droop at 0.5 A |
|---:|---:|---:|---:|
| Omit | 50.6 | 0.101 | 10.1 µs |
| 100 | 150.6 | 0.301 | 30.1 µs |
| 150 | 200.6 | 0.401 | 40.1 µs |
| 220 fitted design | 270.6 | 0.541 | 54.1 µs |

Using I = C × 3.296 V / 1.65 ms, and t = C × 0.1 V / 0.5 A. Ideal lumped cases exclude active supply response, bias, ESR, wiring and simultaneous load. These are output currents, not USB input current. Before ordering, check effective C, loop stability and C124/feedback geometry with TI guidance or an appropriate converter model. Then measure inrush, settling and dropout with simultaneous radio, flash and SD activity on an isolated prototype. Do not silently delete C117.

## Input protection

[U8 data sheet](https://www.ti.com/lit/ds/symlink/tps2596.pdf) rising threshold 1.17–1.22 V, leakage ±0.1 µA. With R103 = 10 kΩ and ±0.1% dividers, trip limits are Vpin × (1 + Rtop/Rbottom) ± Ileak × Rtop at opposing corners. Existing 37.4 kΩ yields **5.533–5.796 V**, above both 5.5 V recommended ceilings from [ER10](../er-10/README.md). Even an illustrative requirement to accept 5.25 V and disconnect by 5.50 V leaves only 34,971.5–34,983.2 Ω nominal for R102, before drift, overshoot and dynamic delay. This is not a robust divider-only fix. Specify the permitted source envelope and evaluate tighter protection or downstream parts with greater headroom. No change to limits or BOM.

## Next

Resolve supervisor identification and supply design first. ER15 mechanical and manufacturing checks can proceed independently. ER16 must price a defined prototype quantity including parts, build costs, shipping and VAT within £100. ER17 requires recorded dispositions and fresh checks on the chosen candidate. No production files generated.
