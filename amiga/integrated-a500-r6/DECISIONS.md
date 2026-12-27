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

Trial power routes use the inherited Default 0.20 mm track preference (0.45/0.20 mm vias); this is NOT a current-capacity qualification for the 1.2 A main allocation. Review power widths, copper area and regulator/decoupling loop lengths separately. Both inner ground references are reserved; this first trial intentionally tests outer-layer routing capacity rather than solving production power distribution.

Actual pad comparison: each data TX/RX pair changes from 28 ordering inversions to zero. Overall bus HPWL rises from 4008.100 to 4082.795 mm (~1.9%); this is a conscious crossing/order trade-off, not a shorter-total-wire claim. See evidence/bus-comparison.json.

Retained mechanical limits: ESP antenna all-layer exclusion x=-26.75..-5.75, y=6..54 mm; J30 ejected-card envelope x=-10.525..-5.125, y=54.575..65.575 mm. U30/J30 and their artwork are unchanged. The 0.575 mm antenna/card separation is not a validated finger-access allowance. Enclosure walls, push-push travel and grip access remain to be physically checked. Source: ../integrated-a500-r5/review/esp-sd/acceptance.md.

Milestone 1 outcome: retain provisional placement; do not freeze. Trial 01 hit the external 600 s cap with no saved result, so no physical failure area or justified second placement trial can be inferred. A partial-result test plan must be reviewed next.

Superseding the paused trial recommendation: owner approved a duration-only repeat of Trial 01. Pin 22e9d0ea input/scope, preserve shove and checks, set 43200 seconds internally and remove external timeout. Retain raw and separately refilled results; no automatic transfer. Owner executes the standalone script. Unlimited mode was not assumed.

Extended-trial review decision: retain the 75-join experimental result as a worthwhile development checkpoint, not a placement freeze or production transfer. Prioritise RP power/crystal/flash returns and USB space before completing ordinary bus/control nets. No design edits made in review.

## Trial 02 supersedes the next-action recommendation
Owner approved revised placement, not critical routing. Place data banks near J40 lower contacts and rotate/translate the intact RP cell toward them; keep address buffers in place. 64 footprints move; connector exclusion unchanged. Accept increased RP-data/non-data wire estimates in exchange for 45.6% lower combined data HPWL. See trials/02/README.md and placement-comparison.json. Trial 01 remains the immutable comparison; no routed copper transferred.

Trial 02 runner is pinned to b8edca63; exact command equality against the completed Trial 01 run verified after normalising the PCB path. Validation compares against Trial 02 placement DRC, rather than charging intentional placement changes to the router. Review cross-trial outcomes separately.

## Comparative result supersedes Trial 02 readiness
Retain Trial 01 as recommended development baseline: Trial 02 improves high-byte host access but worsens combined data and control completion (92 vs 75 total joins). No hybrid adopted. Next proposed scope is engineered critical routing on a copy, subject to owner approval. See Trial 02 run REVIEW.md.
