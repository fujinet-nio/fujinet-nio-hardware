# R5 integrated USB/QSPI routing checkpoint

2026-12-26. **Partial review candidate; not accepted routing or fabrication output.**
Authoritative R5 is unchanged. No corridor/rule transfer is authorised by this checkpoint.

## Result

| Requirement | Candidate result | Remaining issue |
|---|---|---|
| USB U1 to R22/R23 | Connected F.Cu pair, 63.242/63.859 mm; skew 0.617 mm; no USB geometry DRC findings | Still substantially longer than the desired 35–39 mm approach |
| QSPI coexistence | SD0, SD1, SD2 and SCLK routed using existing KRT | SD3 and processor-to-flash chip select remain open; escapes need coordinated revision |
| Local supply/ground | Short northern RP decoupler feeds, flash bypass feed, seven GND stitches, local In2 GND patch | Not complete power routing; stitching/reference review still required for final signal topology |
| Preserve unrelated layout | Only six footprints moved/rotated; all 214 footprints, locks and 53 groups retained | Candidate only |
| Independent checks | Five baseline DRC findings; zero schematic parity issues | 499 unconnected DRC items across unfinished board |

## Placement and rules

MCP rotated U1 180 degrees at (30,75.5), with C1 at (27.4,78.5) and R1 at (30,80.5).
U21, C20 and R20 moved west 2 mm together. U20, USB resistors, RP regulator,
crystal and main buck geometry remain unchanged. Coordinates are millimetres.

The old provisional USB corridor and selected local prospective ground-via reservations
were removed in this candidate (see retired-provisional-areas.json). The stackup,
impedance dimensions and remaining mechanical/critical-power restrictions were retained.
Two short USB pad-fanout exceptions were added. Neither these exceptions nor the
remaining inherited routing rules are promoted to authoritative R5.

Existing native KiCad/PNS and KRT performed routing; MCP performed supported placement,
local connections and zone filling. KiCad 10 MCP via creation failed because it references
an unavailable VIATYPE_BLIND_BURIED enum; native KiCad API created the ground vias.
No bridge/tool development was performed.

## Concrete remaining obstruction

At the RP2350 north edge, the current SD0 route runs along approximately y=55.8 mm
and crosses the proposed inward SD3 escape from pin 70 at (42.2,55.1).
The current SD2 escape occupies the proposed chip-select via region around (40.2,56.3).
Attempted additions produced copper conflicts/wrong-net joins; they were rejected and
removed. The saved candidate contains the earlier clean four-net QSPI checkpoint.
The rejected DRC report is retained only as obstruction evidence, not the candidate result.

This is a local escape-topology conflict, not proof that the board cannot fit. Completing
it needs a coordinated replacement of SD0/SD2/SD3/CS escapes, potentially with local
flash/decoupler adjustment. Continuing the same append-only routing attempts is unsuitable.
USB still detours around the flash region; this checkpoint does not demonstrate the
requested short integrated solution. No further routing experiments were performed after
restoring the clean checkpoint.

## Verification and limits

- Native KiCad final DRC: four existing J1 hole-clearance findings and one intentional
  U30 footprint-library mismatch. No new clearance, short, courtyard or USB-pair findings.
- Zero schematic parity findings. Candidate schematics are byte-identical to the routing
  foundation; ERC was not rerun for this copper-only change. The existing ERC dispositions
  remain in ../routing-foundation/ERC-DISPOSITIONS.md.
- Pad nets match the routing foundation. Some names differ from authoritative R5 because
  the foundation renamed USB nets for pair recognition; this candidate adds no netlist change.
- All footprint locks and group memberships match authoritative R5. Detailed read-back:
  evidence/verification.json. Authoritative SHA256:
  51f08ba681685ddbd199e7bb4e1fdf27f17a219cd9151cb8a131cade5c910895.
- RP-side USB beyond R22/R23, the remaining USB branches, complete power distribution and
  most board signals remain unrouted. No signal-integrity or fabrication acceptance claimed.

Open candidate/integrated-a500-r5.kicad_pro in KiCad. Visuals:
[evidence/overview.png](evidence/overview.png) and
[evidence/flash-closeup.png](evidence/flash-closeup.png).
