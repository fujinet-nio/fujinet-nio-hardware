# Bounded individual-conductor attempt

**Connected, but rejected for transfer.** One native KiCad GUI PNS attempt
completed the missing conductors individually, without changing placements,
rules, tooling or the existing escapes. No further routing retries were made
after the final validation failure. Authoritative R5 remains unchanged.

| Check | Result |
| --- | --- |
| Selected connectivity | Both complete; true airwires 736 → 734 |
| Dangling ends | 0 |
| Width / layer / vias | 0.20 mm / F.Cu / 0 |
| P / N length | 74.8073 / 76.3590 mm |
| Skew | 1.5517 mm; passes 2 mm limit |
| Native schematic parity | 0 findings |
| Preservation | All 214 footprints, 53 groups, labels, locks and other non-routing objects unchanged; unselected copper unchanged |
| New native DRC findings | Three distinct excessive-gap locations, each reported twice; one uncoupled-length finding |
| Existing findings | Four J1 hole clearances and intentional U30 library mismatch |

## Precise remaining obstruction

There is **no remaining open connection or routing-engine obstruction** in
this candidate. The acceptance blocker is the inherited mux escape near U1:

| Location (board mm) | Actual edge gap | Permitted maximum |
| --- | --- | --- |
| P vertical x=26.275, N vertical x=25.850, beside U1 | 0.225 mm | 0.155 mm |
| P horizontal y=77.025, N horizontal y=77.400, below U1 | 0.175 mm | 0.155 mm |
| Escape transition near x=26.1–26.8, y=71.8–72.6 | 0.475 mm | 0.155 mm |

These segments are not wholly inside the approved mux fanout exception.
Native DRC reports **16.5748 mm uncoupled length**, exceeding **8 mm**.
The earlier partial-board DRC did not report these failures; its apparent
pass must not be treated as acceptance of the completed net. No rule or
fanout boundary was enlarged to hide the failures.

The needed future engineering change is local copper refinement of this
escape to meet the existing gap and uncoupled-length limits. It is not a
request for more router investigation or for component movement. Ground
reference and remaining PC/LINK access still require final acceptance review
after compliant copper exists. Work stopped at the agreed attempt boundary.

Candidate: [individual-attempt project](individual-attempt/integrated-a500-r5.kicad_pro).
Evidence: [native DRC](individual-evidence/drc.json),
[preservation and geometry](individual-evidence/preservation.json),
[KiCad overview](individual-evidence/overview.png).

## Independent foundation transfer prepared

**Transfer on hold following corridor review:** see the
[shorter-path proposal](../usb-path-review/REVIEW.md). Do not promote this
package's provisional corridor/fanout/via restrictions unchanged. Retain its
useful stackup, impedance and validation work separately.

Use the existing [foundation project](../routing-foundation/candidate/integrated-a500-r5.kicad_pro),
**not either USB copper candidate**. Its file hashes and exact project-file
scope are recorded in the
[transfer manifest](individual-evidence/foundation-transfer-manifest.json).
Manifest paths are relative to this report's directory. Transfer is prepared,
not executed or approved by this report.

Fresh checks confirm zero tracks/vias, no temporary R5 hard-mask flags,
214 footprints, 53 groups, only the five baseline DRC findings and zero
schematic-parity findings. Placement and pin-to-net equivalence after the
documented six DM→DN net renames also pass; see
[foundation preservation](individual-evidence/foundation-preservation.json)
and [foundation native DRC](individual-evidence/foundation-drc.json).

The transfer includes the physical stackup, impedance-based netclass,
continuous ground plane, permanent corridor/ground-via/power-cell rules,
and synchronized net-name changes. Copy only manifest-listed project files
to authoritative R5, preserving unrelated documentation and files; compare
destination hashes and repeat native parity/DRC after transfer. Neither
unaccepted copper candidate belongs in that transfer.

Existing [ERC dispositions](../routing-foundation/ERC-DISPOSITIONS.md) remain
applicable. This is a routing foundation, not fabrication approval; stackup
confirmation and final production-routing validation remain outstanding.
