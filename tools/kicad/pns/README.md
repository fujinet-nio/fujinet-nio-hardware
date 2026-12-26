# Native KiCad PNS qualification

This is a pinned headless bridge to **KiCad 10.0.8's native push-and-shove
router**, not another routing algorithm. Qualification is limited: the existing
fixture passes; the R5 constrained USB trial remains incomplete. Do not use an
exit code or `ok` response as connectivity acceptance.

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
| Tested executable SHA256 | `e29674e21fa6727a8c8e28cbbd59ba278f6a99f0c1446f0734275c6197cf7b61` |

The Dockerfile's distribution dependencies are not snapshot-pinned, so rebuilding
is not claimed to reproduce the binary byte-for-byte. Routing may also depend
on object iteration order. Always repeat independent acceptance checks.

## Local adaptations

`prepare_source.py` applies two narrow bridge additions, without changing PNS:

- `stackup FILE`: KiCad's native C++ stackup API, because the Python interface
  exposes an opaque descriptor. See `stackup_command.h` for the input format.
- `click X Y`: direct native `Move`/`FixRoute`, with endpoint selection restricted
  to the active net. This avoids the upstream `fix` command's simulated cursor
  replay from the last *requested* waypoint. KiCad's `FixRoute(false)` can mean
  successful intermediate placement; the added-item count is reported too.

Neither command makes the bridge a fully qualified replacement for the GUI.
In R5, `move` and final `click complete` responses still failed to establish an
end-to-end route. Saved connectivity, DRC and visual inspection take precedence.
Do not enable `violate on`. Keep `run`'s raw output; the upstream filtered shell
wrapper is not used.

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
