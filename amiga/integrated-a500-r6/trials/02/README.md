# R6 revised-placement Trial 02 — prepared, not routed

Trial 01 remains the comparison baseline: `../01-long-20261227T170611Z-saboxuhu/REVIEW.md` (75 joins, including 14 of 16 host data nets still open). This is the one optional revised-placement trial, prepared from the root **unrouted** R6 board, not its routed result.

| Requirement | Implementation / evidence | Outstanding |
|---|---|---|
| End-to-end data bus | Lower-right TX/RX banks; actual pad map in placement-comparison.json | Owner-run Kelvin test |
| Keep critical RP support intact | Whole cell rigidly rotated 180° and translated; native read-back assertion | Copper/return-path quality still unqualified |
| Mechanical/electrical identity | J40/outline/keepouts/net assignments unchanged; native parity zero | Enclosure and production sign-off |
| Comparable experiment | Same 211 nets, shove, full check, force, 12-hour internal budget; USB excluded | Do not interpret connectivity as electrical acceptance |

## Placement decision
J40 data pads occupy y=87.4–115.34 mm. Previously the low-byte buffers were at y=27/35 mm and the high-byte pair at x=34/42, y=58 mm. Matching the two buffer channel orders alone left long host branches across other circuitry.

U44/U46 are now at (70,105)/(82,105); U45/U47 at (70,93)/(82,93), all 0°. Paired channel orders remain aligned. Host connections enter each pair's central gap from the connector side; RP connections have west-side TX and east-side RX endpoints, so this is **not** a crossing-free bus. The pair spacing provides 6.275 mm between opposing pad centres (12 mm centre spacing), with two outer signal layers available. All parts remain west of the x=87 mm connector component exclusion; its routing allowance is unchanged.

U20 moves from (58,60), 180° to (64,72), 0°. Its data pins face south/east toward the banks. The complete 32-part RP support cell moves rigidly, preserving regulator, crystal, QSPI, decoupling and USB-resistor geometry. U21 is now northwest at (56,60), the regulator northeast, and crystal south. U1 moves to (65,53), above the USB resistors; U2 stays at (36,73). The open region west of the RP cell provides PC/LINK approach space. USB must still be designed as differential pairs; it is not trial-routed.

Seven control cells (U98/U77/U78/U71/U64/U72/U73), U100 and J20 move into vacated space; their local support moves with them. J20's SWD annotation follows. Address buffers U40–U43 stay fixed, as do USB input power, protection supply circuitry, ESP/microSD and mechanical interfaces. Total: 64 footprints repositioned, no electrical remapping. Reference angles are made readable; final silkscreen cleanup is deferred.

## Measured trade-off
Summed net half-perimeter wire length (HPWL), using actual pads on **both** sides:

| Metric, mm | Trial 01 placement | Trial 02 placement |
|---|---:|---:|
| 16 host data nets | 1792.996 | 530.676 |
| 16 RP data nets | 444.100 | 687.062 |
| Combined data | 2237.096 | 1217.738 |
| All Z_/AMIGA_ bus nets | 4637.099 | 4128.884 |

Combined data estimate falls 45.6%; overall bus estimate falls 11.0%. RP-side data grows 54.7%, and non-data bus total grows about 21.3%: this deliberately trades some RP/address-side distance for much better host access. These are branched-net lower bounds, not actual routed lengths or delays. At the new RP location, 90/180/270° alternatives were screened: 270° scores 70.4 mm better on total bus HPWL, but 105.7 mm worse on RP data and points its low-data bank away from the southern buffers. Choose 0° to target the observed data congestion and retain useful USB/flash access. No claim of a global optimum.

## Checks and review boundary
Native refill/DRC: **736 joins, zero tracks/vias, zero parity errors**; no clearance, short, courtyard, keepout or board-edge errors. Remaining counts: 4 inherited J1 hole-clearance, 1 intentional U30 footprint mismatch, 58 silk-overlap, 53 silk-over-copper, 1 silk-edge. ERC remains 31 findings. Identity/J40/outline/four-layer checks pass; all 214 footprints stay front-side. MCP's broad audit also records inherited bounding-box/silk findings (including unchanged U30); native DRC governs actual courtyard/clearance assessment. Root R6, Trial 01 and R5 remain untouched.

Same limitations as Trial 01: power widths and loops, RP_LX/DVDD completion, crystal/QSPI return paths and USB feasibility must be reviewed on the routed result. Placement preservation is not proof that inherited critical geometry is ideal. No routing or production transfer has occurred.

View [placement PNG](placement.png) / [SVG](placement.svg). Open `project/integrated-a500-r5.kicad_pro` in KiCad. Run instructions are in ../../STATUS.md. Compare the resulting host-data opens **and** RP/address/control regressions, not just total joins. Retain both trials even if Trial 02 is worse.
