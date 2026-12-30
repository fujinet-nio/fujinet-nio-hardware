# AB01i • A500 R6 wait and acknowledgement timing

**Keep the PCB unchanged. Test explicit pulse spacing in firmware.** H's
adjacent SET and CLR operations leave physical pulse width unproven.
A hypothetical 150 MHz single-period pulse misses this conservative screen
by 0.73 ns. Two periods give 5.93 ns positive slack under the same assumptions.
An actual RP2350 measurement is still required.

## Reproduce

Extract at the fujinet-nio-hardware root. Run

```sh
sh amiga/integrated-a500-r6/tools/ab01i/run.sh
```

Requires Python 3.9+ and KiCad CLI 10. Tested on 10.0.8. No firmware or
board writes. Five unit tests cover arithmetic and drift detection. A fresh
KiCad XML export is compared against [reviewed.json](reviewed.json), including
17 part values and 68 nets. Non-supply nets include all connected pads.
Supply checks cover the selected parts and pins. Review any drift manually.
The delay paths are hand-traced from this topology. The test cannot infer
new logic or check PCB parasitics. [Recorded stdout](results.txt).

Exit 1 means the one-period assumption fails at a tested frequency. Exit 2
means tooling, fixture or schematic mismatch. Exit 0 means only that the
screen passed. This baseline intentionally keeps the short pulse visible.
The two-period comparison is a prospective change.

## How the wait path works

- J40.74 /AS feeds U42.9 to .11, reaching U20.77 GP0 and U64.1.
  U64.2 drives U66.10. U66.8 drives U84.6 and U86.6 active-low clear.
  U66 also qualifies SAFE and the E8–EF decode. A21–23 take three AND
  stages including the final qualification. A20 takes an inverter and two
  AND stages. A19 takes two AND stages.
- J40.72 and .70 reach U43.2/.3 then .18/.17, GP40/41 and U64.9/.5.
  U64.8/.6 feed U79.2/.1. Either active lane raises U84.2 via U79.4.
- GP44 at U20.55 feeds U98.6 to .2 then U84.1. Rising clock samples the
  lane flag. Use the inverted Q output at U84.3 for WAIT_PENDING.
  U71.8 gates it with CYCLE_OK, U93.7 qualifies BUS_PERMIT and drives
  active-low U94.1. U94.2 is grounded. Disabling U94.6 releases J40.18.
  The 26.6 ns maximum sum ends at the driver disable test point. The
  Amiga pull-up and bus capacitance determine the subsequent XRDY rise.
  ACK_REQ releases local wait. It does not drive DTACK.
- U20.58 GP47 reaches U86.1 through U98.3 to .5. Apply the same clock
  width checks there. U86 data is tied high. Read turnaround remains open.
- BERR at J40.46 passes U100, U43, U85 and U66 to clear both latches.
  RESET at J40.53 adds two U61 gates before U85. These paths operate
  independently of firmware. They do not tell software a cycle ended.
  GP43 still receives buffered ground through U43.5. H02/B04 stay open.

## Arithmetic and limits

All times are ns. Assume both rails 3.0–3.6 V, −40 to +85 °C, parts
powered and enabled, standard switching-table loads (50 pF where applicable),
specified input slews and thresholds, and other gate inputs stable. No credit
for typical delay. Missing minima stay unknown. Sums exclude trace flight,
actual fanout, threshold mismatch, pull resistors, edge degradation, process
correlation, supply sequencing and simultaneous input hazards. A minimum
and maximum taken independently can exaggerate pulse distortion. Data-sheet
limits under test loads cannot guarantee behaviour at a different load.

| Stage and source | Min | Max |
|---|---:|---:|
| U42/43 [TI 541A](https://www.ti.com/lit/ds/symlink/sn74lvc541a.pdf) A to Y | 1.5 | 5.1 |
| U64 [TI 04A](https://www.ti.com/lit/ds/symlink/sn74lvc04a.pdf) | 1 | 4.5 |
| U61/66/71 [TI 11A §5.6](https://www.ti.com/lit/ds/symlink/sn74lvc11a.pdf) | unknown | 4.1 |
| U79 [TI 1G32 §5.8](https://www.ti.com/lit/ds/symlink/sn74lvc1g32.pdf) | 1.1 | 4.5 |
| U85 [TI 1G08](https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf) | 1 | 4.5 |
| U98/100 [Nexperia 3G17](https://assets.nexperia.com/documents/data-sheet/74LVC3G17.pdf) | 1 | 5.7 |
| U84 [TI 1G74 §6.7](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf) CLK to inverted Q | 2.6 | 6.2 |
| U93 [TI 2G132](https://www.ti.com/lit/ds/symlink/sn74lvc2g132.pdf) | 2 | 6 |
| U94 [TI 2G125](https://www.ti.com/lit/ds/symlink/sn74lvc2g125.pdf) enable / disable | 1.2 / 1.4 | 4.7 / 4.6 |

**Pulse width.** U84 and U86 require 2.7 minimum CLK width per §6.6.
Using the widest independent edge spread through U98 gives a screening
target of 2.7 + (5.7 − 1.0) = 7.4 at its input, for both high and low.
At 150 MHz a period is 6.67. Two periods give 13.33. Neither instruction
spacing nor padding alone establishes the actual waveform. Check minimum
input pulse transmission through U98 separately.

**Setup.** Lane to U84.2 can take 14.1. Add 1.3 setup and subtract 1.0
minimum clock buffer delay for a GP44 rise at least 14.4 after the relevant
lane assertion. Similarly allow 13.9 after /AS when SAFE and window are
already stable. Use the latest relevant prerequisite, including address and
safety changes. Check 1.2 data hold, 1.2 clear recovery and 2.7 clear low
at the latch. A pulse arriving while clear is active may be lost.

**Stale response.** H's 150 ns comparison comes from the
[MC68000 manual §10.10, item 15](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf),
ordinary 8 MHz column, clock-dependent. The 4-interval example at 150 MHz
uses 5.1 + 26.67 + 5.7 = 37.47 from J40 through U42, an idealised tail
and U98. That leaves 112.53 of the reference interval for all omitted terms.
The first direction/lane sample is 11 intervals old. No positive delay
credit is taken for the next clear release. Actual J40 minimum gaps under
abort and reset, input synchronisation age, pad delays, CPU stalls and
preemption remain unbounded here. The ordinary comparison cannot exclude
the identical-address replacement from H. Widening ACK by moving CLR later
preserves the leading edge but costs rearm time.

## AB01j handover

Compare H with an explicitly spaced pulse and minimum low interval. Keep
the leading edge in place. Test missed rearm and abort during the high
interval. Preserve same-address failures as separate evidence. Prepare an
isolated target measurement with competing traffic and capture GP44, U84.1,
U84.2, U84.6, U94.6 and /AS. Check GP47 similarly. Document probe loading.
Establish an independent cycle boundary or a defensible maximum response
age before any physical Amiga test. No PCB change or fabrication approval.
