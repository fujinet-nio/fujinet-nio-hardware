# R5 manufacturing preparation and critical-routing handoff

2026-12-26. Baseline: hardware `c5c7c840`. **Preparation candidate only;
critical routing has not started. Not for fabrication.**

Open [the candidate project](candidate/integrated-a500-r5.kicad_pro).
The authoritative R5, R4 and passive breakout are unchanged. This candidate
contains the complete project and local libraries; it is not a generated PCB.

## Completed

- Raised all 214 references to 0.8 mm high, 0.6 mm wide, 0.15 mm stroke.
  Adjusted local reference positions where necessary, including the RP2350
  support parts and H1/H2 labels previously outside the outline. All references
  remain visible on F.SilkS. LED legend strokes are now 0.15 mm too.
- Used MCP for text edits. Its square-only text-size parameter cannot express
  the selected aspect ratio; native KiCad `SetTextSize` supplied only that
  missing operation. No footprint, pad or routing geometry was edited.
- Independently checked pad nets, footprint identities/positions/orientations,
  locks, all 53 groups, schematic/project files and board graphic positions.
  All 214 footprints remain front-side. No schematic or circuit changes.
- Examined J1 against GCT's actual drawing and checked the installed routing
  implementation before attempting any autoroute.

Visual review: [overview](overview.svg), [RP2350 close-up](rp-closeup.svg).
These are native KiCad plots, with a presentation background/crop added to SVG.

## Verification

| Check | Result |
| --- | --- |
| Native KiCad schematic parity | 0 findings |
| Native ERC | Same 31 findings; sheet findings exactly match baseline |
| Native PCB DRC | 4 existing J1 hole-clearance errors and 1 existing U30 library mismatch |
| Text-height warnings | 199 before; 0 after |
| Native silk overlap / silk over copper | 0 / 0 |
| Unrouted connectivity | 755 airwires from KiCad connectivity; JSON DRC truncates at 499 |
| Tracks and vias | 0; no routing completion claimed |
| MCP audit | 38 unchanged placement/boundary reports, plus 8 text bounding-box/pad reports; no text-to-text overlaps |

MCP uses coarse bounding boxes: its U30 footprint envelope includes the antenna
region and its text bounds extend beyond the actual glyph strokes. Its eight
remaining silk reports concern C24, C124 and the PWR/NET/DISK legends. Native
stroke/mask checks and visual inspection show no overlap. The pre-existing
placement/boundary reports were not used to move approved components; native
DRC reports no courtyard overlap. Antenna, connector and card-access constraints
remain mandatory during routing, including on inner layers.

Evidence: [read-back](verification.json), [DRC](drc.json), [ERC](erc.json),
[MCP audit](candidate-mcp-audit.json). Run `source scripts/env.sh` from the
workspace before checks; `/usr/bin/python3` can run [verify.py](verify.py).
Remaining DRC item identities match baseline after removing text-height findings.

## Manufacturing decisions

| Item | Decision / remaining action |
| --- | --- |
| Legend | Candidate uses the published 0.8 mm minimum height and 0.15 mm stroke; narrower character aspect preserves dense component spacing. Review the plots before transfer. |
| J1 USB4105-GF-A | Preserve manufacturer land pattern. Four DRC reports represent two physical locations because the end ground lands have paired pad numbers. Actual clearance is 0.1944 mm against the project's 0.25 mm copper-to-hole rule. Obtain explicit fabricator acceptance of this local geometry, or review a different connector/land pattern. Do not move locating pegs or silently relax the global rule. |
| U30 | Keep intentional footprint/library mismatch; do not replace the reviewed antenna geometry. |
| Stackup | Design basis: PCBWay current regular 4-layer, nominal 1.6 mm, finished 1 oz outer/1 oz inner copper, 70% inner residual-copper option (entry 1). Published outer dielectric after lamination 0.1855 mm, Dk 4.74; core dielectric 1.030 mm, Dk 4.6. Confirm actual copper coverage and stackup with fabrication engineering before impedance geometry is frozen. |
| Layer roles | F.Cu: critical signals and local power; In1.Cu: continuous GND; In2.Cu: power distribution with ground where appropriate; B.Cu: remaining signals. Keep USB on F.Cu over In1 GND; no reference-plane gaps. Bottom signals must have a deliberate return path, not cross arbitrary In2 power splits. |
| Fabrication rules | Existing project rules are preserved, not certified as a vendor rule deck. In particular, its generic differential-pair defaults are not qualified USB geometry. Stackup/layer roles above are a routing specification, not yet encoded physical stackup or filled planes. |

Sources inspected: [PCBWay capabilities](https://www.pcbway.com/capabilities.html),
[current stackup table](https://www.pcbway.com/multi-layer-laminated-structure.html),
[GCT USB4105 drawing](https://gct.co/files/drawings/usb4105.pdf), sheet 1, B4,
18 December 2023. GCT specifies 0.65 mm locating holes on 5.78 mm centres;
those dimensions and the 0.60 × 1.15 mm end lands match J1. Do not substitute
PCBWay's explicitly superseded 2019 stackup table (0.11 mm outer dielectric).
No vendor contact, upload, quotation or order was made.

## Specific routing-tool blocker

The configured MCP works: usage guidance, actual pad reads, edits and audits
returned successful responses. This is a capability limitation, not registration.

The pinned `pcb_autoroute.py` exposes run/start/poll/cancel/list_jobs. It exports
the whole PCB to DSN and imports a whole-board SES. Its `net_classes` argument
assigns rules; it does **not** select nets to route. `_run_preflight` can invoke
placement auto-fix, with no public disable switch. There is no exposed coupled
differential-pair router. Thus invoking it now would not implement the scoped,
placement-preserving critical-routing pass. It was not invoked.

The repository's [tooling guide](../../../../tools/kicad/README.md) also prohibits
substituting a long sequence of agent-guessed trace coordinates. The exposed
straight-segment and via tools do not provide an interactive push-and-shove
router or impedance verification. No available native desktop-routing tool was
identified in this session.

**Next executable work is a native KiCad critical-routing pass**, using its
interactive pair/router tools, or a qualified MCP bridge exposing equivalent
controlled routing. Ordinary FreeRouter completion cannot replace that step.
Qualify any bridge on a disposable copy and prove it preserves unselected
geometry before using it here. Do not run the current global auto-fix preflight.

## Routing order and acceptance

1. Encode the selected physical stackup and routing rules. Establish USB
   90-ohm differential geometry from that stackup, including solder mask and
   fabricator tolerances; do not reuse the generic project's pair defaults.
2. Route RP2350 regulator, crystal and local decoupling against the reference
   geometry; implement reviewed ground-via access. Route U5 input/switch/output
   loops and feedback without invading the accepted USB corridor.
3. Route J1/D2/U1/U2/R22/R23/U20/U30 USB paths as complete pairs, including
   PC/LINK branch stubs and fan-out. Preserve an uninterrupted ground reference.
4. Route host-protection supply/hold-up, supervisor and disable paths, then QSPI
   and timing-critical bus controls. Check actual route lengths/loading against
   the existing timing and power-state contracts; no new architecture audit.
5. Lock/review this copper before ordinary bus, SD, GPIO and service routing.
   Use selected-net/no-placement-change tooling or verify preservation explicitly.
6. Refill planes, run independent DRC/parity, review return paths, thermal and
   assembly details, then prepare fabrication outputs separately from ordering.

[Critical-net pad inventory](critical-net-pads.csv) supplies actual net names
and endpoints. The accepted local geometry and prospective ground-via records
remain in the preceding cluster reviews; front-SD records supersede the old
C42/C43 via locations. J40 mating position, antenna exclusion, SD finger access
and service access remain unchanged. Prototype power/fault/host tests follow
assembly; accepted USB feasibility experiments are not being repeated.
