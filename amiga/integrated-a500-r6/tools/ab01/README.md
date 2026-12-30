# AB01 • A500 R6 reset and AutoConfig

**Decision for review.** Keep R6 unchanged during this experiment. Resolve reset capture before freezing the host interface. A dedicated reset indication on GPIO43 is a plausible A500-only option. This model does not establish that the hardware will capture it or that no other solution exists.

## Run

From the root of fujinet-nio-hardware with Python 3.9+ and KiCad CLI 10 available, run

```sh
sh amiga/integrated-a500-r6/tools/ab01/run.sh
```

The runner exports a temporary XML netlist from the development schematic, compares 209 part and connection entries with pins.json, runs the tests and prints a comparison. No Python packages, hardware, Amiberry or firmware builds are needed. See [results.txt](results.txt) for the recorded run with KiCad 10.0.8. A mismatch requires checking the model against the new circuit before revising the snapshot. For model-only tests from this directory use `python3 -B -m unittest -v test_ab01`. That skips the live schematic check.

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
