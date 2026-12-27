# R5 routing continuation from 2c269d3b

Latest recovery checkpoint: **24 open joins**, down from 36.
The intermediate 27-join checkpoint is `48d6dbcf`. This candidate is unfinished
and is not for fabrication. The authoritative PCB is unchanged.

## Retained work

- Connected U1, U71 and U43 supplies while restoring adjacent control signals.
  No power or ground opens remain. U43 uses a local 0.25 mm In2 connection
  between its escape via and the existing supply via near C53. Its bypass-loop
  geometry still requires the final power-layout review; connectivity alone is
  not decoupling sign-off.
- Connected both interleaved J1 data polarities to D2; PC_DP also reaches U2.
- Replaced obstructing CC1/CC2 front sections with local back-layer connections.
- Completed Z_D8, Z_D9, Z_D5, IRQ_OE_N, READ_DRIVE and HI_ACTIVE using conventional via escapes.
- Removed 69 independently checked redundant copper items.
  Each accepted cleanup pass preserved per-net connectivity. Cleanup proposals
  that reopened connections were rejected; partial routes on open nets remain.

| Requirement | Implementation | Verification / remaining condition |
| --- | --- | --- |
| Preserve accepted design | Copper-only import; no placement or schematic edits | 214 footprints, groups, labels and protected original copper unchanged; zero parity findings |
| USB front routing preferred | Local PC_DP connector crossover only; downstream trunk remains front | 4.973 mm B.Cu, two 0.45/0.20 mm through vias; complete shared PC pair still unfinished |
| Local impedance and return path | 0.35 mm isolated bottom microstrip over In2 ground; bounded custom rules | Existing stackup field solver: 44.39 ohms nominal single conductor; 563 reference samples clear; nearby ground stitches join both reference planes |
| Ordinary four-layer assembly | No filled/capped vias, no drill/paste overlap | Native read-back passes; no footprint moved |
| Reject regressions | Native DRC after zone fill and per-net connectivity comparisons | No new clearance/short findings; no previously complete net reopened |

## USB crossover acceptance boundary

The J1 duplicate contacts require a local crossing. PC_DP uses B.Cu only inside
`R5_J1_DP_CROSSOVER`; its two signal vias are allowed only inside their individual
windows. The original front-layer/no-via restrictions still apply elsewhere.
The negative-rule test rejects an injected back track and via outside the windows.
No global USB clearance or width relaxation was made. A bounded front landing at
D2 uses 0.20 mm width and 0.125 mm component-fanout clearance.

The bottom dielectric is the existing symmetric outer stackup: 0.1855 mm,
Er 4.74, 35 um copper, existing solder mask. The existing 2D field solver gives
44.39 ohms for a 0.35 mm single conductor, targeting the 45-ohm odd-mode impedance
of the nominal 90-ohm pair. This models the straight section, not the complete
three-dimensional pad/via transition. The full PC path and its skew cannot be
signed off before the remaining mux branches are complete.

In2 ground is continuous under the bottom section, except the intended signal-via
antipads. Native rules exclude foreign tracks/zones and foreign via antipads from
its reference area. Ground return vias are 1.58 and 1.45 mm from the two signal
vias and contact both In1 and In2 ground. Signal vias traverse F to B without an
unused barrel extension and have at least the checked 0.125 mm drill-to-paste
margin. No filled/capped signal-via process is required.

Manufacturer guidance: [TI TS3USB30E layout recommendations](https://www.ti.com/lit/ds/symlink/ts3usb30e.pdf)
(minimize transitions, preserve reference planes, control via capacitance).
The evidence establishes a practical local crossover, not final USB compliance.
Final pair geometry, skew, return-path review and prototype USB testing remain.

## Verification and outstanding work

[Verification](evidence/verification.json) and
[critical preservation](evidence/critical-preservation.json) record exact counts,
remaining nets and comparisons against 2c269d3b. Existing RP USB, QSPI, core supply,
crystal and ground copper are preserved. In1 contains no signal tracks.

DRC retains 63 dangling-track and 14 dangling-via findings, plus four pre-existing J1 footprint hole-clearance findings, the intentional
U30 library mismatch, and incomplete routing. ERC remains 31 findings;
use the existing [dispositions](../routing-foundation/ERC-DISPOSITIONS.md), which
must be closed or explicitly accepted before fabrication. Zero schematic parity
findings. No electrical or manufacturing sign-off is claimed while opens remain.

Several direct front escapes, local supply alternatives and CC2 autorouting were
rejected. The retained CC2 route was completed with native PNS. The VBUS-via move
was rejected because it encroached on the USB reference reservation. Local native
PNS operations use explicit commit/save and saved endpoint read-back. MCP filled
zones; native pcbnew handled checked vias/copper import because MCP add_via has the
previously documented KiCad enum failure. No router or bridge development.

The remaining **24 joins are seven USB and 17 other signals**. Final native
checks find no clearance, short-circuit, crossing, new hole-spacing or parity
regressions. All 1,446 protected baseline copper items remain unchanged. The RP
USB reference comparison samples 4,458 positions and finds no newly missing
In1 ground (six samples were already absent in the baseline).

Work stopped after the remaining bounded alternatives ceased adding connections:

- D2 PC_DN escape: the existing VBUS via/diagonal and CC2 branch block the direct
  front exit. The tested VBUS move infringed the crossover reference region and
  was reverted. Complete this escape together with those local branches.
- Shared U1/U2 PC/LINK and ESP USB branches: still seven USB joins overall;
  the new connector crossover does not solve mux fan-out or final pair matching.
- U20 A2 and AS terminal escapes: native front routing made no progress toward
  checked off-pad via sites. Back-layer approaches also stopped short. Both
  trial vias and partial routes were discarded. These need coordinated local
  escape rework, not another identical point-to-point retry.
- U44/U46 and control: Z_D3 and AMIGA_D9 retain short front terminal gaps;
  WAIT_SINK remains obstructed at the U93 approach. Native reverse/guided/layer
  alternatives and the final three-net KRT pass completed HI_ACTIVE but not
  WAIT_SINK or Z_D3. Other outstanding nets are listed in verification.json.

These results do not prove physical impossibility and do not require an
architecture change. The next work is coordinated local rip-up of those terminal
escape groups, followed by complete USB matching/reference and power-loop review.
Remaining partial routes are preserved where still useful. Native dangling
warnings alone were not treated as permission to delete required anchors.
No authoritative transfer, fabrication submission or manufacturing sign-off.

## Open these files

- [Candidate project](candidate/integrated-a500-r5.kicad_pro)
- [Candidate PCB](candidate/integrated-a500-r5.kicad_pcb)
- [Board PNG](evidence/routing.png), [USB close-up](evidence/usb-closeup.png),
  [connector crossover](evidence/connector-closeup.png), [RP close-up](evidence/rp-closeup.png)
- [Native DRC](evidence/final-drc.json), [ERC](evidence/erc.json)
- [Crossover reference/manufacturing checks](evidence/crossover-final.json),
  [negative rule test](evidence/rule-negative.json),
  [impedance calculation](evidence/usb-cross-impedance.json)
