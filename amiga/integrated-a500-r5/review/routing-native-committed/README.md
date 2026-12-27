# R5 directed native routing after transaction correction

Candidate continues from **08086e12**; authoritative R5 is unchanged.
The [transaction correction](../routing-transaction/README.md) is confirmed.
This checkpoint is incomplete and **not for fabrication**.

| Requirement | Result / evidence | Remaining work |
|---|---|---|
| Saved connectivity | 76 → **75 open joins**; Z_D2 closed | Complete remaining nets |
| Preserve reviewed geometry | All 214 footprints and groups unchanged | No placement changes required here |
| Preserve critical copper | 2,221 existing power/ground/QSPI/USB-related items unchanged, including locks | Routing and electrical acceptance of the completed board |
| Ordinary four-layer manufacture | 1,260 through vias; no filled/capped vias or drill intersections with pasted pads | Final fabrication review |
| Native DRC and parity | No shorts or track-clearance violations; zero schematic parity findings | 47 track and 13 via dangling findings; four existing J1 hole-clearance findings and U30 library mismatch |
| Schematic unchanged | Identical sheets; native ERC retains 31 findings | Existing ERC dispositions remain applicable; final sign-off required |

## Retained and rejected work

Native single-conductor PNS routing closed Z_D2 and added a partial Z_D4 route
with local shove changes. Z_D4 remains open elsewhere. No electrical rules,
stackup or placement were changed.

Rejected attempts are retained as logs, not accepted copper: a CYCLE_OK via
shorted HI_ACTIVE, and a Z_D9 via landed in a pasted U45 pad. Both nets were
restored in full from the input. Initial control/mux attempts and the last data-gap
attempt were not retained. Useful earlier copper remains.

Native copper-only import preserves original object identities and restores
original locks; zones were refilled through MCP. Independent saved-board DRC
and read-back confirm the results above. The MCP geometric audit reports 46
placement/label/boundary observations on the unchanged footprints; it is not a
clean manufacturing sign-off and does not supersede native DRC.

## Review artifacts

- [Candidate PCB](candidate/integrated-a500-r5.kicad_pcb)
- [Native copper close-up](evidence/routing-closeup.png), visually inspected around U44/U46; pours hidden only in the render copy
- [Full native copper render](evidence/routing.svg)
- [Saved-board verification](evidence/verification.json)
- [Protected copper check](evidence/protected-copper.json)
- [Native DRC](evidence/final-drc.json), [ERC](evidence/erc.json), [MCP audit](evidence/mcp-audit.json)

Continue directed routing using explicit commit at each transaction boundary,
actual saved via positions and saved-board connectivity checks. Remaining gaps
and dangling copper require further local routing; the lifecycle fix does not
make those physical obstructions disappear. Complete power/return-path and USB
geometry validation remains necessary before fabrication.
