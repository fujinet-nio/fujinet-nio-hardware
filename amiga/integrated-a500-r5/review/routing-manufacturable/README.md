# R5 ordinary-fabrication routing checkpoint

Continuation of ff780a58. **Incomplete; not for fabrication.** The authoritative
R5 PCB is unchanged. Open `candidate/integrated-a500-r5.kicad_pro` in KiCad.

## Requirements and outcome

| Requirement | Implementation / check | Outstanding |
|---|---|---|
| Preserve useful copper and placement | Existing RP_DP/RP_DN copper exactly unchanged; all 214 footprints and 53 groups preserved; nonrouting PCB sections unchanged | Candidate requires review before transfer |
| Four layers, ordinary through vias | Both inner ground planes retained; outer 3V3 pours added; 1,227 through vias, no filled/capped vias | Confirm fabricator capability for 0.20 mm finished drill / 0.45 mm pad; current and return-path acceptance remains open |
| Avoid solder-wicking signal via-in-pad | Removed/rebuilt offending fanouts; final drill/pasted-SMD-pad intersection census is zero | Fabrication solder-mask/tenting review still required |
| Complete critical connections | RP_DVDD, six QSPI signals, RP_LX, crystal nets and BUCK_SW connected by native connectivity check | Connectivity alone does not accept regulator loops, power capacity or SI |
| Complete board | Native unconnected joins reduced from 420 to 94 | Remaining USB, supply/ground and ordinary nets below |

## Copper changes

Ground routing and local via repair were followed by a bounded rebuild of the
RP2350 escape cell. This removed 333 copper items across 48 affected nets, then
routed core power, the complete QSPI group and interrupted ordinary signals in
that order. Existing USB copper and crystal/regulator placement were preserved.
No footprint positions, groups or schematic connections changed.

Removed 87 prospective ground-via reservation areas and their matching rules;
actual ground connections now replace those tentative reservations. Permanent
mechanical, antenna and critical-circuit exclusions remain. Added provisional
short USB fanout rule areas at the connector, muxes and processor endpoints.
These permit local pad geometry; they do not constitute acceptance of the
remaining USB routes or change the preserved trunk pair.

Added F.Cu and B.Cu 3V3 pours while retaining the inner ground planes. Some supply
and ground islands remain disconnected. The short ESP32-to-R30/R31 USB fanouts
are connected (approximately 2.44/2.47 mm), but the complete ESP USB path is not.
The router's same-net pad-clearance preference is now 0.1 mm; the independent
via/paste census is still required because routing-tool preferences alone did
not reliably prevent prohibited vias.

## Independent verification

See `evidence/verification.json`, `final-drc.json`, `erc.json` and
`remaining-critical-connections.json` for machine-readable results.

- Native KiCad: **94 unconnected joins**, zero schematic-parity findings.
- DRC: four existing J1 hole-clearance findings, one intentional U30 library
  mismatch, **44 dangling tracks and 13 dangling vias**. No additional shorts,
  clearance or crossing findings in the saved candidate.
- ERC: 31 findings remain; schematics are byte-identical to baseline. Existing
  dispositions carry forward; this is not a clean ERC result.
- MCP audit: 46 findings; structured result identical to the baseline audit.
- 4,687 track segments; 1,218 through vias at 0.45/0.20 mm and nine at
  0.60/0.30 mm. No filled/capped vias or detected via-drill intersections with
  pasted SMD pads.
- Authoritative PCB SHA256 remains
  `51f08ba681685ddbd199e7bb4e1fdf27f17a219cd9151cb8a131cade5c910895`.

Full-board and RP close-up native KiCad exports were visually inspected:
[`routing.png`](evidence/routing.png),
[`rp-closeup.png`](evidence/rp-closeup.png).
**Pours are hidden in these render-only views** so individual traces remain
visible. The candidate itself retains its copper pours. The views show dense
RP/control escapes and numerous partial-route ends; they are not a completed
production layout.

## Remaining work and why routing stopped

The remaining 94 joins include nine on 3V3, three on 3V3_BUS and five on GND,
plus PC/LINK/ESP/RP endpoint USB branches and bus/control signals. Four USB
pair sections remain incomplete. Exact endpoints are in the evidence files.

Bounded coupled and individual routing attempts failed to complete the other
USB branches: the existing tools reported endpoint fanout/no-escape failures
or rejected electrically short paths. Native PNS produced no accepted copper
on the attempted branches. This does **not** establish physical unroutability.
Additional general/power batches ceased useful progress, so no further retries
or tooling changes were undertaken.

An aggressive dangling-stub cleanup increased unconnected joins from 94 to 104;
it was rejected in full. The saved candidate restores the better-connected
`esp-repair` snapshot, retaining explicit dangling-route findings. The
`stub-cleanup.json` evidence describes the rejected experiment, not this board.

Next work should resolve the remaining USB endpoint escapes and local supply /
ground taps as integrated local routing, then close the listed ordinary joins.
Do not repeat blind whole-board batches. Validate current paths and voltage
drop through narrow power sections and pours, regulator/decoupling loop geometry,
crystal and QSPI routing, and reference/return coverage at signal transitions.
Connected nets are not yet signed off for those electrical properties.

Ordinary through-via construction remains viable in this checkpoint: avoiding
pasted-pad holes did not require a wholesale layout restart. There is no evidence
here justifying filled/capped signal vias or a more expensive process. The high
via count and unfinished power paths still merit manufacturability review before
any fabrication export. No authoritative transfer or fabrication submission was
performed.
