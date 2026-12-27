# R5 directed-routing checkpoint

Continuation of **f00ce2eb**. **Incomplete; not for fabrication.**
Open [the candidate](candidate/integrated-a500-r5.kicad_pro).
Authoritative R5 is unchanged.

| Requirement | Retained result | Outstanding |
|---|---|---|
| Directed local routing | Two 2.275 mm F.Cu, 0.20 mm links across D2, connecting PC_DP pins 1–6 and PC_DN pins 3–4 | **76 joins remain**, down from 78; neither complete USB path is finished |
| Remove redundant copper without losing partial routes | Removed 16 track segments and two vias on otherwise connected signal nets; every previously completed net remains completed | 46 dangling-track and 13 dangling-via findings remain |
| Preserve critical work | Existing RP USB trunk and endpoint geometry, power/ground and QSPI connectivity retained; all placements and groups unchanged | Existing loop, current-path and complete-link electrical validation remains unfinished |
| Ordinary four-layer manufacture | No new vias; 1,258 through vias remain; no filled/capped vias or detected drill intersections with pasted SMD pads | Full DFM and fabrication acceptance remain open |

## Verification and pruning decisions

Native KiCad DRC: **76 unconnected joins**, zero schematic parity findings,
46 dangling tracks, 13 dangling vias, four baseline J1 hole-clearance findings
and the intentional U30 library mismatch. No new short, clearance or crossing
findings. ERC remains **31 findings** with byte-identical schematic files.
MCP audit remains **46 findings**. All 214 footprint positions, pad nets,
orientations, labels and locks are unchanged; groups are unchanged.

The D2 links are short local package connections under the existing fanout
rules, not a claim of controlled impedance for a completed PC USB path.
The [native close-up](evidence/d2-closeup.png) was visually inspected. Pours are
hidden only in that render copy; they remain filled in the actual candidate.

Pruning was checked against per-net native unconnected counts, not just the
total number of DRC findings. The first larger deletion exposed new unconnected
items on BUS_DISABLE, A20_LOW, RP_SWDIO and RP_BOOT_PULL. That trial and its
follow-on pruning were discarded. The retained deletion excludes those nets
and produces **no worsened per-net connectivity** versus the post-D2 board.

- [Accepted pruning](evidence/accepted-pruning.json): the 18 removed items.
- [Remaining classification](evidence/remaining-dangling.json): endpoints on
  incomplete nets are retained as useful partial routes; findings on completed
  or critical nets still need connected-component review before further deletion.
- `prune-1*` and `prune-2*` describe rejected trials, not the saved result.

Deleting a dangling segment can expose the next end of its chain, so removing
18 items reduced the dangling-finding count by four, from 63 to 59. This is not
an assertion that all redundant stubs have been eliminated.

## Concrete routing-control blocker

The existing native PNS bridge selected the correct nets, but neither `follow`
nor `finish` committed any copper for four directed routes: BUS_PERMIT, the two
D2 links and a Z_D7 partial connection. The trial used native single-conductor
routing with shove policy. Repeating it with the candidate's zone fills removed
also committed **zero items**. No zone definition, rule or electrical constraint
was relaxed. Zones were refilled before final validation.

Both D2 links were subsequently added as simple MCP trace touch-ups and passed
independent native DRC. That provides a concrete example of feasible local
geometry which this bridge could not route. It does not diagnose the bridge's
internal cause or establish that all other attempted paths are physically clear.

No further broad autorouting, router research or bridge development was run.
Repeating the same native commands would not be useful progress. Completing the
remaining routes through the requested interactive workflow requires functioning
native bridge or GUI control. This is an operational tooling blocker, not evidence
that the board needs a new architecture or manufacturing process.

Remaining joins include eight on the main 3V3 rail, PC/LINK/ESP USB connections
and bus/control escapes. Ground, 3V3_BUS, RP_DVDD and the QSPI group remain
connected. Final current capacity, regulator/decoupling loops, return paths and
complete USB electrical performance are not accepted.

Evidence: [verification](evidence/verification.json),
[final DRC](evidence/final-drc.json), [ERC](evidence/erc.json),
[MCP audit](evidence/mcp-audit.json), [native routing log](evidence/native-local.log),
[unfilled-zone routing log](evidence/native-unfilled.log).
No candidate transfer or fabrication submission was performed.
