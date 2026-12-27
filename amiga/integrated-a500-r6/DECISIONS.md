# R6 decisions
| Decision | Status / rationale | Evidence |
|---|---|---|
| R5 circuit and net identities preserved | Mandatory; layout restart only | ../docs/R6-BRIEF.md |
| Keep inherited project basename inside R6 | Provisional file organisation; prevents accidental schematic-instance reassociation | AGENTS.md |
| Only J40 fixed; retain original outline | Mandatory initial geometry; no dimensional changes proposed | evidence/source.json |
| In1 and In2 ground; signal routing on outer layers | Provisional four-layer plan; avoids reference splits | Native rules and zones |
| Stackup 0.1855 mm outer dielectrics, 35 µm copper | Provisional fabricator basis; 0.20/0.15 USB pair about 91 ohms from existing model | ../integrated-a500-r5/review/routing-foundation/FOUNDATION.md |
| No old corridor or via reservations | Old layout preferences not electrical requirements | ../docs/R6-BRIEF.md |
| Prototype total ≤£100 | Mandatory ceiling; NOT QUOTED or verified | Owner brief |

## Initial floorplan
U20 at (58,60), 180 degrees, sends address pins toward the east buffers. The pad-based Manhattan comparison for this floorplan scores RP angles 0/90/180/270 at 6592.58/6390.79/5947.80/6215.98 mm with individually minimized buffer angles; it is a placement heuristic, not a routing proof. Data TX/RX pairs use matching channel order: U44/U46 at 270 degrees and U45/U47 at 0 degrees. This deliberately overrides some independent distance minima to avoid reversed paired-bus ordering. No pin/channel swaps. See evidence/orientation-comparison.json.

USB-C, ESP antenna and microSD retain proven edge-access placement; service headers moved and remain provisional. USB muxes moved to (46,73)/(36,73). RP support was rigidly rotated; flash bypass and USB resistors then placed with pad/courtyard clearance. Core regulator/crystal cells retained their relative geometry; routing is not signed off. Power and control cells occupy separate lower and upper bands. J40 and outline unchanged; no board extension proposed.

Trial 01 excludes the twelve USB nets rather than treating them as unqualified single-ended routing. It includes power, GND, QSPI and all other open nets. This will test broad bus routability but cannot alone pass the USB criterion. Native ground-reference rules forbid non-GND inner-layer tracks. --force explicitly preserves any invalid experimental copper for review; native validation governs acceptance.
