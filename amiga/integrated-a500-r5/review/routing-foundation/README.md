# R5 routing foundation and single-pair comparison

**Review state: foundation prepared; neither R5 routing result accepted.**
Authoritative R5 is unchanged. No component, label, lock, group or outline moved.
No routing scope beyond the U1–R22/R23 USB pair was attempted.

## What is ready

- Physical nominal 1.6 mm, four-layer construction encoded in KiCad; continuous
  filled In1 ground reference. [Foundation specification](FOUNDATION.md) gives
  the manufacturer stackup, model assumptions and fabrication confirmation gate.
- All six USB pairs have a 0.20 mm / 0.15 mm width/gap class. Independent field
  calculation predicts **91.0–91.3 Ω**, targeting 90 Ω differential. This is a
  design model, not a vendor impedance guarantee.
- Native rules constrain width, gap, layer, vias, selected-pair skew/uncoupled
  length, routing corridors, critical power cells and **106 reserved ground-via
  access sites**. Short fan-out exceptions require the entire segment to be
  **enclosed** by a named area; merely intersecting it is insufficient.
- Six negative USB net suffixes changed DM → DN for native KiCad pair matching.
  Native exported netlists verify identical pin-to-net membership after this
  name map. No electrical connection changed.
- All **31 ERC findings have documented dispositions** in
  [ERC-DISPOSITIONS.md](ERC-DISPOSITIONS.md); no exclusions were added.

The starting layout includes the earlier manufacturing-label candidate. Its
label sizes are preserved; this does not transfer that candidate to authoritative
R5 implicitly. See [preservation evidence](verification/foundation-preservation.json).

## Controlled comparison

Endpoints: U1.4 `/RP_DP` → R22.2; U1.6 `/RP_DN` → R23.2.
Both engines received the same prepared board, native rules and equivalent
temporary hard track/via keepouts for this pair. All other copper and placements
were protected. PNS used guided waypoints; KRT used its automatic pair router.
This compares practical outcomes, not identical search algorithms or effort.

| Check | Native PNS fixture | Native PNS R5 | KiCadRoutingTools R5 |
| --- | --- | --- | --- |
| Complete selected pair | Yes | **No** | **No** |
| Saved pair lengths | 95.512 / 92.931 mm | 26.749 / 27.329 mm, partial only | No copper added |
| Width / nominal gap | 0.25 / 0.20 mm | 0.20 / 0.15 mm | Requested 0.20 / 0.15 mm |
| Vias | 0 | 0 | 0 |
| Skew | 2.581 mm, not tuned | 0.580 mm, partial only | Not applicable |
| Native new DRC findings | 0 | 2 dangling track ends | 0 |
| Other geometry / locks preserved | Yes | Yes: 214 footprints, 53 groups | Yes: 214 footprints, 53 groups |
| Schematic parity findings | Fixture has no schematic | 0 | 0 |
| Transfer decision | Qualification evidence only | **Reject** | **Reject** |

The R5 baseline has four J1 locating-hole clearance findings and the intentional
U30 library mismatch. These remain separate fabrication dispositions. Native
DRC caps its displayed airwire list at 499; independent connectivity reports
**736 before and after both attempts**. The filled ground plane accounts for the
reduction from the earlier 755-airwire unrouted baseline; neither router completed
either selected connection.

PNS completed the north-of-flash trunk from the RP resistors, but could not fix
the turn into the west corridor. Earlier opposite-direction attempts also
stopped short. The bridge can print `ok` or exit zero on incomplete routes.
The final saved board, not those messages, determines this rejection. This does
not demonstrate that the placement is unroutable or that KiCad's interactive
router cannot complete it.

KRT found no pair escape under these constraints. Its built-in single-ended
fallback also failed and added no copper. Its command exited zero, so the JSON/
log and saved-board comparison were essential. KRT remains available for later
ordinary signals; the old unconstrained R5 result is not used to dismiss it.
For comparison, the [earlier unconstrained KRT trial](../krt-trial/README.md)
connected both nets at 34.578/38.599 mm, but used inconsistent gaps and crossed
the reserved support/ground-access space. The new native negative test detects
those violations; connection alone is no longer mistaken for acceptance.
Pinned KRT revision: `11c051e590bd8857f9e7ccc4dd5e676f6e7d1a33`.

## Evidence and visual review

| Before | PNS partial result — not accepted |
| --- | --- |
| ![Unrouted corridor](verification/before.svg) | ![Partial PNS pair](verification/pns-partial.svg) |

These are native KiCad SVGs cropped for review. KRT's after-view is identical to
before. Visual inspection confirms the partial pair stops above/left of U21;
it does not reach U1. The saved partial copper has no new clearance, gap or
keepout violations. [Ground-reference sampling](reference-check.json) checks
1,716 points along and ±0.6 mm beside that partial route; all lie over filled In1
ground. This is not a whole-route or fabrication sign-off.

- [PNS DRC](verification/r5-pns-drc.json), [preservation/geometry](verification/r5-pns-verify.json), [log](verification/r5-pns-route.log).
- [KRT DRC](verification/r5-krt-drc.json), [preservation/geometry](verification/r5-krt-verify.json), [log](verification/r5-krt-constrained.log).
- [Foundation DRC](verification/r5-foundation-drc.json), [pin-net/placement preservation](verification/foundation-preservation.json).
- [Negative rule test](verification/negative-drc.json): the previously rejected
  copper violates corridor/ground reservations, coupling/skew and pair-gap rules.
  [negative_test.py](negative_test.py) reproduces the test using existing copper.
- [Native PNS build and fixture qualification](../../../../tools/kicad/pns/README.md).

## Next bounded production step

Use this foundation for **one interactively guided native KiCad PNS completion
of the same pair**, including a deliberate corner-posture choice at the west
turn and local mux fan-out. Keep the same rules, ground reservations and approved
placements. Inspect that turn in the GUI rather than adding another router or
continuing blind headless retries. Accept only after both nets connect, native
DRC has no new geometry findings, and end-to-end coupling/skew/return path and
preservation checks pass. Then review before expanding to other pairs.

No present evidence warrants moving components or reopening the architecture.
If that focused interactive check exposes a genuine geometric conflict, report
the exact clearance and affected pads before proposing any placement change.

`candidate/` is the unrouted foundation. `pns/routed.kicad_pcb` is the rejected
partial evidence; `krt/routed.kicad_pcb` is unchanged from its input. Do not
transfer either routed file to authoritative R5. Temporary hard keepout flags
in engine copies must be removed before broader routing; keep the permanent
net-specific custom rules. No fabrication release or ordering is authorized.
