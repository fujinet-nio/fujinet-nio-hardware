# FujiNet A500 R6 • Electrical review

**Start from [Host 10](trials/host-10/README.md).** Open [the routed KiCad project](trials/host-10/candidate/integrated-a500-r5.kicad_pro). The inherited R5 filename preserves project associations. The project at the root of R6 is the earlier placement seed.

Keep Host 10 as the reference for zero open joins. Use a fresh copy of its complete candidate directory for changes. The [verification report](trials/host-10/host10-check.json) records zero schematic parity errors, 891 vias and 128 inherited DRC findings. Fabrication approval remains pending.

## Handover

The [Host 09 review](trials/host-09/README.md) covers seven connections. Host 10 carries those forward and completes ACK_REQ, Z_READ and Z_UDS_N. The [electrical measurements](trials/host-10/electrical.json) give the baseline for the next comparison.

**Next task** — trace Z_UDS_N from U43.18 to U20.49 and U64.9 individually. Measure the shared section, branch lengths, layer changes and adjacent ground coverage. Compare with Z_LDS_N. The new UDS section alone runs 174.721 mm through 18 vias. Use the measurements to choose the first local reroute. Check TX_LO_N and WAIT_SINK next.

For each candidate refill zones, reopen in KiCad, require zero opens and parity errors, compare DRC identities and repeat the address, data, control and power checks. Document changes to affected return paths. Preserve J40 geometry, connector access, the antenna keepout, conventional through vias and the two inner ground references.

Review power distribution and decoupling, crystal, QSPI, USB, host timing, mechanical fit and assembly. Resolve the four J1 hole clearances and remaining DRC/ERC findings. Confirm the four-layer stackup and quote against the £100 prototype ceiling before release.

Host 10 PCB SHA-256 from the verification report

`fe0dbb512bb4678e2e1c31ec54d8141aac7543cbe16c1e3dda2dea87990acc33`

<details>
<summary>Historical placement and trial notes, superseded by Host 10</summary>

# R6 status — BOTH TRIALS REVIEWED; AWAITING NEXT SCOPE APPROVAL

Trial 01 checkpoint: `trials/01-long-20261227T170611Z-saboxuhu/checked-project/integrated-a500-r5.kicad_pcb`, committed in 79264627, **75 joins**.
Trial 02 input: b8edca63; completed output: `trials/02-long-20261227T180726Z-fw6xcblg/checked-project/integrated-a500-r5.kicad_pcb`, **92 joins**. Raw project adjacent. The commit containing this status retains the new run and comparison evidence.

Start with [comparative engineering review](trials/02-long-20261227T180726Z-fw6xcblg/REVIEW.md), [side-by-side images](trials/02-long-20261227T180726Z-fw6xcblg/comparison.html), and linked net-by-net changes. Both runs completed normally with the same settings. Trial 02: 28m45s, 505 vias, parity 0, no increased DRC counts. Independent refill/DRC and manufacturing checks agree. No CAD modified by review; root R6, R5, Trial 01 and both placement seeds unchanged.

Trial 02 reduces open host-data nets 14→7, but host data joins only 14→12; RP data joins rise 2→6. Combined data 16→18; control/recovery 12→22. Ground/QSPI complete in both. Trial 02 completes LX but leaves DVDD and introduces VREG_AVDD open. Crystal/flash transitions, buck feedback and power/return geometry remain unqualified. Neither result passes full routability or fabrication acceptance.

RECOMMENDATION: retain Trial 01 as development baseline. Trial 02 is comparative evidence, not a superior whole-board placement. A high-byte-bank hybrid remains hypothetical and is not approved for adoption.

ONE NEXT ACTION: obtain approval for focused engineered critical routing on a copy of Trial 01: RP/main power and local returns, crystal, QSPI and USB before ordinary bus repairs. Preserve useful copper; no third broad trial, automatic merge or authoritative transfer. Both permitted placement experiments are used. Existing J1/U30/ERC/silk dispositions, thermal/stencil/enclosure checks and ≤£100 quotation remain before fabrication.

</details>
