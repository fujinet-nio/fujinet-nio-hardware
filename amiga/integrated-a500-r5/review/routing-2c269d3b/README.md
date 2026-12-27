# R5 routing continuation from 2c269d3b

Recovery checkpoint: **27 open joins**, down from 36. This candidate is unfinished
and is not for fabrication. The authoritative PCB is unchanged.

## Retained work

- Connected U1 and U71 supplies while restoring adjacent control signals.
- Connected both interleaved J1 data polarities to D2; PC_DP also reaches U2.
- Replaced obstructing CC1/CC2 front sections with local back-layer connections.
- Completed Z_D8, Z_D9, Z_D5 and IRQ_OE_N using conventional via escapes.
- Removed 41 independently checked redundant copper items. Cleanup proposals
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

DRC retains four pre-existing J1 footprint hole-clearance findings, the intentional
U30 library mismatch, and unfinished/dangling copper. ERC remains 31 findings;
use the existing [dispositions](../routing-foundation/ERC-DISPOSITIONS.md), which
must be closed or explicitly accepted before fabrication. Zero schematic parity
findings. No electrical or manufacturing sign-off is claimed while opens remain.

Several direct front escapes, local supply alternatives and CC2 autorouting were
rejected. The retained CC2 route was completed with native PNS. The VBUS-via move
was rejected because it encroached on the USB reference reservation. Local native
PNS operations use explicit commit/save and saved endpoint read-back. MCP filled
zones; native pcbnew handled checked vias/copper import because MCP add_via has the
previously documented KiCad enum failure. No router or bridge development.

Next: complete the remaining supply, shared USB and bus/control escapes, remove
redundant partial branches after their nets connect, and finish full-board
validation. No authoritative transfer or fabrication submission.

## Open these files

- [Candidate project](candidate/integrated-a500-r5.kicad_pro)
- [Candidate PCB](candidate/integrated-a500-r5.kicad_pcb)
- [Board PNG](evidence/routing.png), [USB close-up](evidence/usb-closeup.png),
  [connector crossover](evidence/connector-closeup.png), [RP close-up](evidence/rp-closeup.png)
- [Native DRC](evidence/final-drc.json), [ERC](evidence/erc.json)
- [Crossover reference/manufacturing checks](evidence/crossover-final.json),
  [negative rule test](evidence/rule-negative.json),
  [impedance calculation](evidence/usb-cross-impedance.json)
