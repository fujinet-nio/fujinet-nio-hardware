# R5 routing tooling research

**Follow-up:** the approved trial is now recorded in
[KRT installation and qualification](krt/README.md). The fixture passed; the
R5 USB trial is rejected for transfer. The research-stage status below is
historical, not the current installation status.

2026-12-26. Research and source inspection only: no software installed, no MCP
registration changed, and no CAD modified. New routing engines have **not** been
executed or qualified locally. Native `kicad-cli version` now reports **10.0.8**
on Linux x86_64; the older setup record says 10.0.7.

## Recommendation

First qualify **KiCadRoutingTools 0.25.0** on disposable fixtures, then one R5 USB
pair. Keep the existing MCP for its established CAD operations; use the routing
tool's CLI as the execution bridge. A second general-purpose MCP is not needed
just to invoke a router. Do not run its whole-board autoroute/placement pipeline.

Keep **pns_drive** as the fallback for routes needing KiCad's native coupled-pair
fan-out, walkaround/shove or tuning. It requires an isolated build, but allows
the agent to drive the engine without asking the user to route manually.

| Tool | Relevant capability actually inspected | Decision |
| --- | --- | --- |
| [KiCadRoutingTools](https://github.com/drandyhaas/KiCadRoutingTools) | KiCad 9/10 CLI and plugin; selected nets; pose-based A* coupled-pair paths, pad escapes, multipoint pairs and vias; Linux x86_64 Rust binaries or source build | Best first qualification candidate. Distinct routing engine, not KiCad PNS. |
| [pns_drive](https://github.com/PabloSoage/kicad-pcb-routing-tools/tree/0e080ddfaf3833b3b4bcd2acc21182fd9bb23331/layout/pnsdrive) | C++ driver links KiCad PNS; single/pair routing, walk/shove policies, layer transitions and tuning; native KiCad board load/save | Strong native-engine fallback. Not an MCP server or ready-made installed plugin. |
| [kicad-mcp-pro coupled routing](https://github.com/oaslananka/kicad-mcp-pro/blob/f7151a9166f75e544c83c3cbd49c1e8139a6b7ae/src/kicad_mcp/tools/routing_coupled_pair.py) | Live IPC preview/apply, named pad endpoints, joint DRC preflight and one undo; bounded H/V/45 coupled planner | Closest inspected MCP-only option. Its own planner has restricted endpoint alignment/fan-out, not general PNS. Not the first choice for our complete mux path. |
| [open-kicad-mcp implementation](https://github.com/matthewellis/open-kicad-mcp/blob/27a8775c7dc6d9e9cd54bf1bc04549a0ad9473a5/src/open_kicad_mcp/tools/routing/tracks.py#L203) | Its differential operation makes two offset straight segments | Does not solve this routing gap. |
| [kicad-agentic-mcp capability matrix](https://github.com/nevenfo/kicad-agentic-mcp/blob/agentic/main/docs/capability-matrix.md) | Explicitly distinguishes straight pair creation from GUI-only interactive push-and-shove; stackup write also unavailable through current IPC | Useful transaction/control features, but not a routing-engine replacement. |

The last two demonstrate why a tool named `route_differential_pair` is not
sufficient evidence of a usable pair router.

## First-trial controls

KiCadRoutingTools inspected revision:
`11c051e590bd8857f9e7ccc4dd5e676f6e7d1a33` (VERSION 0.25.0).
Use an isolated environment and pin the source and matching Rust engine.
Its [pair documentation](https://github.com/drandyhaas/KiCadRoutingTools/blob/11c051e590bd8857f9e7ccc4dd5e676f6e7d1a33/docs/differential-pairs.md)
recognizes our DP/DM names. It can also defer failed/short pair legs to
single-ended routing: completion alone is not acceptance of coupling.

The [configuration](https://github.com/drandyhaas/KiCadRoutingTools/blob/11c051e590bd8857f9e7ccc4dd5e676f6e7d1a33/docs/configuration.md)
documents default rule relaxation and project-rule writeback. Initial trial:
explicit net names and signal layers; `--no-fix-drc-settings`,
`--escalation off`, `--strict-sizes`, a fixed fabrication tier and
`--max-ripup 0`; no polarity/target swaps. Verify these options against the
pinned executable before running. Even escalation-off allows limited pad-entry
necking, so inspect delivered widths rather than assuming that switch proves
constant impedance. Do not automatically follow a deferred pair with the
single-ended router.

Its [output writer](https://github.com/drandyhaas/KiCadRoutingTools/blob/11c051e590bd8857f9e7ccc4dd5e676f6e7d1a33/py_router/output_writer.py)
also performs content cleanup, including copper text/graphics and zero-length
outline segments. Selected-net scope therefore does not prove preservation of
everything else. Compare footprint/pad identities, placements, groups, locks,
outline, graphics, rules and all unselected copper before accepting output.

## Native-engine fallback

`pns_drive` is built inside a KiCad **10.0.8 source tree**, matching the installed
version, without replacing the installed KiCad. The documented build uses
Apptainer, which is not currently present; Docker/Podman are available, but
adapting that build remains work. Inspect only the native driver for adoption;
do not import the repository's board-specific placement/text-editing pipeline.

The [driver source](https://github.com/PabloSoage/kicad-pcb-routing-tools/blob/0e080ddfaf3833b3b4bcd2acc21182fd9bb23331/layout/pnsdrive/pns_drive.cpp)
uses `PNS::ROUTER` and native board I/O, with DRC violations initially disabled.
Use walkaround initially to preserve surrounding copper. Check process status
and connectivity independently: the supplied shell wrapper pipes output through
grep without pipefail, so its exit status alone is not trustworthy.

KiCad's [documented pair naming](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#routing_differential_pairs)
uses P/N or +/- suffixes. Native PNS may require schematic-consistent renaming
of our DP/DM nets; test recognition first. KRT explicitly supports DP/DM.

## Acceptance before touching R5

1. A pair fixture with unequal pad spacing, a bend and an obstacle; an unrelated
   locked trace and footprint must remain unchanged. Include a keepout.
2. Prove genuine connections to all intended pads, pair width/gap, coupling and
   skew; reject unintended single-ended fallback, rule changes or geometry drift.
3. Native KiCad DRC/read-back, then the same checks on one disposable R5 USB
   segment with the actual stackup/rules. Report failure rather than relaxing rules.
4. Only after that success, qualify selected ordinary nets and preservation of
   already-reviewed copper. One CAD writer at a time.

Power switching loops, return paths, supervisor/hold-up routing and USB branch
topology still need explicit engineering review. These tools can execute the
layout; neither a zero-DRC result nor router completion establishes those facts.
