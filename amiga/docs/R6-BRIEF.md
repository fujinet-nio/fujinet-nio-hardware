# FujiNet A500 R6 — layout restart and agent handover

Build an affordable, working Amiga 500 sidecar. Milestone 1 tests whether the new placement can be routed. Stop for review after that test.

## Start here

Work in `amiga/integrated-a500-r6/`. On every resume, read `AGENTS.md` and `STATUS.md` there first. Compare Git status and the current candidate with the documented checkpoint. Preserve uncommitted work and resume from the next unfinished action. Never repeat initialisation on an existing R6 project.

On first setup, read `amiga/docs/a500-board-requirements.md` and relevant repository lessons. Create a separate R6 KiCad project from the authoritative R5 electrical baseline. Leave R5 and its candidates untouched. Preserve the schematic, net assignments, footprint identities and associations. Verify parity.

Start unrouted. Remove inherited tracks, vias, placement-specific zones, corridors, reservations, locks and groups from the copy where they encode old layout choices. Retain electrical and mechanical requirements. Verify the ground plane, stackup and design rules before routing.

**Make an early local commit of the clean project and handover notes before layout trials.** If interrupted, another agent must be able to continue from Git alone.

## Design freedom and limits

- Fix only J40, the 86-contact A500 connector. Preserve its exact position, orientation, mating height and clearance. Maintain case fit and keyboard access. Start with the existing outline. Reconsider holes or outline where mechanically justified and document any proposed dimensional change in millimetres.
- Move and rotate all other components. Give microSD and USB-C usable edge access. Place the ESP32 antenna at a suitable edge with the manufacturer’s all-layer keepout. Maintain access to buttons and service headers.
- Use economical four-layer fabrication, continuous ground reference and ordinary through vias. Avoid drills in pasted pads and any need for filled or capped vias. Prefer front-side assembly. £100 is the absolute prototype board ceiling. Record any unverified costs.
- Preserve power integrity, bus timing and protection, return paths, decoupling, regulator, crystal, flash and USB requirements. Check the USB geometry against the intended stackup. Keep historical placement preferences separate from datasheet requirements.
- Review equivalent buffer channels and RP2350 pin assignments if they obstruct routing. Check PIO grouping, timing and firmware implications. Propose electrical changes separately for approval before implementing them.

## Milestone 1 — demonstrate routability

1. Plan the bus from J40 through the buffers to the actual U20 pins. Compare orientations and pin order. Leave room for GPIO exits, local power, QSPI and short USB paths through both muxes. No requirement to centre U20.
2. Place the whole board. Save an unrouted checkpoint. Use existing KiCad MCP, Kelvin, native KiCad and local scripts as appropriate. Let local tools perform repetitive searches. Skip tool research and new infrastructure.
3. Trial-route a disposable copy before freezing any internal placement. Record tool version, command, scope, elapsed time, initial and final open joins, and failures by area. Include evidence of how power, ground and critical signals will fit. Separate excluded nets from failed routes.
4. Refill zones and run native KiCad DRC, schematic parity and existing manufacturing checks. Compare against the clean baseline. Flag dangling copper, return-path risks, untested constraints and access issues. Connectivity alone cannot establish electrical quality.
5. Allow **one initial trial and at most one revised placement trial**. Only run the second if a specific change addresses measured congestion. Use comparable settings. Stop if blocked, with the evidence and next proposed action. No extended repair loops.

R5 checkpoint `40bbfed9` had 19 open joins. Kelvin walkaround and shove closed none of the 15 selected joins on that populated layout. See `e661dbd7` and `f0fc521d`. Use those results to inform placement. They do not establish how Kelvin performs on clean R6.

Commit the best placement, a clear placement image, a trial routing image and a short comparison with remaining risks. Keep trial copper separate. Recommend whether to proceed or revise. Stop before production routing or fabrication.

## Handover at every meaningful checkpoint

Keep these Markdown files short and repository-relative. Link to evidence once. Avoid copying logs or conversation history into the notes.

| File | Maintain |
|---|---|
| AGENTS.md | Reading order, project boundaries, validation and handover rules |
| STATUS.md | Current milestone, candidate path, last validated commit, measurements, unvalidated work, blockers and one concrete next action |
| PLAN.md | Milestones, acceptance criteria and progress |
| DECISIONS.md | Decision, rationale, evidence, mandatory or provisional status and superseded choices |
| LESSONS.md | Trials, observed failures, limits of the evidence and when a retry would be worthwhile |
| TOOLING.md | Versions, local dependencies, exact commands, expected outputs and known limitations |

Update STATUS.md before long runs with the input, command, output location and how to check completion. Update it again after each run. Commit notes alongside meaningful design changes. Keep failed trials distinguishable from validated work. Do not assume access to previous chats or agent memory.
