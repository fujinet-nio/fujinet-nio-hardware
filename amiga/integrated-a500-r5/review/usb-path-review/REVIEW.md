# Shorter USB approach — proposal for review

**Recommend a shorter F.Cu approach west of U20, then beside U21/C36,
with a local U1 orientation review. Do not transfer the old corridor rules.**

[Visual comparison and actual pad geometry](alternatives.png).
Teal lines are planning centre-lines, not routed or clearance-validated copper.
The source is authoritative R5; red copper is the rejected individual trial.
No CAD changes, routing trials or router investigations were performed.

## Alternatives

| Alternative | Assessment |
| --- | --- |
| Existing northern detour | Reject as the default: approximately 75–76 mm, unnecessary travel north of the flash, and a poor mux escape. Length alone does not prove electrical failure, but this is an unsuitable starting constraint. |
| Shorter west-side approach, U1 unchanged | Plausible and least placement disruption. Run near x≈31, turn east below U21, then north between U21 and C36; approach R22/R23 from the west/north. Existing south-facing RP output positions still need awkward local fanout. |
| Same approach, U1 rotated 180° locally | Preferred proposal. Its RP output pads move to the northern end, reducing the need to wrap the pair below U1. Reposition C1/R1 locally as required; evaluate U2 orientation and shared pair fanouts together. Rotation alone does not make the two outputs adjacent or eliminate every crossover. |
| Move U1 substantially north toward R22/R23 | Not preferred: shortens only the RP branch while lengthening PC/LINK connections to U2 and intruding on RP support/flash space. A small local shift remains permissible if it improves the complete mux cell. |
| Short B.Cu passage | Fallback only: needs explicit In2 ground reference and return-via design, plus impedance and transition checks. Do not assume the current In1 plane adequately references B.Cu. Avoid routing beneath the crystal or switching loops. |

The drawn approach is about **39 mm of planning centre-line before detailed
mux/resistor fanouts**, so approximately 40–45 mm is a reasonable initial
planning range, not a validated routed-length promise. The reported original
35–39 mm KRT route is useful evidence against the detour, not proof that its
geometry meets all electrical constraints.

## Actual opening and critical circuitry

- U21's rightmost lower pad ends at x=36.230 mm; C36's left pad edge starts
  at x=37.525 mm: **1.295 mm opening**. A 0.20/0.15/0.20 mm pair occupies
  0.55 mm; basic 0.125 mm pad clearance each side gives a 0.80 mm envelope.
  This establishes space at the pads, not a finished routing solution.
- Enter that opening from the west below U21, turn north alongside C36,
  then approach the resistors above the capacitor row. This avoids passing
  through the direct C36/C35/C34-to-RP supply approaches. Coordinate flash
  fanouts and the turn at the northwest corner of U20; do not trade away
  short decoupling loops to obtain a short USB route.
- Q3 and the western decouplers bound the vertical approach. The proposed
  x≈31 path lies between them; actual future copper, not rectangular cluster
  reservations, should determine the final offset.
- Keep R22/R23 in the RP support area. Keep USB away from Y20, L20/R24 and
  RP switching copper, and preserve the U5/L1/C8/C117 power geometry.
- Ground-via reservations may move locally while retaining short ground
  returns. USB gets an uninterrupted In1 reference. Actual foreign copper
  separation, flash clock routing and local power connections remain checks
  for implementation, not assumptions satisfied by this picture.

## All USB paths constrain the mux cell

1. **PC pair:** D2 to both U1 and U2. Keep D2 by J1 and its ground return
   short; keep the branch point local to the muxes and minimise inactive stubs.
2. **LINK pair:** U1 pins 2/8 to U2 pins 2/8. Keep the muxes together and
   plan these connections with the PC pair before accepting a rotation.
3. **RP pair:** U1 pins 4/6 to R22/R23. Use the shorter northern escape and
   west-side approach described above; no P/N swapping.
4. **ESP pair:** U2 pins 4/6 toward the ESP USB resistors/module to the
   northwest. Preserve that escape when adjusting U1; rotating U2 locally
   may help but is not predetermined by this review.
5. Put control/power-feed crossings behind these data paths in routing
   priority. Where a local crossover is actually necessary, explicitly
   review balanced transitions and ground reference rather than forcing
   long surface detours. This is not blanket permission for signal vias.

TI's [TS3USB30E datasheet, §8.4](https://www.ti.com/lit/ds/symlink/ts3usb30e.pdf)
supports short matched routes, minimal vias/corners, continuous reference,
local supply bypassing, and separation from clocks/crystals/switching circuits.
It does not prescribe our former corridor or prospective via coordinates.

## Proposed next scope, subject to review

Review the shorter approach and local U1 180° orientation/C1/R1 adjustment
as one mux-fanout proposal, considering U2's PC/LINK/ESP paths simultaneously.
Retain processors, resistor positions and critical regulator/crystal geometry.
Do not begin another routing attempt until that proposal is approved.

Retain the useful stackup, impedance calculation, ground-reference strategy,
ERC dispositions and independent validation checks. **Hold the previous
foundation transfer manifest:** separate these useful settings from provisional
corridor, fanout and prospective-via restrictions before any transfer.
The present review changes documents and the illustration only.
