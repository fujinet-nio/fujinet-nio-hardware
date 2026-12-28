# FujiNet A500 R6 • Electrical review

**Start from [Host 10](trials/host-10/README.md).** Open [the routed KiCad project](trials/host-10/candidate/integrated-a500-r5.kicad_pro). The inherited R5 filename preserves project associations. The project at the root of R6 is the earlier placement seed.

Keep Host 10 as the reference for zero open joins. Use a fresh copy of its complete candidate directory for changes. The [verification report](trials/host-10/host10-check.json) records zero schematic parity errors, 891 vias and 128 inherited DRC findings. Fabrication approval remains pending.

See [STATUS.md](STATUS.md) for the next task, validation checks and fabrication gates.

<details>
<summary>Historical placement and trial notes, superseded by Host 10</summary>

> Current: both routing trials reviewed. Trial 01 remains the recommended development baseline. See [STATUS.md](STATUS.md) and [comparison](trials/02-long-20261227T180726Z-fw6xcblg/REVIEW.md). No copper transferred.

> Current status: the owner-run extended Trial 01 completed with **736 → 75 joins**. See [the latest review](trials/01-long-20261227T170611Z-saboxuhu/REVIEW.md) and STATUS.md. The original ten-minute outcome below is historical.

# FujiNet A500 R6 — Milestone 1 review

**Recommendation: do not freeze placement or start production routing. The first routability test is inconclusive.** The clean R6 project and whole-board provisional placement are committed; R5 and every R5 candidate are untouched. Read STATUS.md first when resuming.

Open [the R6 project](integrated-a500-r5.kicad_pro). The inherited basename intentionally preserves schematic project associations; this folder is R6. [Placement image](evidence/placement.png) and [trial-state image](trials/01/trial-state.png) show the saved geometry. The latter has no routed tracks: Kelvin produced no saved copper.

| Requirement | Implementation / result | Outstanding |
|---|---|---|
| Separate electrical baseline | Early commit c6c43fbf; all 214 footprint UUIDs/associations and pad nets retained; parity 0 | Circuit unchanged, not requalified hardware |
| J40 and mechanical limits | Exact socket pads, position/orientation and outline retained; USB, SD and antenna edge locations retained | Enclosure grip/clearance and mating-height qualification |
| Whole-board placement | U20 rotated 180°; address buffers face RP; paired data buffers have matching order; muxes closer; other cells redistributed; only J40 locked | No internal placement frozen |
| Bus topology comparison | Both TX/RX data pairs: 28 ordering inversions → 0; bus HPWL 4008.100 → 4082.795 mm (+1.9%) | Lower crossing pressure does not prove routability |
| Four-layer basis | Existing 0.1855 mm outer dielectric / 35 µm copper model; two filled inner GND references; non-GND inner tracks prohibited | Fabricator stackup/90 Ω confirmation; no final USB copper |
| Initial route trial | Kelvin 0.2.0, 211 non-USB nets including power/GND/QSPI; --shove; 600 s limit; --force for experimental retention; no retry | External timeout at 600.080 s, no report or board saved |
| Connectivity | **736 → 736 full native joins**; no saved track/via additions | DRC list is capped at 499; do not use that as the full count |
| Independent checks | Refill, KiCad 10.0.8 DRC/parity, identity/J40/outline and manufacturing read-back; no changes versus pre-trial placement | No physical routing conclusions can be drawn |
| Affordable manufacturing | All 214 footprints front-side; no added vias or special via processes | £100 absolute ceiling remains unquoted/unverified |

## Test evidence and limits

Exact invocation: [command.json](trials/01/command.json). Selected/excluded nets: [scope.json](trials/01/scope.json). Full read-back: [verification.json](trials/01/verification.json); native findings: [drc.json](trials/01/drc.json); preservation and outcome: [comparison.json](trials/01/comparison.json). stdout/stderr are empty. The optional revised-placement trial was **not used**: no measured routing congestion was returned to justify a particular change. Failure-by-area is unknown; selected/pending nets are not asserted to have failed individually. All twelve USB nets were deliberately excluded, not failed.

Unrouted placement has no pad shorts, pad-clearance or courtyard-overlap findings. Four inherited J1 hole findings and the intentional U30 footprint mismatch remain, plus 61 silkscreen overlaps, 64 silk-over-copper and one silk-edge finding. These labels require cleanup before fabrication. MCP audit additionally reports 29 footprint-bounding overlaps and 10 boundary/keepout issues, mainly around unchanged connector/module keepout extents; its geometry model differs from native courtyard checking. See [audit](evidence/mcp-audit.json); do not treat its success status as clearance sign-off or waive its list automatically. ERC retains 31 findings (one pin-to-pin, thirty undriven), with the unchanged circuit's existing dispositions in ../integrated-a500-r5/review/routing-foundation/ERC-DISPOSITIONS.md.

Local power cells have placement room, both ground planes fill, and critical cells retain relative support geometry, but there is **no routed evidence** that regulator loops, RP core supply/decoupling, QSPI or USB escapes fit correctly. Default 0.20 mm trial power traces are not load-qualified distribution. No return-path or impedance sign-off is claimed. Manufacturing checks found no added via issues because the trial added no vias; existing footprint-internal thermal holes still need final stencil/assembly review. Card/finger access and the £100 prototype cost are unverified.

## Review decision / next action

Retain this as the provisional R6 floorplan and recoverable electrical baseline. At review, agree a test that can return partial routing evidence using the existing tools (for example existing KRT on a disposable staged scope), before choosing another placement change. This would amend the trial plan; it was not run here. Do not repeat initialisation, assume Kelvin timed out because of physical congestion, or blindly rerun the same whole-board pass. No production routing or fabrication performed.

## Approved owner-run continuation
The owner has now approved a duration-only repeat, superseding the recommendation to change tooling first. Run `./run-trial-01-long.sh` from this directory; instructions and resumption procedure are in STATUS.md. It uses the exact pinned Trial 01 placement/scope, retains shove/check settings, allows 12 hours internally and has no external timeout. The agent has not launched routing.

</details>
