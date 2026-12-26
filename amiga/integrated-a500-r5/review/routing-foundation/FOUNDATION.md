# R5 routing foundation

Baseline hardware commit: `9a1d88f0`. Work is isolated under this review folder.
The starting layout is the manufacturing-label candidate, not a regeneration of
the authoritative PCB. Component placement and the R4-derived circuit remain
unchanged. USB `DM` suffixes become `DN` only to enable native pair recognition.

| Requirement | Implementation | Check / remaining decision |
| --- | --- | --- |
| Preserve the approved layout | No footprint, pad, outline, lock or group moves | Full board-object comparison, normalising only the six net names |
| Physical four-layer basis | Published PCBWay regular four-layer, nominal 1.6 mm, finished 1 oz copper, 70% residual inner-copper selection | Fabricator must confirm the actual construction before release |
| USB impedance geometry | 0.20 mm width / 0.15 mm edge gap on F.Cu over In1 GND | Independent 2D calculation: 91.04 Ω at 5 µm mesh, 91.26 Ω at 2.5 µm |
| Continuous reference | Filled In1 `/GND` plane; non-GND tracks/zones forbidden on In1 | Through-via antipads remain possible elsewhere; protect USB trunk from foreign vias |
| Controlled routing space | Named corridor, fan-out, critical-cell and ground-access areas plus custom rules | Equivalent hard keepout flags during each selected-pair trial |
| ERC closure | Individual dispositions for all 31 baseline findings | Rerun and compare before fabrication; no exclusions added |

## Stackup and impedance

Design source: [PCBWay current stackup table, entry 1](https://www.pcbway.com/multi-layer-laminated-structure.html).
Copper thickness below is **finished** copper, not the table's base foil before
plating. The modelling specification is [stackup.txt](stackup.txt).

| Layer / material | Thickness | Relative permittivity | Role |
| --- | ---: | ---: | --- |
| Front mask | 0.020 mm | 3.8 assumed | Model assumption |
| F.Cu | 0.035 mm | — | USB and other critical signals; local power |
| 7628 RC46 prepreg | 0.1855 mm | 4.74 | USB-to-ground spacing |
| In1.Cu | 0.035 mm | — | Continuous ground reference |
| FR4 core | 1.030 mm | 4.6 | Core |
| In2.Cu | 0.035 mm | — | Later power distribution / ground |
| 7628 RC46 prepreg | 0.1855 mm | 4.74 | Bottom dielectric |
| B.Cu | 0.035 mm | — | Later ordinary signals with reviewed return paths |
| Back mask | 0.020 mm | 3.8 assumed | Model assumption |

The entered model totals 1.581 mm. This is a nominal 1.6 mm fabrication design,
not a request for a new connector thickness. The published construction lists
1.61 mm finished with ±10% thickness tolerance. Coating/plating assumptions
account for part of the difference; obtain the fabricator's final stackup and
confirm the existing socket's thickness fit before release. Do not silently
alter the specified outer dielectric to force a rounded overall thickness.

[calculate_impedance.py](calculate_impedance.py) uses the pinned external
[2D electrostatic solver](https://github.com/PabloSoage/kicad-pcb-routing-tools/blob/0e080ddfaf3833b3b4bcd2acc21182fd9bb23331/sim/field_solver.py),
including its analytic reference checks. [impedance.json](impedance.json) records
mesh convergence and individual thickness, Dk, copper and mask sensitivities.
The model uses 20 µm mask over laminate and 15 µm over trace, Er 3.8; the uniform
KiCad mask entry is an approximation. No-mask impedance is about 96.6 Ω.
Individual sensitivities are **not** a combined manufacturing tolerance analysis.
Specify a 90 Ω differential target with ±10% fabrication acceptance, subject to
the fabricator's controlled-impedance confirmation. Any required dimensional
adjustment must update the class/rules and be rechecked before fabrication.

No arbitrary impedance target is imposed on the low-speed Amiga bus. Its
existing electrical/timing contract still governs loading and routing. Bottom
signals cannot assume an uninterrupted reference across future In2 power splits.

## Rules and reservations

The project contains `USB90_F_In1` for all six USB net pairs. Native custom rules
set 0.20 mm optimal width and 0.15 mm optimal gap, with ±0.005 mm CAD bounds.
These CAD bounds are not copper-etch tolerances. Short, bounded U1 and R22/R23
fan-out areas require whole-segment enclosure and permit 0.15 mm minimum width and wider separation; preferred width
remains 0.20 mm. The selected RP segment has engineering review targets of
8 mm maximum uncoupled length and 2 mm maximum skew. They are layout targets,
not claimed limits of the USB full-speed protocol.

USB is constrained to F.Cu with no vias in this pass. The trunk has 0.6 mm
clearance from other non-pad copper to preserve an isolated-microstrip model;
the bounded fan-outs retain 0.125 mm clearance. Signal-pad escapes necessarily
depart from an ideal uniform transmission line and require visual review.

[constraints.json](constraints.json) records 119 named areas:

- The reviewed west-RP, north-of-flash and resistor-approach corridors, with
  explicit mux and resistor fan-out envelopes.
- Priority for USB in the narrow trunk, including protection against foreign
  through-vias interrupting its reference.
- 106 prospective ground-via/access reservations, collected from accepted
  cluster records. Front-side C42/C43 sites supersede their older placements.
  These are reservations, **not** newly installed vias.
- Owned local cells for the RP regulator and crystal, main buck, host supply,
  hold-up, supervisors and hardware disable. Their own nets can route locally;
  unrelated signal routes cannot consume the reserved area.

The existing antenna exclusion is preserved. No mechanical, connector, card
access or enclosure geometry is altered.

The permanent rules are net-specific. For the two trial copies, equivalent
track/via keepout flags are enabled only where the selected RP pair is forbidden.
This gives both engines the same obstacles without assuming that either fully
implements conditional custom rules. Trial-only flags must be removed before
broader routing; the net-specific rules and area geometry stay in place.

Native KiCad [custom-rule documentation](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#custom_design_rules)
defines width, pair gap, uncoupled-length, skew and conditional disallow checks.
The previous rejected KRT copper was used as a negative test: KiCad detects
gap, skew, uncoupled-length, corridor and reserved-ground-access violations.

## Narrow tool adaptations

- MCP edited the schematic labels, assigned the USB class and created/filled
  the ground plane. Its PCB rename implementation did not recognise the KiCad
  10 syntax; native pcbnew performed the same six net renames instead.
- Hierarchical sheet-pin names were updated through the existing schematic
  library's structured data and serializer because MCP has no sheet-pin rename
  operation. Exported native netlists compare equal after the naming map.
- Native pcbnew adds rule-area geometry. The PNS executable has a small extra
  `stackup` command using native KiCad C++ APIs because Python exposes only an
  opaque stackup pointer. No PCB S-expressions are hand-edited.
- The bridge also exposes a direct native `click` operation to avoid simulated
  cursor-path replay; saved-board verification remains mandatory.
- No routing algorithm, placement generator or component library is replaced.

See [ERC-DISPOSITIONS.md](ERC-DISPOSITIONS.md) for the fabrication ERC record.
