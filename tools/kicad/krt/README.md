# KiCadRoutingTools controlled trial

2026-12-26: isolated CLI installed and exercised with native KiCad 10.0.8.
Source: [KiCadRoutingTools 0.25.0](https://github.com/drandyhaas/KiCadRoutingTools/tree/11c051e590bd8857f9e7ccc4dd5e676f6e7d1a33).
No second MCP server, GUI plugin, system Python changes or automatic updates.
Existing fujinet_kicad remains the CAD bridge; this CLI supplies routing.

## Reproduce

From the workspace, with Git, uv, Cargo, native KiCad and its Python API:

```sh
source scripts/env.sh
repos/fujinet-nio-hardware/tools/kicad/krt/setup
repos/fujinet-nio-hardware/tools/kicad/krt/check-fixture
```

Linux x86_64 setup builds the pinned Rust source using its Cargo.lock. Python
3.13.15 and routing dependencies are version-pinned, not hash-locked across
platforms. Installation lives in ignored `.local-tools/krt`. No optional GUI,
bus-planning or whole-board automation dependencies are installed. The fixture
check writes only to a new temporary directory and leaves evidence there.

## Qualification result

| Check | Result |
| --- | --- |
| Unequal 2.54/2.00 mm header pitch, diagonal blocked by rule-area keepout | Coupled route around obstacle; both nets connected |
| Independent native DRC | 0 violations, 0 remaining connections; initially 2 connections |
| Read-back geometry | F.Cu only, 0 vias, all tracks 0.25 mm; long paired sections measured 0.20 mm edge gap |
| Native track lengths | 88.373 / 88.736 mm; 0.363 mm skew |
| Independent parallel-overlap check | More than 80 mm at requested gap; pad escapes excluded |
| All non-routing board objects | Unchanged after numeric/whitespace normalization, including pads, footprint positions, labels, locks, keepout and group |
| Unselected locked copper | Unchanged |
| Project rules | Unchanged; KRT adds its own protected-net metadata key only |
| Visual inspection | Native SVG inspected; continuous paired trunk, separated endpoint escapes, protected connection intact |

The synthetic fixture is **not an impedance or electrical USB validation**.
Its `<1 mm` regression bound is not a USB timing specification. MCP created
the fixture, outline, library footprints and net assignments. Native pcbnew
added the rule-area keepout, locks and group because the available MCP lacks
those operations. No hand-edited KiCad file expressions were used.

Evidence: [environment](verification/environment.json),
[read-back](verification/fixture/verification.json),
[native DRC](verification/fixture/after-drc.json),
[router log](verification/fixture/route.log),
[render](verification/fixture/after.png). `verify.py` is a read-only comparison
and geometry checker, not a router or CAD generator.

## R5 decision

The [single-pair R5 experiment](../../../amiga/integrated-a500-r5/review/krt-trial/README.md)
connected both nets without new DRC findings but **is rejected for transfer**:
hybrid terminal routing, variable pair gap and departure from the reserved
corridor. Fixture success does not qualify this engine for our critical USB
layout. No authoritative PCB was modified. Do not launch whole-board routing.

Every future call must name selected nets/layers and preserve rules with
`--no-fix-drc-settings --escalation off --strict-sizes --fab-tier standard
--max-ripup 0 --keep-input-copper`. These flags are necessary controls, not
proof of constant pair geometry. Check geometry, untouched objects and native
DRC independently; never auto-follow failed pair routing with single-ended
routing. Router metadata and process exit zero are not acceptance criteria.
