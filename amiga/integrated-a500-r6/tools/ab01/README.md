# AB01 • A500 R6 reset acceptance

**Current result — REQUIREMENTS UNMET.** At the recorded revision 4 of 11
requirements pass and 7 fail in the reference model. These are related
symptoms, not seven independent circuit defects. See [results.txt](results.txt)
for the recorded run. Re-run after each change to get the current verdict.

## Run from the hardware repository root

```sh
sh amiga/integrated-a500-r6/tools/ab01/run.sh
```

Python 3.9+ and KiCad CLI 10 are sufficient. The command exports the development
schematic to temporary XML, checks a reviewed subset of 209 entries, runs
framework tests and grades the current schematic with a polling reference
responder. This is an A500 logic model. It does not test production firmware,
actual booting, propagation delays, or fabricated hardware.

| Exit | Meaning | Action |
|---|---|---|
| 0 | MODEL REQUIREMENTS MET | All listed requirements pass in this model. Physical checks remain open. |
| 1 | REQUIREMENTS UNMET | Read the failing IDs and expected versus actual results. Keep these failures visible. |
| 2 | UNVERIFIED | Resolve schematic drift, missing KiCad or a broken framework before trusting results. |

Append `--json` for a machine-readable report with the same exit status.
A CI job should propagate the exit status. Do not ignore a nonzero exit or
reclassify known issues as expected failures.

## How to turn a requirement green

1. Keep the AB01 IDs and expected behaviours in acceptance.py stable. Treat
   AB01-05 (reset visibility) as the first investigation. AB01-06 through
   AB01-10 exercise the consequences. AB01-11 covers a separate sampling gap.
2. Evaluate changes using explicit fixtures. From the repository root run
   `python3 -B amiga/integrated-a500-r6/tools/ab01/compare.py` for a
   comparison. It never grades the current board.
3. After an intentional wiring change, the pin guard stops on unexpected
   differences. Review those differences against CAD, update only reviewed
   entries in pins.json, and extend the model if needed. The model chooses
   fixed low or conditioned reset from U43.5 and checks the path to GPIO43.
   A different pin assignment, signal name or circuit needs a model review.
4. A wiring change alone cannot prove event retention. The current gate
   assumes polling. If a real capture mechanism is selected, test that
   implementation under delayed service and feed its observed behaviour
   into the gate. Do not enable the idealised fixture as a substitute.
5. Run the default command again. A change from FAIL to PASS needs no
   inversion of assertions. Retain the original fixtures for comparison.
   Update results.txt when recording a new reviewed checkpoint.

| Reference scenario | Passed | Remaining |
|---|---:|---|
| Fixed low, as reviewed | 4/11 | AB01-05 through AB01-11 |
| GPIO43 senses reset, polling | 10/11 | AB01-11 |
| GPIO43 plus ideal retained sample | 11/11 | Hypothetical upper bound only |

The last fixture delivers a saved low sample when a real transition would
have been present. It assumes perfect retention and prompt handling.
The framework tests use fixed synthetic inputs independent of which circuit
is current. Running unittest alone only checks the simulator and its scoring.
The earlier ten tests have been retained plus three runner checks.

## What the tests establish

| Requirement | Model and evidence | Still open |
|---|---|---|
| Disable during reset | J40.53 → U100.1/7 → U43.6/14 → U61.13. SAFE drops, U84/U86 clear and IRQ is blocked. 36 read/write combinations across lane, phase and wiring | Physical release time, glitches and output turnaround |
| Recognise warm reset | U43.5 is grounded. U43.15 → U20.54 (GPIO43) therefore stays low. An idle reset and no reset can produce identical RP inputs | Whether any alternative host protocol can guarantee recovery |
| Rejoin discovery | Reference state machine clears on sampled reset. Tested every ordered pair of distinct example 64 KiB bases in the R6 window, plus recovery from shut-up | Real register encoding, ROM, actual allocation and firmware |
| Handle interrupted activity | Pending transfers, held requests, stale IRQ, early ACK, disarm and BERR tested | Late completions from DMA, queued work, crash recovery and deadlines |
| Avoid collateral waits | All 32 upper address patterns checked. U66 permits waits across $E80000–$EFFFFF even before lane selection | Release unclaimed waits without driving data. Establish a safe bound under faults |

The comparison starts with a powered, ready RP holding an assigned base and a pending interrupt request. Cold scan assumes readiness. The host resets while board power remains stable. The model tries discovery again and assigns a different base only if the responder answers. “read” means logical ownership, without simulating actual data. A green test suite confirms expected outcomes including deliberately reproduced failures.

**Current wiring.** Hardware inhibition and firmware state are separate. An uncleared request can reassert after reset. In this reference policy the old address survives. This is a counterexample to relying on the gates alone. It is not a hardware measurement or a claim about existing firmware. A compliant implementation must also handle a host that probes a different address before any new configuration access. Inferring reset from a quiet interval or any single configuration access needs independent justification.

**Hypothetical wiring.** Model U43 input A3 sensing conditioned reset like adjacent A4 while leaving A4 intact. GPIO43 would change role from fixed active configuration eligibility to active-low host reset. With a captured pulse the old address is released. With a pulse wholly between samples the failure returns. This option assumes a single direct-port device. It cannot stand in for the slot configuration chain on an A2000 or an adapter.

## Boundaries and next experiment

The model follows the settled logic described in [ER13](../../trials/er-13/README.md). It assumes valid rails, RUN mode and settled guard signals. Gates sees host reset directly. Responder sees only the selected RP inputs. Assignment and shut-up are abstract state transitions. Inactive data is held equal in the paired histories. The model abstracts the RP and does not run its firmware, simulate ESP behaviour, execute Kickstart, time PIO or certify electrical safety. Host address samples are test stimuli. Persistent high IRQ is an intentional stress case.

Next, compare a latched event with polling under delayed service, pulse widths and queued completions. Determine minimum host reset width, maximum capture and cancellation latency, first scan deadline and feasible GPIO/PIO resources. Check fan-out, power sequencing and pin integrity before any independent CAD proposal. Keep [H02 and B04](../../FINDINGS.md) open. No host connection, PCB change or fabrication is authorised here.
