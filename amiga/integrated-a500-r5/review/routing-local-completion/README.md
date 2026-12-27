# R5 targeted local-routing checkpoint

Continuation of **f6d4161c**. **Incomplete; not for fabrication.**
Open [the candidate project](candidate/integrated-a500-r5.kicad_pro).
Authoritative R5, schematic connectivity, component placements and groups are unchanged.

| Objective | Result | Remaining acceptance |
|---|---|---|
| Close local power and ground escapes | All GND and 3V3_BUS joins closed; RP_DVDD and QSPI remain connected | Eight main 3V3 joins remain; current capacity and return-path checks are unfinished |
| Complete RP USB endpoint escape | R22/R23-to-U20 copper connected on F.Cu; existing mux-to-resistor pair exactly preserved | Short endpoint fanouts require final USB electrical review; other USB branches remain open |
| Recover ordinary connections | Native unconnected joins **94 → 78** | Remaining connections listed in `evidence/verification.json` and `final-drc.json` |
| Ordinary four-layer manufacture | 1,260 through vias; zero filled/capped vias; zero detected via-drill intersections with pasted SMD pads | Fabricator capability, mask/tenting and complete DFM review still required |
| Preserve design | 214 footprint positions, orientations, pad nets, labels and locks unchanged; groups unchanged; project/rules unchanged | Candidate has not been transferred to authoritative R5 |

## Retained work

- Short off-pad ground taps at U40, U41, U64, U94 and U97, followed by local
  repair of obstructing ordinary signals.
- Local 3V3_BUS taps at U93, U94 and R119, joined through the existing routing.
- RP2350 USB endpoint escapes and revised adjacent core/IO supply taps. The core
  tap near the regulator moved locally; supply pins 65 and 68/69 now have inward
  off-pad escapes. No processor, capacitor or regulator placement changed.
- Selected ordinary-signal routing that survives independent DRC with preserved
  power, QSPI and existing USB copper.
- Two additional 3V3 stitching vias, and removal of 16 orphan copper items with
  no pad/zone anchor in native connectivity. Remaining dangling copper is explicit.

New RP USB endpoint lengths: DP **8.0114 mm**, DN **6.9357 mm**, skew
**1.0757 mm**, F.Cu only, **0.15 mm width** under the existing bounded local
fanout rules. These are short endpoint fanouts, not a claim of uniform 90-ohm
geometry. The original /RP_DP and /RP_DN trunk geometry, widths, layers, UUIDs
and locks are exactly unchanged. These endpoint routes and their nearby supply
returns still need final electrical sign-off together with the complete USB link.

The core and regulator nets being connected does not establish low loop
inductance, acceptable voltage drop or transient response. Those checks remain
open, particularly after the local core-tap change.

## Independent results

[Verification](evidence/verification.json), [native DRC](evidence/final-drc.json),
[ERC](evidence/erc.json), [MCP audit](evidence/mcp-audit.json).

- **78 unconnected joins**, zero schematic/PCB parity findings.
- DRC: four baseline J1 hole-clearance findings, one intentional U30 footprint
  mismatch, **50 dangling tracks and 13 dangling vias**. No additional shorts,
  copper-clearance, crossing or drill-collision findings in the saved candidate.
- ERC: **31 existing findings**; schematic files are byte-identical to baseline.
  Existing dispositions carry forward; this is not a clean ERC result.
- MCP audit: **46 findings**, unchanged from baseline.
- Through vias: 1,251 at 0.45/0.20 mm and nine at 0.60/0.30 mm. No filled/capped
  holes or detected drill intersections with pasted SMD pads.
- Four-layer/project settings and custom rules unchanged. Authoritative PCB hash:
  `51f08ba681685ddbd199e7bb4e1fdf27f17a219cd9151cb8a131cade5c910895`.

[Full-board image](evidence/routing.png) and [RP close-up](evidence/rp-closeup.png)
are native KiCad exports, with **pours hidden in the render-only copy** to expose
routing. The actual candidate retains all four copper pours. The RP close-up was
visually reviewed alongside pad-level DRC. Dense escapes and partial-route ends
remain; these are review images, not fabrication approval.

## Rejected work and stopping point

A bounded rip-up batch offered more connections but also changed copper outside
its selected nets. Its `--swappable-nets` option additionally permitted pin/net
swaps, which are outside this circuit's approved scope. All swapped-net results
were rejected. Only unchanged-pin-net results that passed checks against the
preserved circuit were retained; no pad swaps, schematic changes or unselected
critical-copper changes were accepted. Intermediate merge outputs were also
rejected until net names were mapped correctly between KiCad board objects.

Native PNS was given a short guided LINK-pair attempt using actual mux pads.
It selected the correct nets but committed **zero items**. No bridge or router
code was changed, and no electrical rules were relaxed to force completion.

The final repair batch completed BUS_PERMIT in its trial but fragmented 3V3
further; its own improvement gate rejected the result. It was not retained.
Further retries have therefore stopped rather than consuming more effort on the
same obstructions. Commands and logs are retained as evidence, including rejected
trials; only the matching-stem board in `candidate/` is the selected result.

Remaining work is eight main-rail joins, the PC/LINK/ESP USB branches, and
bus/control connections including local RP2350 and buffer escapes. The ground
and bus-supply connectivity gains are retained, but complete current paths,
regulator/decoupling loops, high-speed return paths and all dangling copper still
need acceptance. These remaining escapes need directed interactive layout work;
repeating broad automatic batches is not supported by these results. No evidence
requires filled/capped signal vias or a fabrication-process upgrade.
