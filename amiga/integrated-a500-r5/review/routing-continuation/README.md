# R5 routing continuation — review candidate

2026-12-26. **Actual routed copper; incomplete and not for fabrication.**
Continues hardware checkpoint 85968759. Authoritative R5 is unchanged.

Open [candidate/integrated-a500-r5.kicad_pro](candidate/integrated-a500-r5.kicad_pro).
[Routing overview PNG](evidence/routed.png) · [RP/flash close-up PNG](evidence/rp-closeup.png) · [Native vector drawing](evidence/routed.svg)

## Saved result

| Scope | Result / evidence |
|---|---|
| Existing USB U1–R22/R23 | Exact copper preserved, including UUIDs, geometry and locks; approximately 63.24/63.86 mm |
| QSPI as a group | All five clock/data nets plus RP_BOOT_N chip select connected; front/back signal layers |
| Local critical signals | Crystal nets, RP regulator analogue feed, buck feedback/soft-start and switching-node routes added |
| Ordinary routing | 159 of 183 selected nets complete; remaining 24 listed in verification.json |
| Overall connectivity | Native remaining connections reduced from 717 to 420 |
| Copper | 3,026 track segments and 825 vias in final candidate, versus 83 segments and 11 vias at checkpoint |
| Preservation | All 214 footprints, 53 groups, placements, labels, locks, outline and schematic connectivity preserved |
| Independent checks | Five baseline DRC findings, zero parity findings; ERC 31 existing findings |

The router's completion messages were not used as acceptance. Final connectivity is
from native KiCad and the saved board. Native DRC has only the four existing J1
hole-clearance findings and intentional U30 library mismatch. MCP audit reports the
same 46 findings as the checkpoint, with identical content. No exclusions were added.
ERC dispositions remain in ../routing-foundation/ERC-DISPOSITIONS.md.

## Ground reference and critical geometry

In1 remains ground. The local In2 ground patch was replaced by a board-wide ground
zone, respecting existing keepouts, to reference bottom-layer signals. Both inner
layers remain free of signal tracks. Automated return-via placement added 288 GND
vias; one disconnected stitch was removed. Three unused signal-via stubs were also
removed following DRC. Ground pad connections are still incomplete.

QSPI route lengths are approximately SD0 28.15, SD1 11.11, SD2 19.00, SD3 17.81,
SCLK 15.06 and chip-select/support 15.81 mm. Four of those nets use two signal vias
each. The QSPI return-via read-back is recorded separately: nearest ground-via distances
are 0.99–2.98 mm, so this is not a claim that every transition has a return via within
1 mm. Across the board the automatic pass reported 212 signal vias without a clear
new ground-via site within 1 mm. Further return-path review is required, especially
around dense escapes. No high-speed timing or signal-integrity sign-off is claimed.

Visual review of the native front/back composite confirms substantial bus/control
routing and dense escapes around U20 and the buffers. Copper connectivity alone does
not establish a satisfactory final layout or power-delivery network.

## Concrete outstanding blockers and rejected work

1. **Core supply:** RP_DVDD remains split. The router identifies L20.2, C25.1,
   U20.65 and C39.1 among disconnected groups. A coordinated QSPI/core-supply pass
   with via-in-pad prohibited did not complete the core supply and lost QSPI clock
   and SD3 connectivity. That result was rejected, preserving the complete QSPI
   checkpoint. Local pad escapes must be resolved together with decoupling and
   the switching loop before production acceptance.
2. **Manufacturability:** the retained routing includes via-in-pad escapes, notably
   chip-select at R20.2/U21.1 and sites in the general routing. These require filled,
   capped/plated vias or revised escapes; do not fabricate this candidate as ordinary
   unfilled through-via construction. No such manufacturing upgrade is approved here.
   The no-via-in-pad alternative and its failed-net evidence remain in escape.log;
   it was not transferred into the saved candidate.
3. **Power distribution:** the initial QSPI rip-up also routed the entire 3V3 net
   unexpectedly, including under-width sections; all of that unreviewed 3V3 copper
   was removed. A later 0.6 mm supply batch reached its 150-second bound during
   reconciliation and was not promoted. Main rails and local supply/ground loops
   remain incomplete; current capacity, voltage drop and startup operation are not
   validated. The planned input-supply batch did not run after this timeout.
4. **Remaining signals:** 24 of the 183 selected general nets remain incomplete,
   including some bus/control connections. Other USB branches were excluded from
   the ordinary router and remain open. The general batch saved copper before its
   reconciliation process exited with status 143; its saved result was checked
   independently rather than treated as a successful full router run.

## Execution and next engineering work

Existing MCP, native KiCad API/CLI and installed KiCadRoutingTools performed the work.
MCP lacks selective net routing deletion; native API removed the QSPI group and DRC
stubs. No new routing algorithms, bridges or tools were developed. Commands and logs
are in evidence/. Rejected/intermediate PCB copies are not the candidate.

Resolve the core-supply/flash escape cell and the via-in-pad manufacturing constraint
before accepting this as a production routing basis. Then finish current-rated power
and local ground connections, remaining USB branches and the listed signal opens.
The general copper is a useful checkpoint, not a requirement to preserve every track
if it obstructs those higher-priority connections. Do not infer power/ground, USB or
bus timing acceptance from the clean geometry DRC.
