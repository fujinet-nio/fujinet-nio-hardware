# R6 findings and closure tests

[Review index](ELECTRICAL-REVIEW.md) · Baseline ER11 · Updated through ER14

Keep IDs stable. For each change, record the candidate revision, evidence link and status here. Keep closed rows. Reopen affected rows after design changes. Review completion never closes an issue by itself. Hold means resolve before ordering. Bench means test on an isolated prototype before host use. A closure test can have separate design and bench stages.

## Before ordering

| ID and status | Evidence | Required action and closure evidence |
|---|---|---|
| H01 HOLD | [ER13](trials/er-13/README.md) U60/90/91 shared outputs | Confirm exact MIC2790 suffix, marking, active-low open drain and pinout with manufacturer or replace with an unambiguous device. Attach evidence and update BOM and symbol. Verify standalone before paralleling. |
| P01 HOLD | [ER10](trials/er-10/README.md) U8 versus U4/U9 | Define input envelope. Show protection margin including tolerances, drift and transients. ER14 divider calculation gives inadequate margin. |
| P02 HOLD | [ER14](trials/er-14/README.md) C117 220 µF, 27 mΩ at 100 kHz | Select effective output network, check C8/L1, U5 stability, feedback, VOS and C124. Attach validated design evidence and hold-up requirement. Compare 100 µF before changing BOM. Then B01. |
| P03 OPEN | [ER06](trials/er-06/README.md) and [ER10](trials/er-10/README.md) | Document peak currents, ground loss, U8 thermal pad and current limit, U95 limit, D4/U96 headroom, C113, U6 bypass and R4 standby strap. Demonstrate rail and thermal margins. |
| H02 HOLD | [ER13](trials/er-13/README.md) bus timing | Obtain target A500 timing and load limits. Check XRDY assertion/release, data setup, turnaround, voltage margins, off-state inputs and reset during split power. Approve bounded wait recovery and address coexistence before relying on firmware. |
| S01 TESTED COPY | [ER12 diff](trials/er-12/sd-monitor.diff) | Verify R37/R64 array land pattern. Apply proposed R37/R41 pulls and stale monitor note to next coordinated candidate. Rerun parity, ERC, DRC and BOM. ER11 still uses 47 kΩ. |
| U01 OPEN | [ER11](trials/er-11/README.md) USB | Check actual fab stack and impedance, U1 reference, PC stubs, ESP mismatch, D2 clamp path and D3 CC inductance. Record acceptance or revisions and remeasure. |
| R01 OPEN | [ER14](trials/er-14/README.md) reference gaps | Review strobe, wait, address, RX enable, reset and flash return paths against timing and immunity. Log local dispositions. |
| M01 HOLD | [ER14 native checks](trials/er-14/README.md) | ER15 resolve J1 holes, silkscreen and U30 mismatch. Confirm 30 J40 external drivers and unused U9 ST disposition individually. No blanket waiver. |
| M02 OPEN | [ER12](trials/er-12/README.md) fit | ER15 verify J40 contact orientation, edge geometry, U30 housing and metal clearance, card travel, LED leads, J2/J60, buttons and probe access. Confirm L20 dot at DVDD, C117 polarity and assembly data. |
| C01 HOLD | ER16 prototype cost | Price actual four-layer build with ordinary vias and exact parts, assembly assumptions, delivery and tax. Record quantity and total ≤ £100. No purchase authorised. |

## Isolated bring-up and firmware

| ID and status | Evidence | Required evidence before host use |
|---|---|---|
| B01 BENCH | [ER05](trials/er-05/README.md)–ER10 | With H01 resolved, no host and J60 open, current-limit supplies. Record startup, shutdown, inrush, load steps, rail droop, supervisor delays, RP core and ground noise. Test host supply emulation separately. |
| B02 BENCH | [ER08](trials/er-08/README.md) and [ER09](trials/er-09/README.md) | Preserve C87. Capture crystal startup with and without SWD, verify flash reads at target rate and power cycling. |
| B03 BENCH | [ER11](trials/er-11/README.md) and [ER12](trials/er-12/README.md) | Pin firmware revision. Confirm GPIO21 interpretation, modes, both plug orientations, default versus high-current advertisement, downgrade, boot, SD integrity, RF and LEDs. Change jumpers cold. |
| B04 BENCH | [ER13](trials/er-13/README.md) | Simulate host cycles, ramps and faults first. Capture TX/RX, lane timing, early/absent ACK, IRQ, XRDY and no backfeed. Record pass limits and scope evidence before using an A500. |
