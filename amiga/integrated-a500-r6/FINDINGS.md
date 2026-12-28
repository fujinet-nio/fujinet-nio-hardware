# R6 findings and closure tests

[Review index](ELECTRICAL-REVIEW.md) · [ER16 budget](trials/er-16/README.md) · [Working baseline ER17](development/integrated-a500-r6.kicad_pro) · [ER15](trials/er-15/README.md) after [power trial](trials/power-review/README.md)

Keep IDs stable. For each change, record the candidate revision, evidence link and status here. Keep closed rows. Reopen affected rows after design changes. Review completion never closes an issue by itself. Hold means resolve before ordering. Bench means test on an isolated prototype before host use. A closure test can have separate design and bench stages.

## Before ordering

| ID and status | Evidence | Required action and closure evidence |
|---|---|---|
| H01 HOLD | [Power trial](trials/power-review/README.md#h01--keep-procurement-blocked) U60/90/91 | N is the evidence-led candidate only. All three values explicitly held. Obtain written reply to [draft](trials/power-review/manufacturer-question.md), check marking and isolated output, then update symbol and BOM. Neither H nor omission is approved. |
| P01 HOLD | [Power trial](trials/power-review/README.md) R102/R103 | 34.4 kΩ / 10 kΩ trial covers assumed 5.15 V upper limit statically. Only 58 mV left for transients. Confirm source, ageing and fault response or redesign. 5.25 V operation unproven. |
| P02 HOLD | [Power trial](trials/power-review/README.md) C117 | 16SVPC100M proposed on C6 pads. Verify effective part curves, load steps, supply-loss margin with H01, U5 loop, VOS, C124 and feedback. Then B01. |
| P03 OPEN | [ER06](trials/er-06/README.md) and [ER10](trials/er-10/README.md) | Document peak currents, ground loss, U8 thermal pad and current limit, U95 limit, D4/U96 headroom, C113, U6 bypass and R4 standby strap. Demonstrate rail and thermal margins. |
| H02 HOLD | [ER13](trials/er-13/README.md) bus timing | Obtain target A500 timing and load limits. Check XRDY assertion/release, data setup, turnaround, voltage margins, off-state inputs and reset during split power. Approve bounded wait recovery and address coexistence before relying on firmware. |
| S01 TESTED COPY | [Power trial](trials/power-review/README.md) | ER12 pull-ups and corrected monitor note integrated on separate trial. BOM and native checks pass comparison. ER15 confirmed both array land patterns and carried these edits into both copies. Retained in ER17 development. |
| U01 OPEN | [ER11](trials/er-11/README.md) USB | Check actual fab stack and impedance, U1 reference, PC stubs, ESP mismatch, D2 clamp path and D3 CC inductance. Record acceptance or revisions and remeasure. |
| R01 OPEN | [ER14](trials/er-14/README.md) reference gaps | Review strobe, wait, address, RX enable, reset and flash return paths against timing and immunity. Log local dispositions. |
| M01 HOLD | [ER15](trials/er-15/README.md) | Silk and U30 resolved. 31 ERC dispositions recorded. J1 chamfer trial DRC zero. Obtain actual tail overlap, mask, drill registration and stencil acceptance before approving the changed ground lands. |
| M02 OPEN | [Fit template](trials/er-15/R6-fit-A4.svg) | Verify physical J40 fit and continuity, screw hardware, SD release recess, USB plug, RF clearance, LED options, probes and buttons. Check C117 polarity, L20 dot and thermal-pad paste/holes before assembly. |
| C01 DEFERRED | [ER17](trials/er-17/README.md) supersedes ER16 local assembly assumptions | Obtain a delivered total for complete professional assembly before purchase. Include switches, headers, J1 and J40. No owner soldering or design trade for price. No order authorised. |
| C02 OPEN | [ER16 sourcing](trials/er-16/README.md) | Verify U3 land overlay, custom passives, exact precision parts, J40 supplier and assembly process. Resolve zero-stock and allowance lines before release. |

## Isolated bring-up and firmware

| ID and status | Evidence | Required evidence before host use |
|---|---|---|
| B01 BENCH | [ER05](trials/er-05/README.md)–ER10 | With H01 resolved, no host and J60 open, current-limit supplies. Record startup, shutdown, inrush, load steps, rail droop, supervisor delays, RP core and ground noise. Test host supply emulation separately. |
| B02 BENCH | [ER08](trials/er-08/README.md) and [ER09](trials/er-09/README.md) | Preserve C87. Capture crystal startup with and without SWD, verify flash reads at target rate and power cycling. |
| B03 BENCH | [ER11](trials/er-11/README.md) and [ER12](trials/er-12/README.md) | Pin firmware revision. Confirm GPIO21 interpretation, modes, both plug orientations, default versus high-current advertisement, downgrade, boot, SD integrity, RF and LEDs. Change jumpers cold. |
| B04 BENCH | [ER13](trials/er-13/README.md) | Simulate host cycles, ramps and faults first. Capture TX/RX, lane timing, early/absent ACK, IRQ, XRDY and no backfeed. Record pass limits and scope evidence before using an A500. |
