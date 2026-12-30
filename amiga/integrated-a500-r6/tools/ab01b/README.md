# AB01b • Can the RP remember reset and act in time?

**R6 direct A500 side port only. Development acceptance remains red.**
This is a timing experiment alongside [AB01](../ab01/README.md). No changes to
the schematic, firmware, AB01 expected results or fabrication status.

## Run

Extract into the hardware repository alongside the acceptance version of AB01.
From its root with Python 3.9+ and KiCad CLI 10 run

```sh
sh amiga/integrated-a500-r6/tools/ab01b/run.sh
```

The command reruns the current AB01 schematic guard and acceptance tests.
Exit 1 means unmet development requirements, 2 means unverified or a failed
model test. Only the AB01 gate can return a passing design verdict. The
comparison never promotes a simulated option. Review this baseline if U43.5
changes. See [recorded output](results.txt). Run just the timing model checks
with `python3 -B -m unittest discover -s amiga/integrated-a500-r6/tools/ab01b`.

## Decision

Do not rely solely on a polling loop. Evaluate GPIO43 as a reset input
with retained falling-edge notification. Qualify two independent deadlines
before choosing between an interrupt handler and independent inhibition.

| Requirement | Experiment | Outstanding evidence |
|---|---|---|
| Remember reset | IO_BANK0 falling-edge pending bit versus level polling | Pulse at U20 after conditioning, synchronisation, enable/ack races and reset already low on startup |
| Prevent old outputs on release | CPU or hypothetical PIO owner takes BUS_READY low before release | Worst reaction and propagation delay under real load |
| Discard old work | Generation check rejects a deliberately delayed software completion. Negative control accepts it | Stop DMA, drain PIO/FIFOs, invalidate USB replies and cancel physical outputs independently |
| Answer next scan | CPU clears configuration and stale IRQ, re-arms after cleanup and release | Earliest real access, cold readiness and timing margins |

### Example counterexample

Assume an old IRQ request and a configured board. Relative to the synchronised
input, reset falls at tick 0, releases at 4, CPU service begins at 6, and
configuration is probed at 12. Hardware masks the IRQ while reset is asserted.
An edge pending bit remembers reset but the old request can be visible from
tick 4 until service at 6. A PIO flag alone has the same problem. An independent
inhibit issued at 1 prevents exposure in this example. All three can answer by
12. A test looking only for successful rediscovery would miss the problem.

U43.5 is grounded in the reviewed board. Conditioned reset reaches U43.6 and
the safety gates, not U20 GPIO43. In the alternatives only, assume U43.5
also receives conditioned reset. U20 GPIO46 already controls BUS_READY through
U98 and U61, so suppressing it can keep SAFE low after host reset releases.
No extra GPIO is assumed. A real implementation needs **one** owner of
BUS_READY, safe startup and a deliberate re-arm handshake. A PIO IRQ flag
does not itself change that pin. GPIO43 and GPIO46 are reachable together
with PIO base 16. GPIO0 (/AS) is outside that instance's window. No free
state machine, instruction memory or pin ownership has been established.

## Reading the sweep

All times are arbitrary post-synchroniser steps. No A500 minimum pulse width
or CPU service time is assumed. For each policy use the same Cartesian grid.

- Low width 1, 2, 4, 8. First CPU service 0, 1, 3, 6, 10, then service every tick.
- First scan 1, 3, 8, 16 ticks after release. Cleanup costs 2 from CPU service.
- Four PIO phases 0–3. /4 samples every four ticks. /1 checks every tick and
  is an optimistic bound. Non-phased cases repeat for consistent weighting.
- Each schedule starts with an armed board, an old mapping, an IRQ and a queued
  completion. Independent scenarios model one pulse each. The gates see real
  reset. Only the proposed GPIO path supplies the event detector.
- Release and discovery are evaluated before same-tick actions. CPU action
  starts only after detection and service availability. Re-arm requires both
  release and cleanup. PIO inhibit assumes zero added action latency after
  detection. No proposed PIO program has been timed or executed.

Seen counts retained or sampled events. Exposed counts old IRQ or old address
eligibility at release, **not** a measured bus transaction. Missed scan counts
absent response at the first probe. All checks requires detection, no exposure,
timely discovery and no stale software commit. Failures overlap. Counts are
test coverage, not reliability estimates. The ideal /1 inhibit misses 100
deadlines on this grid even though it blocks all stale outputs.

## AB01c decision inputs

1. Bound the direct-port reset pulse, minimum time to first relevant access
   and application of safety gates. Confirm the actual reset source at J40.53
   on the target A500 revision. Keep system reset separate from peripheral
   reset and CPU-only activity. Do not import another machine's slot timing.
2. For CPU-only inhibit, prove worst input-to-BUS_READY-low time including
   interrupt masking, competing work and gate delays is shorter than the
   minimum effective reset interval with margin. Otherwise evaluate autonomous
   inhibition or a hardware latch. A long service gap in the test grid is a
   counterexample, not evidence that gap occurs on an A500.
3. Separately bound cancellation, reset release detection and safe re-arm
   before the first probe. Check a second edge during acknowledge, boot with
   reset already low, and physical requests still high when READY returns.
   A sticky bit can coalesce pulses. A generation check cannot retract DMA.
4. Verify GPIO43 source loading and direction, pad configuration, alternate
   functions and power sequencing before any CAD proposal. Follow R6 H02/B04
   fixture requirements. Keep Amiberry boot validation separate.

## Primary references

- [Raspberry Pi SDK hardware APIs](https://www.raspberrypi.com/documentation/pico-sdk/hardware.html) — GPIO edge retention, level events and PIO GPIO base selection.
- [RP2350 SDK register definitions](https://github.com/raspberrypi/pico-sdk/blob/master/src/rp2350/hardware_regs/include/hardware/regs/io_bank0.h) — IO_BANK0_INTR5_GPIO43_EDGE_LOW, bit 14, write to clear. Use supported SDK APIs when implementing.
- [R6 ER13](../../trials/er-13/README.md) and [open hardware findings](../../FINDINGS.md).
