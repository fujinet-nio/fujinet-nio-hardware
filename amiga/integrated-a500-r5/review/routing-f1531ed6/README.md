# R5 routing continuation from 334bbf5a / f1531ed6

**23 open joins remain, down from 24. This is an unfinished recovery candidate,
not a fabrication release.** The authoritative PCB and all component placements
remain unchanged. The outstanding LESSONS.md edits were committed separately as
`ebe4f00a` before routing work.

Open [candidate/integrated-a500-r5.kicad_pcb](candidate/integrated-a500-r5.kicad_pcb)
in KiCad. Views: [whole board](evidence/routing.png),
[USB/power](evidence/usb-closeup.png), [RP2350](evidence/rp-closeup.png).
The rendered views omit plane fills to expose routing; the saved PCB has filled
zones. Red is front copper, blue back copper, orange In2 signal copper.

## Retained changes

- Coordinated rebuilding of the local Z_D3–Z_D7 buffer escapes reduced Z_D6
  from two joins to one. Previously connected D4/D5 were restored and verified.
- CC2 now crosses locally on B.Cu, freeing the J1/D2 front escape. CC2 remains
  complete. The new PC_DN front prefix stops short of C3; the proposed long
  trunk and C3 movement were rejected.
- Moved one USB ground-return via from (7.2,82) to (5.1,79.9) mm. It still
  joins both ground planes and is 1.524 mm from its signal via. No power via
  moved. The existing PC_DP bottom crossover and RP USB routes are unchanged.
- Added only the bounded `R5_D2_DN_FANOUT` front-pad escape rule: PC_DN,
  x=4.9–8.1/y=79.8–84.1 mm, 0.20 mm nominal width, 0.125 mm local clearance.
  No global USB rule, differential gap, stackup or impedance target changed.
- Removed 32 independently checked redundant copper items. Five proposed
  deletions on AMIGA_D8, WAIT_PENDING and Z_CFGIN_N reopened connections and
  were restored. Partial routes on incomplete nets remain.

## Verification

| Check | Saved candidate result |
| --- | --- |
| Native KiCad DRC after zone fill | 23 joins; no new clearance, short or pair-gap findings |
| Existing DRC findings | Four J1 hole-clearance findings; intentional U30 footprint mismatch |
| Dangling copper | 53 track and 10 via findings; down from 63 and 14 |
| Schematic parity | Zero findings; schematic files unchanged |
| Preservation | 214 front-side footprints; positions, labels, locks and groups unchanged |
| Previously complete nets | None reopened; zero power/ground opens |
| Protected original copper | 1,447 of 1,448 items exact; sole exception is the documented ground-return via |
| RP USB reference | 4,458 samples, no newly missing ground reference |
| Flash chip-select reference | 471 samples, no newly missing reference; baseline gaps remain for final review |
| PC_DP crossover | 563 reference samples clear; ground stitches contact both planes |
| Via construction | 1,374 ordinary through vias; no filled/capped vias; no drill/paste intersections |
| Authoritative PCB | SHA-256 unchanged: `51f08ba681685ddbd199e7bb4e1fdf27f17a219cd9151cb8a131cade5c910895` |

Evidence: [verification](evidence/verification.json),
[preservation](evidence/critical-preservation.json),
[native DRC](evidence/final-drc.json),
[crossover](evidence/crossover-final.json).
The existing crossover impedance assessment is retained: 0.35 mm bottom
microstrip, approximately 44.39 ohms nominal, 4.973 mm long. These checks do not
sign off the incomplete shared USB branches, timing, or the whole-board return
paths. In1 contains no signal tracks.

ERC was not rerun because schematics are unchanged. Its existing 31 findings
remain subject to [the documented dispositions](../routing-foundation/ERC-DISPOSITIONS.md)
before fabrication. Final regulator-loop, power-integrity, full reference-path,
USB skew/impedance, assembly and mechanical checks remain outstanding.

## Rejected work and concrete remaining obstructions

1. **RP north escape / flash chip-select:** an AS route closed connectivity but
   displaced RP_BOOT_N, also the QSPI chip-select. Its new path crossed additional
   ground-reference gaps near (39,56) mm. It was rejected; original AS/BOOT copper
   restored. The [rejected reference scan](evidence/rejected-boot-reference.json)
   is diagnostic evidence, not the retained board. A1/A2/AS need a coordinated
   escape that respects the nearby 3V3 feed, QSPI and reference-plane antipads.
2. **D2 to U2:** the prospective parallel PC_DN trunk at y=77.85 mm conflicts
   with C3 and its power/ground connections. Moving C3 0.4 mm south caused a U3
   courtyard overlap and a ground-via/CC2 short; that change was reverted.
   The U2 inward DN escape stopped at (23.3,76.141), before reaching its intended
   bottom exit. USB needs coordinated local mux/support escape changes, not
   relaxation of clearance or isolation rules.
3. **Buffer/control congestion:** direct and reverse native routes for A23,
   A19, ACK_REQ, AMIGA_D9 and data escapes stopped short. A U44 inward D3 trial
   stopped at (77.9125,94.675). These are observed endpoints, not proof that all
   alternative geometries are impossible. The bounded WAIT_SINK/RUN_MODE_C/
   DATA_DRIVE trial also closed no joins; it encountered IRQ_OE_N and BUS_ARM
   obstructions and restored those nets. No output from that trial was imported.

The remaining joins are **seven USB and sixteen other signals**, individually
listed in verification.json. No additional owner architecture decision is
identified. Further work needs coordinated local escape/adjacent-copper changes
at these three areas; repeating direct endpoint batches is not making useful
progress. Preserve this checkpoint, its completed supply nets and original
flash/USB geometry while doing that work. Do not promote it to authoritative R5.

Native routing used explicit commit/save and saved-geometry validation. MCP
filled zones; native pcbnew handled guarded copper import and checked vias
because of the previously documented MCP add_via enum limitation. No router,
bridge, placement generator or new routing infrastructure was developed.
