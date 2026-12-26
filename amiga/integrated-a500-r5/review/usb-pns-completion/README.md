# R5 native USB routing checkpoint — incomplete

**Latest result:** the [bounded individual-conductor attempt](INDIVIDUAL-RESULT.md)
completed both connections, but failed final mux-escape geometry checks.
The original checkpoint below is retained as history. A foundation-only
transfer manifest is now prepared; no copper or foundation has been transferred.

This is a disposable continuation of the routing foundation, **not accepted
copper and not ready for transfer**. Authoritative R5 is unchanged (SHA256
`51f08ba681685ddbd199e7bb4e1fdf27f17a219cd9151cb8a131cade5c910895`).

## Result

Native KiCad 10.0.8 interactive PNS created the resistor-side trunk and a
revised U1 escape. The escape takes both conductors beneath U1, then north,
with P east of N for the intended corridor. An earlier escape had the wrong
ordering; another unnecessarily long escape failed uncoupled-length/skew
checks. Neither is retained in this candidate.

The two ends are still disconnected. Do not infer completion from PNS
`complete` responses, summed lengths, or the absence of clearance findings.

| Independent check | Result |
| --- | --- |
| Non-routing objects, footprint positions, labels, locks and groups | Unchanged against foundation; 214 footprints, 53 groups |
| Unselected copper | Unchanged |
| Native schematic parity, absolute project path | 0 findings |
| Native DRC | 4 dangling ends plus the 5 existing J1/U30 findings |
| New clearance, gap, uncoupled-length or skew findings | 0 on current partial copper |
| True airwires | 736 before and after: neither selected connection completed |
| Current copper lengths P/N | 42.4945 / 43.1970 mm; difference 0.7025 mm; these are not completed path lengths |
| Width / layer / vias | 0.20 mm / F.Cu / 0 |

Evidence: [native DRC](evidence/drc.json),
[preservation and geometry](evidence/preservation.json),
[blocked interactive view](evidence/blocked-gui.png).
The image shows the routing interaction, not a completed or accepted route.

## Bounded diagnosis

- The turn refusal also occurs in native GUI PNS, so it is not established
  as a headless-bridge-only limitation.
- Single-track interactive previews can enter the corridor. Current saved
  copper has no physical-clearance violation. This does not prove every
  proposed corner is geometrically feasible.
- Removing all 116 temporary R5 track/via hard-mask flags did not unblock
  coupled continuation. The named areas and permanent engineering rules
  remain. Original antenna restrictions are unchanged.
- An explicit P/N exception to the foreign-copper clearance rule did not
  solve it. A final isolated test temporarily omitted that rule entirely;
  PNS still added zero tracks. Strict rules were restored and are
  byte-identical to the foundation before final DRC.
- A proposed additional partner-clearance rule was also discarded. No
  electrical target has been relaxed in the saved candidate.

The exact PNS turn-refusal cause remains unresolved. There is no demonstrated
reason to move approved components or widen the corridor. Further blind
retries and source investigations were stopped to bound model usage.
[Final bounded test log](evidence/bounded-diagnostic.log) and
[guided single-track attempt](evidence/guided-trunk.log) record zero additions.
The diagnostic command files remain beside the candidate; the bounded test
log was generated with the foreign-copper rule temporarily absent, whereas
the saved project contains the strict rules.

## Continuation and acceptance

Continue only the missing corridor connection using native PNS guidance;
individual-conductor guidance is an option, but must subsequently satisfy
the same pair geometry. Do not repeat tool qualification or broaden routing.
Accept only after both selected airwires disappear (736 to 734), dangling
ends are removed, strict native DRC/parity passes against baseline, and the
complete copper passes gap/skew, ground-reference and preservation checks.
Review remaining PC/LINK escape access around U1 before accepting this fanout.

No transfer package is marked accepted. No authoritative copper, placement,
schematic or architecture changes were made. Existing ERC dispositions remain
in [ERC-DISPOSITIONS.md](../routing-foundation/ERC-DISPOSITIONS.md); the
schematic is unchanged. Production routing and fabrication remain incomplete.

GUI operations used isolated Xvfb display `:99`; no desktop input was sent.
The separately requested Hyprland KiCad workspace-7 `silent` rule is installed
and syntax/reload checked. KiCad was closed at this checkpoint.
