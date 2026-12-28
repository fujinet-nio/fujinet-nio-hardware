# ER 13 · Amiga bus safety and timing

**Hold supervisor procurement and host connection.** [Actual pads](host.json) · [Static model results](model.json) · [Actions](../../FINDINGS.md)

![Supervisor outputs and sense lines](R6-ER13.png)

## Resolve the supervisor suffix before committing hardware

U60, U90 and U91 are all MIC2790H-04VD6-TR with pin 1 on GUARD_OK_RAW. R116 pulls it to 3V3_BUS. All three must pull low on a fault and otherwise release the line. A push-pull variant can fight its neighbours when supplies disagree. A wrong polarity can defeat isolation.

[Micrel ordering table, p. 2](https://download.mikroe.com/documents/datasheets/MIC2790_datasheet.pdf) assigns N to open drain and H to push-pull. [Microchip product identification](https://onlinedocs.microchip.com/oxy/GUID-376D1FBB-505A-4794-A76F-5B06A2F339C9-en-US-1/GUID-E1719A72-E7F7-4D72-B111-96310A2053BC.html) assigns H to open drain, while its example describes N as open drain too. A KiCad pin type cannot resolve this. Ask Microchip to confirm in writing the active-low, open-drain, 400 mV, TSOT-23-6 order code, top marking and pinout. Do not guess a substitution. If unavailable, select a documented equivalent and rerun the checks. Before paralleling outputs, verify a standalone part sinks on fault and releases into an external load on recovery.

| Monitor | Input divider | Nominal falling | Calculated range |
|---|---|---:|---:|
| U60 Amiga 5 V | 102 kΩ / 10 kΩ | 4.480 V | 4.426–4.535 V |
| U90 main and U91 bus | 67.5 kΩ / 10 kΩ each | 3.100 V | 3.063–3.137 V |

[Electrical limits](https://onlinedocs.microchip.com/oxy/GUID-376D1FBB-505A-4794-A76F-5B06A2F339C9-en-US-1/GUID-534BB27B-4125-468E-8EA7-FBFEFFC94717.html) give 400 mV ±1% and ±15 nA. Calculations include 0.1% resistors. Rising thresholds also include hysteresis. C114–116 are 100 pF with 0.45–1.8 ms specified delay at 100 pF. The 2.2 µs fault delay maximum is for a specified 105% to 95% step. Allow additional logic delay, rail decay, CT tolerance and line loading. The old control sheet says CT open, 20 ms and no host supply. [Staged correction](../er-12/sd-monitor.diff) reflects U95/D4/U96 supplying the bus.

## What the logic actually guarantees

The model checks all 32 high address patterns and 32,768 static combinations covering selected/unselected, seven safety terms, strobe, direction, lanes, latch outputs and IRQ. It assumes valid logic levels, a correct supervisor and complementary settled outputs from U92. It uses the pin mappings of the gates in the PCB. It does not simulate glitches, ramping or latch timing.

- Permit, host reset released, RP running, RUN mode, arm, ready and BERR inactive must all hold for SAFE. J60 defaults open via R63. R64 pulls requests low. U44–47 have independent disable inputs. U93/U94 gate XRDY at J40.18 and /INT2 at J40.19 with grounded data inputs, giving low or high impedance. IRQ requires SAFE and request, independently of address.
- A23…A19 = 11101 with /AS low covers **0xE80000–0xEFFFFF**. Hardware can wait across 512 KiB before either lane is active. U43 presents CFGIN low and its DTACK output is unused. No local DTACK driver. Demonstrate correct handling of every address in that window, including unclaimed cycles, coexistence and enumeration. A firmware stall can extend a wait. There is no independent timeout in this logic.
- Selected TX lanes require read and DATA_VALID. RX requires write and DATA_VALID low. No simultaneous TX/RX in the static cases. This cannot exclude contention between the RP GPIO and RX or against another Amiga responder.
- U84 samples ANY_LANE on rising ACK_REQ. An early ACK before a lane can leave the wait asserted. An ACK with a lane but without valid read data can release it too soon. U86 sets DATA_VALID on rising DATA_DRIVE even on a write, which can shut off RX. Both latches clear when CYCLE_OK falls. A held-high request cannot supply a fresh edge. Respect recovery, setup and hold times.
- Firmware must start high impedance with requests low, assert READY last, keep RP pins inputs for writes, capture before ACK, and on reads prepare the requested data, assert DATA_DRIVE, allow the output path to settle, then pulse ACK with a valid lane. Hold through host sampling, release for turnaround and re-arm low. Test BERR, reset and aborted cycles at every phase. A firmware crash while armed needs a bounded recovery strategy.

## Timing and level checks still required

With address, WAIT_PENDING and permission settled first, an illustrative /AS to XRDY low logic budget at 3.3 V uses the following data sheet delays under their respective test loads.

| Path | ns |
|---|---:|
| [U42](https://www.ti.com/lit/ds/symlink/sn74lvc541a.pdf) then [U64](https://www.ti.com/lit/ds/symlink/sn74lvc04a.pdf) | 5.1 + 4.5 |
| [U66 and U71](https://www.ti.com/lit/ds/symlink/sn74lvc11a.pdf) | 4.1 + 4.1 |
| [U93](https://www.ti.com/lit/ds/symlink/sn74lvc2g132.pdf) and [U94 enable](https://www.ti.com/lit/ds/symlink/sn74lvc2g125.pdf) | 5.3 + 4.7 |
| Logic subtotal | 27.8 |

This is not a worst-case system bound. Include late address decode, actual loading, traces, temperature grade, host pull-ups on release and the target Gary sampling deadline. Check 5 V host levels into the 541 and [U100](https://assets.nexperia.com/documents/data-sheet/74LVC3G17.pdf), loaded 3.3 V TX high and low margins at the receiver and off-state leakage. The 541 accepts up to 5.5 V and specifies Ioff at zero supply. Intermediate voltage operation remains unproven. U40–43 are always enabled on main power. Characterise floating inputs with no host, both single-supply cases, ramps, dips, and bus-only powered inputs from the unpowered main domain.

Use a current-limited isolated test fixture first, J60 open. Verify J40 orientation and continuity against the target motherboard. Verify no backfeed or active host outputs under each power sequence. Only after those checks use simulated cycles with both lanes, each byte, back-to-back changes, missing ACK, faults and reset. Capture /AS, strobes, XRDY, data, buffer enables and DTACK against host timing. Require measured margins before attaching an Amiga.

[U84/U86 latch timing](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf) · [U92](https://www.ti.com/lit/ds/symlink/sn74lvc2g14.pdf)
