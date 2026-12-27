# R6 status — BOTH TRIALS REVIEWED; AWAITING NEXT SCOPE APPROVAL

Trial 01 checkpoint: `trials/01-long-20261227T170611Z-saboxuhu/checked-project/integrated-a500-r5.kicad_pcb`, committed in 79264627, **75 joins**.
Trial 02 input: b8edca63; completed output: `trials/02-long-20261227T180726Z-fw6xcblg/checked-project/integrated-a500-r5.kicad_pcb`, **92 joins**. Raw project adjacent. The commit containing this status retains the new run and comparison evidence.

Start with [comparative engineering review](trials/02-long-20261227T180726Z-fw6xcblg/REVIEW.md), [side-by-side images](trials/02-long-20261227T180726Z-fw6xcblg/comparison.html), and linked net-by-net changes. Both runs completed normally with the same settings. Trial 02: 28m45s, 505 vias, parity 0, no increased DRC counts. Independent refill/DRC and manufacturing checks agree. No CAD modified by review; root R6, R5, Trial 01 and both placement seeds unchanged.

Trial 02 reduces open host-data nets 14→7, but host data joins only 14→12; RP data joins rise 2→6. Combined data 16→18; control/recovery 12→22. Ground/QSPI complete in both. Trial 02 completes LX but leaves DVDD and introduces VREG_AVDD open. Crystal/flash transitions, buck feedback and power/return geometry remain unqualified. Neither result passes full routability or fabrication acceptance.

RECOMMENDATION: retain Trial 01 as development baseline. Trial 02 is comparative evidence, not a superior whole-board placement. A high-byte-bank hybrid remains hypothetical and is not approved for adoption.

ONE NEXT ACTION: obtain approval for focused engineered critical routing on a copy of Trial 01: RP/main power and local returns, crystal, QSPI and USB before ordinary bus repairs. Preserve useful copper; no third broad trial, automatic merge or authoritative transfer. Both permitted placement experiments are used. Existing J1/U30/ERC/silk dispositions, thermal/stencil/enclosure checks and ≤£100 quotation remain before fabrication.
