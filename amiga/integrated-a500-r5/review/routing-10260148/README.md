# R5 routing continuation from 10260148

**60 → 36 open joins: 24 joins closed (40%).** Multiple successive native PNS
and small, selected-net KRT batches were executed in this session. Recovery
checkpoint `1509e88a` was followed by further routing. Authoritative R5 remains
unchanged. **This candidate is incomplete and not for fabrication.**

## Accepted copper and checks

| Requirement | Result and evidence | Outstanding |
|---|---|---|
| Address/data completion | Z_A10/A12/A13/A14/A17/A18 and Z_D1/D4/D11/D15 are now connected | Remaining escapes in the machine-readable inventory |
| Control/buffer completion | HOST_RESET_N, AMIGA_D1, TX_HI_N, RX_HI_N, RP_RUN_C, AMIGA_AS_N and Z_READ completed; both CYCLE_OK joins completed | Other control and buffer gaps remain |
| Power distribution | Main 3V3 opens reduced from six to three; accepted new KRT power branches widened to 0.20 mm where necessary and rechecked | U1.10, U71.14 and U43.20 supply access remains incomplete |
| USB | Both sets of duplicate USB-C data contacts connected; existing RP USB route unchanged | Ten remaining joins across PC, LINK and ESP USB nets; no USB sign-off |
| Preserve useful work | All 1,450 protected original copper items unchanged, including locks; all 214 footprint positions, labels, pad nets, locks and groups unchanged | No placement changes made |
| Ordinary four-layer manufacture | 1,356 through vias: 1,347 at 0.45/0.20 mm and nine existing 0.60/0.30 mm; zero drill intersections with pasted pads; none filled/capped | Final manufacturing review follows completed routing |
| Reference/rules | No non-ground tracks on In1; GND has no open joins; project and custom rules retained | Final return-path and signal/power integrity review remains required |
| Remove redundant copper | Removed 11 specifically reviewed HOST_RESET_N/Z_D15 branch tracks, totalling 20.175 mm; both nets remain connected | Other partial routes and dangling tails remain |

Ordinary-signal attempts used the existing 0.125 mm board minimum where the
0.15 mm attempts stalled. The narrower final supply-neck experiment completed
nothing and was discarded. It did not change the retained power distribution.
No schematic, architecture, placement, router implementation or electrical-rule
change was made.

## Independent saved-board verification

- Native KiCad DRC with schematic parity: **36 open joins, zero parity findings**.
- No shorts, track-clearance, track-width, track-crossing or hole-to-hole findings.
- Existing four J1 hole-clearance findings and intentional U30 library mismatch remain.
- **64 track-dangling and 17 via-dangling findings** remain, versus 68/20 at the input.
  This is not a DRC-clean board. Partial routes were not represented as completed nets.
- Native ERC: **31 existing findings**, on byte-identical schematics. Existing
  [ERC dispositions](../routing-foundation/ERC-DISPOSITIONS.md) remain applicable;
  disposition is not a waiver of the final fabrication gate.
- No net has more open joins than the input. Checks also compare protected copper,
  footprint geometry, groups, locks and via/paste intersections.
- Authoritative PCB SHA256 remains
  `51f08ba681685ddbd199e7bb4e1fdf27f17a219cd9151cb8a131cade5c910895`.
- Native full-board and RP/USB close-up renders were inspected. Pours are hidden
  only in the render copy; the routed candidate retains its filled zones.

## Rejected attempts and stopping point

The early data-only KRT batch that split 3V3 connectivity was rejected. The
subsequent power/data batch closed Z_D15 while repairing power connectivity.
A later KRT report suspected another power split, but copper-only import into
the preserved project followed by native refill/DRC showed unchanged 3V3
connectivity and accepted Z_A10/A12 completion. Native saved-board checks,
not the router's summary or exit code, determine acceptance.

Two later selected-net batches (remaining hardware controls and buffer-side
D8/D9 gaps) produced no additional completed connections. A final local rip-up
of only the 32 incomplete Z_D3/D6/D7 copper items exhausted its 90-second bound
without a verified replacement; none of that trial was imported. The last native
supply-neck pass also closed nothing and was reverted. No failed trial replaced
the accepted candidate. Earlier trial vias with clearance/paste problems were
rejected; final checks find no such introduced defects.

Native PNS commands commit before saving and use committed geometry for subsequent
legs. MCP's `add_via` fails on a KiCad 10 enum mismatch; checked via sites were
instantiated using native pcbnew instead. Selective native copper import/removal
preserves the rest of the project. No bridge or routing-tool changes were made.

Work stopped under the requested **no-further-useful-progress** condition after
these bounded alternatives, not at the intermediate successful checkpoints.
The remaining 36 joins comprise **3 power, 10 USB and 23 other signal joins**.
See the exact nets in [verification.json](evidence/verification.json).

The next productive work is focused local escape planning, rather than replaying
the same routing batches:

1. Resolve U1/U71/U43 supply access alongside their adjacent signal escapes.
2. Resolve the interleaved J1 data contacts and shared U1/U2 PC/LINK fan-out as
   complete USB groups. The retained rules prohibit USB vias and non-front-layer
   USB routing; no exception has been introduced. Any proposed crossover must
   explicitly preserve impedance, return paths and assembly requirements. The
   current result does not prove these routes physically impossible.
3. Rework the remaining RP/buffer and control terminal escapes locally, preserving
   the now-connected buses. Complete/trim the residual partial copper, then repeat
   full connectivity, DRC, ERC-disposition and return-path validation.

No new architecture decision, fabrication submission or further tooling research
is proposed. The authoritative PCB must stay unchanged until a completed candidate
has been reviewed.

## Files to open

- [Candidate KiCad project](candidate/integrated-a500-r5.kicad_pro)
- [Candidate PCB](candidate/integrated-a500-r5.kicad_pcb)
- [Full-board PNG](evidence/routing.png), [RP close-up](evidence/rp-closeup.png),
  [USB close-up](evidence/usb-closeup.png)
- [Native SVG](evidence/routing.svg): F.Cu red, B.Cu blue, In2 orange
- [Verification and remaining nets](evidence/verification.json)
- [Critical preservation/per-net progress](evidence/critical-preservation.json)
- [Native DRC](evidence/final-drc.json), [ERC](evidence/erc.json)
- [Removed tail geometry](evidence/trimmed-tails.json)

Selected batch logs, router summaries and native command files are retained in
`evidence/`. A timeout or an engine's `accept` message is not a connectivity pass.
