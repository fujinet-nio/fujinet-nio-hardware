# R5 directed routing checkpoint — 75 to 60 open joins

Continues from **7b375b2f**. The saved candidate closes **15 joins (20%)**.
Authoritative R5 is unchanged. **This remains an incomplete routing candidate,
not for fabrication.** No placement, architecture, electrical-rule or router-code
changes were made.

## Accepted work

| Requirement | Implementation and verification | Still outstanding |
|---|---|---|
| Complete directed connections | AMIGA_A1, BUS_PERMIT, BUS_READY_C, Z_A3/A4/A9/A15/A20/A21, Z_D0 and RP_SWCLK now have no open joins | 60 joins across 44 nets |
| Continue multipart nets | One join each closed on Z_READ and Z_D7 | One join remains on each |
| Power distribution | 3V3 joins reduced from 8 to 6; added U98 and RP I/O supply taps; restored the RP I/O supply connection affected by signal escapes | Six 3V3 connections/islands remain; distribution is not signed off |
| Use committed geometry | Read back saved via positions and connected copper components; subsequent In2 routes used those endpoints, with endpoint vias temporarily locked | Several dense escapes still stop short; logs are not connectivity acceptance |
| Preserve critical routing | All 1,450 original checked USB, QSPI, GND, 3V3_BUS, RP core-regulator/crystal and buck copper items unchanged, including locks | Main 3V3 additions and local signal shove changes are intentional |
| Preserve mechanical/assembly constraints | All 214 footprints remain front-side; positions, labels, pad nets and groups unchanged; no drill intersects a pasted pad | Final enclosure/fabrication review remains separate |
| Four-layer manufacture | 31 additional through vias, all 0.45/0.20 mm; 1,291 total through vias; no filled/capped vias; rules and stackup retained | Final manufacturing review after routing completion |

The new RP2350 supply work concerns **3V3 I/O power**, not its 1.1 V core
regulator. Existing RP_DVDD and regulator/crystal copper is preserved. A short
IRQ_REQ detour on B.Cu clears the new supply tap; IRQ_REQ remains fully connected.
A short In2 supply connection joins that tap to the existing 3V3 network.

In2 carries ordinary signals over the In1 ground reference. No non-ground tracks
were added to In1, and GND has no reported open joins. This preserves the reference
strategy; it is not a completed-board signal-integrity or power-integrity sign-off.
Existing USB copper is unchanged; remaining USB paths were not routed in this batch.

## Independent saved-board checks

- Native KiCad DRC with schematic parity: **60 open joins, zero parity findings**.
- No shorts, track-clearance, track-crossing or hole-to-hole violations.
- Existing four J1 hole-clearance findings and intentional U30 library mismatch remain.
- **68 track-dangling and 20 via-dangling findings remain**, versus 47/13 at the input.
  Partial escapes account for additional unfinished copper; this is not a DRC-clean board.
- Native ERC: the same **31 findings** on byte-identical schematics; see the existing
  [ERC dispositions](../routing-foundation/ERC-DISPOSITIONS.md).
- No net's open-join count increased. The temporary new RP I/O supply separation
  was explicitly reconnected, rather than hidden by the overall count improvement.
- Authoritative PCB SHA256 remains
  `51f08ba681685ddbd199e7bb4e1fdf27f17a219cd9151cb8a131cade5c910895`.

## Rejected changes and cleanup boundary

A batch that completed Z_A9 but split two 3V3 pour connections was rejected;
Z_A9 was subsequently routed separately. Proposed vias touching pasted pads,
a too-close same-net drill and a supply-via/IRQ conflict were removed or repaired
before acceptance. Final independent checks find none of those defects.

Whole-item dangling cleanup was also rejected: a track can have a dangling end
while carrying useful branches along its length. All 38 removed items were restored.
The final conservative cleanup removed zero further items. The retained findings
need native tail trimming or completion of their associated routes, not blind
whole-track deletion. Rejected cleanup evidence is under `evidence/rejected/`.

## Review and continuation

- [Open this candidate PCB](candidate/integrated-a500-r5.kicad_pcb)
- [Full-board PNG](evidence/routing.png), [RP2350 close-up PNG](evidence/rp-closeup.png)
- [Native SVG](evidence/routing.svg): F.Cu red, B.Cu blue, In2 orange; pours hidden
  only in the render copy. The RP close-up was visually inspected.
- [Read-back and remaining nets](evidence/verification.json)
- [Critical preservation and per-net progress](evidence/critical-preservation.json)
- [Native DRC](evidence/final-drc.json), [ERC](evidence/erc.json)
- [Committed endpoints used for local joins](evidence/cluster-endpoints.json)

Next work is local completion from this saved geometry: remaining RP/bus escapes,
control-logic connections, six 3V3 links and outstanding USB paths, with careful
branch-tail trimming. A bounded repeat on the residual Z_A13 In2 gap (about
0.825 mm between saved ends near x=31.5–32.1, y=60.0–60.6) added no copper;
it requires local clearance resolution/rip-up rather than replaying the same move.
Other partial routes remain useful starting points but are not completed connections.
No new architecture decision or router investigation is requested.
