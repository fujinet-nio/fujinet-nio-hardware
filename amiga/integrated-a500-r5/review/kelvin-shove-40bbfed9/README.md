# Kelvin shove experiment — 40bbfed9

One invocation of Kelvin 0.2.0, using the previous experiment's selected nets and options plus `--shove`. The project was freshly extracted from 40bbfed9 into a disposable directory. No retries, force-save, alternative configuration, manual routing, placement edits or new routing tooling.

## Exact command

```sh
kelvin pcb autoroute /tmp/r5-kelvin-shove-40bbfed9/amiga/integrated-a500-r5/review/routing-regional-93d2212a/pc-candidate/integrated-a500-r5.kicad_pcb --net /ACK_REQ --net /AMIGA_D9 --net /DATA_DRIVE --net /RUN_MODE_C --net /WAIT_SINK --net /Z_A1 --net /Z_A19 --net /Z_A2 --net /Z_A23 --net /Z_AS_N --net /Z_D3 --net /Z_D6 --net /Z_D7 --max-seconds 300 --check full --json --shove
```

The subprocess also had a 300-second external timeout. At **300.035 seconds wall time** that timeout terminated Kelvin; Kelvin had not returned its own report or saved any routing result. The small excess is process termination overhead. Standard output and standard error are empty. No unsaved in-memory routing can be assessed or retained; the final on-disk project and all available logs are retained here.

## Independent validation

| Check | Result |
|---|---|
| Remaining joins | 19 → 19 |
| Newly connected nets | None in saved project |
| Existing nets with changed copper | None in saved project |
| USB, QSPI, power, ground, critical RP2350 routing | Byte-identical to baseline |
| Placements, groups, locks, rules, stackup and schematic | Unchanged |
| Zone refill | Four zones filled successfully; all tracked design files remain byte-identical to 40bbfed9 |
| Native KiCad DRC/parity | No new findings; parity 0 |
| Existing DRC findings | Four J1 hole-clearance findings, one intentional U30 mismatch, 62 dangling tracks and 18 dangling vias |
| Manufacturing | 214 front-side footprints; 1382 through vias; no filled/capped vias or drill/paste intersections; no new findings |

See `verification.json`, `preservation.json`, `drc.json`, `runtime.json` and `command.json`. `project/` contains the retained on-disk experiment; it is not a newly routed result. Authoritative R5 and the accepted candidate are untouched.

**Conclusion:** this five-minute shove experiment produced no reviewable copper. That is a bounded-run outcome, not evidence that shove cannot improve this layout given other conditions. No claim can be made about intermediate in-memory progress because Kelvin emitted no report. Stopped after this single experiment as requested.

Kelvin left local lock files and an `.kicad_prl` session file. These are not copper/design changes; `preservation.json` lists them separately. They remain in the disposable filesystem copy and are excluded by the existing project ignore rules.
