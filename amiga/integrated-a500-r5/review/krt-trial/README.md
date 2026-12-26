# R5 selected USB pair trial — rejected for transfer

2026-12-26. KiCadRoutingTools 0.25.0 pinned revision
`11c051e590bd8857f9e7ccc4dd5e676f6e7d1a33`; native KiCad 10.0.8.
**Diagnostic candidate only. No authoritative PCB, schematic or placement changed.**

## Scope and assumptions

After the synthetic fixture passed, route only `/RP_DP` and `/RP_DM`:
U1.4 → R22.2 and U1.6 → R23.2. No processor-side USB nets, other USB branches,
power traces, vias, planes, placement or rule changes.

Input is the separate manufacturing-label candidate in
`../routing-readiness/candidate`, hash
`bbf5f7cc1db0b705340504dd09a183bcb686eeaaca37e104232a9c03cbf24fc6`.
This is **not** a transfer of that label candidate to authoritative R5.

The earlier research proposed an actual-stackup qualification. That remains
blocked by unfinalised stackup/impedance dimensions: this experiment is narrowed
to geometry feasibility with the existing Default class (0.20 mm pair width,
0.25 mm gap, 0.125 mm clearance). These values are **not established 90-ohm USB
geometry**. No impedance, return-plane or fabrication acceptance is claimed.

The complete invocation is the first line of [route.log](route.log). It uses
F.Cu only, exact selected nets, escalation off, strict sizes, no rule writeback,
no rip-up, no ground vias, and preservation of input copper. No follow-up
single-ended routing was invoked.

## Results

| Check | Result |
| --- | --- |
| Connections | Both selected nets connected; true total airwires 755 → 753 |
| Copper added | 30 F.Cu track segments, 0 vias; all 0.20 mm wide |
| Lengths | DP 34.578 mm; DM 38.599 mm; difference 4.021 mm |
| Coupling | Router explicitly reports hybrid escape: coupled middle, uncoupled terminals |
| Independent gap check | Long parallel sections include 0.300 mm, 0.295 mm and 0.154 mm gaps, rather than the requested uniform 0.250 mm |
| Native DRC | Same five findings: four existing J1 hole-clearance errors, one intentional U30 footprint-library mismatch; no new findings |
| Native schematic parity | 0 issues; copied root schematic supplied as `routed.kicad_sch` for matching-stem native check |
| Preservation | All 214 footprints, pad geometry/nets, labels, locks, 53 groups, outline and rule areas unchanged; non-routing board objects compare equal |
| Project settings | All existing settings unchanged; only KRT protected-net metadata added |
| Schematics | Copies unchanged; no electrical edits |

Native CLI caps the unconnected report at 499 entries; the 753 figure comes
from native pcbnew connectivity, not the capped report. ERC was not repeated:
all schematic files are byte-identical to the previously checked candidate.
The existing 31 ERC findings remain recorded in the routing-readiness review.

## Visual and engineering assessment

| Before | Diagnostic route |
| --- | --- |
| ![Before](before.png) | ![After](after.png) |

Native KiCad SVG close-ups were inspected. The router takes a shorter path
through the RP support area beside C36 instead of following the reviewed west
RP corridor (x23–25 mm), north-of-flash corridor and resistor approach. Its
long vertical trunk is around x28.8–29.3 mm. It also wraps the DM terminal
around the resistor/support pads, giving inconsistent coupling near the RP end.
The reserved routing envelopes and prospective ground-via sites are engineering
constraints, not automatically understood by this router. Existing DRC cannot
protect future decoupling connections or an unbuilt reference plane.

**Reject for transfer.** This is not a claim that 4 mm skew alone would prevent
USB full-speed operation. It is a failure to deliver the intended controlled
geometry and corridor, and there is no qualified stackup/continuous reference
plane yet. Exit status zero and the router's `outcome: coupled` are insufficient:
its own report also says `coupled_terminals: false`.

## Concrete continuation

1. Finalise and encode the four-layer stackup and USB width/gap rules; retain
   explicit fabrication confirmation as a later gate.
2. Encode the approved USB corridor boundaries and critical local routing/via
   reservations on a disposable routing copy. Preserve placements and nets.
3. Qualify the previously researched **native KiCad PNS bridge (`pns_drive`)**
   for constrained pad escapes and coupled routing, using this same fixture and
   preservation checks. KRT's generic routing success does not justify using it
   unchanged for the critical USB path. Do not compensate with hand-authored
   individual trace segments or an unconstrained single-ended follow-up.
4. Repeat only this USB segment, then review before extending routing scope.

This trial stops here; no fallback installed or broader routing undertaken.

## Review files

- [Diagnostic board](candidate/routed.kicad_pcb) and matching project/schematic.
- [Unrouted input](candidate/integrated-a500-r5.kicad_pcb).
- [Independent read-back](verification.json), [native DRC/parity](drc.json),
  [router log](route.log), [acceptance record](acceptance.json).
- [Tool setup and fixture qualification](../../../../tools/kicad/krt/README.md).

No fabrication export, upload, order, push or submodule-pin update.
