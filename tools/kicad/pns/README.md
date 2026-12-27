# Native KiCad PNS qualification

This is a pinned headless bridge to **KiCad 10.0.8's native push-and-shove
router**, not another routing algorithm. Qualification is limited: the existing fixture and D2 transaction regression
pass; the complete R5 board remains unfinished. Do not use an exit code or `ok`
response as connectivity acceptance.

## Installation and execution

From the workspace, source `scripts/env.sh`, then run:

```sh
repos/fujinet-nio-hardware/tools/kicad/pns/setup
repos/fujinet-nio-hardware/tools/kicad/pns/run \
  repos/fujinet-nio-hardware/tools/kicad/pns/verification/fixture/trial.pns
```

Requires Docker; source, build and dependencies stay under ignored
`.local-tools/pns` and the local container image. The first build is substantial.
The runner mounts only its script directory writable, runs without networking,
and uses the current user's UID/GID. `--init` is necessary for Xvfb startup;
the API schemas are mounted from the same pinned KiCad source.

| Input | Revision |
| --- | --- |
| [KiCad](https://gitlab.com/kicad/code/kicad) 10.0.8 | `e432beac2668303194ba2040274f9e5efe773fc0` |
| [Upstream pns_drive bridge](https://github.com/PabloSoage/kicad-pcb-routing-tools/tree/0e080ddfaf3833b3b4bcd2acc21182fd9bb23331/layout/pnsdrive) | `0e080ddfaf3833b3b4bcd2acc21182fd9bb23331` |
| Tested build image ID | `sha256:2148481d0eca201351f239e3592ca021a13e079385dc5b91a8d44e0b87bffff9` |
| Tested executable SHA256 | `4125aba9e5d52ed4ce25c3ac551e6f10c2ac1329a56f7b985f37c6aa54bcab02` |

The Dockerfile's distribution dependencies are not snapshot-pinned, so rebuilding
is not claimed to reproduce the binary byte-for-byte. Routing may also depend
on object iteration order. Always repeat independent acceptance checks.

## Local adaptations

`prepare_source.py` applies narrow bridge additions and transaction handling fixes,
without changing KiCad routing algorithms:

- `stackup FILE`: KiCad's native C++ stackup API, because the Python interface
  exposes an opaque descriptor. See `stackup_command.h` for the input format.
- `click X Y`: direct native `Move`/`FixRoute`, with endpoint selection restricted
  to the active net. This avoids the upstream `fix` command's simulated cursor
  replay from the last *requested* waypoint. KiCad's `FixRoute(false)` can mean
  successful intermediate placement. Progress is now read from provisional
  placement state rather than the unchanged BOARD object.

### Routing transactions (required)

KiCad 10.0.8's line placer stages geometry in `FixRoute()`. `CommitRouting()`
publishes it through `CommitPlacement()` and ends the transaction. `StopRouting()`
alone discards it. **`finish` followed by `abort` cancels the staged route.**

Use `start`, `move`/`follow` and `fix`/`finish`, then **`commit`**, then `save`.
Intermediate fixes are provisional; `follow` now measures actual placement
progress, retaining the existing published-copper test for the differential
placer. Logs distinguish staged coordinates from committed item counts. A
forced finish can stop short of the requested endpoint: verify saved connectivity.

The bridge rejects `start`/`save` with a pending transaction and further moves
once a placement has ended. Commit or abort first. A via that ends placement
must be committed before starting the next leg on its other layer, using the
**actual** via position. `abort` deliberately remains cancellation.

The previous R5 zero-copper observations were partly lifecycle errors, not proof
of a physical routing obstruction. The controlled pre-D2 test saves zero new
items with the old sequence and two with explicit commit, reducing native open
joins from 78 to 76. Corrected `follow` plus commit gives the same geometry;
`follow` plus abort still saves none. See the
[transaction regression and evidence](../../../amiga/integrated-a500-r5/review/routing-transaction/README.md).

Use independent DRC and guarded copper-only import into a candidate to preserve
reviewed non-routing metadata. Raw test outputs had the same 29 extra-footprint
parity findings in both control and commit cases; these are not accepted for
transfer. The retained R5 candidate has zero parity findings. No serialization
or routing-algorithm changes were made to address that separate boundary.
Do not enable `violate on`. Keep `run`'s raw output. Tuning and dragging have not
been newly qualified by this focused routing transaction fix.

## Fixture result

The input derives from the existing KRT fixture: four locked headers, a protected
existing connection/group, and a keepout. TEST_DM becomes TEST_DN for native
pair recognition; two bounded header fan-out areas allow the unequal pad pitches.
The original KRT fixture is untouched.

Native DRC: **0 violations, 0 unconnected**. Read-back: all non-routing objects,
locks, the group and existing unselected copper unchanged. Pair width 0.25 mm,
nominal gap 0.20 mm, F.Cu only, no vias. Lengths 95.5121/92.9307 mm; skew
**2.5814 mm**, measured but not tuned. This proves basic constrained native pair
routing and preservation, not automatic length matching or R5 suitability.

Evidence: [native DRC](verification/fixture/pns-fixture-drc.json),
[preservation/geometry](verification/fixture/pns-fixture-verify.json),
[command log](verification/fixture/pns-fixture.log),
[native render](verification/fixture/routed.svg).

Independent checks use system KiCad, not the bridge:

```sh
kicad-cli pcb drc --format json -o /tmp/pns-drc.json \
  tools/kicad/pns/verification/fixture/routed.kicad_pcb
/usr/bin/python3 tools/kicad/krt/verify.py \
  tools/kicad/pns/verification/fixture/input.kicad_pcb \
  tools/kicad/pns/verification/fixture/routed.kicad_pcb TEST_DP TEST_DN
```

Those paths are relative to the hardware repository. The R5 comparison is in
[routing-foundation](../../../amiga/integrated-a500-r5/review/routing-foundation/README.md).
