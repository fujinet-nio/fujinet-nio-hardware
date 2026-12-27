# Kelvin ten-minute shove experiment — 40bbfed9

Kelvin 0.2.0; fresh disposable copy of the full 40bbfed9 pc-candidate project. Same selected nets and command as the five-minute shove experiment, changing only the internal and external timeout to 600 seconds. One invocation; no retries, alternative configuration, manual routing or placement changes.

## Exact command

```sh
kelvin pcb autoroute /tmp/r5-kelvin-shove-600-40bbfed9/amiga/integrated-a500-r5/review/routing-regional-93d2212a/pc-candidate/integrated-a500-r5.kicad_pcb --net /ACK_REQ --net /AMIGA_D9 --net /DATA_DRIVE --net /RUN_MODE_C --net /WAIT_SINK --net /Z_A1 --net /Z_A19 --net /Z_A2 --net /Z_A23 --net /Z_AS_N --net /Z_D3 --net /Z_D6 --net /Z_D7 --max-seconds 600 --check full --json --shove
```

**Completed normally in 563.152 seconds (9 minutes 23 seconds), exit 0.** Kelvin reports 562947 ms, a walkaround pass with 15 failed joins and zero routed, followed by a shove pass with zero routed. It did not reach the timeout and wrote no design files. This is a completed zero-improvement result, unlike the previous five-minute timeout.

| Check | Result |
|---|---|
| Remaining joins | 19 → 19 |
| Newly connected nets | None |
| Existing nets with changed saved copper | None |
| USB, QSPI, power, ground and critical RP2350 copper | Unchanged |
| Placements, locks, groups, rules, stackup, schematic | Unchanged |
| MCP zone refill | All four zones filled successfully |
| Independent native KiCad DRC/parity | No new findings; parity 0 |
| Existing findings | Four J1 hole-clearance findings, intentional U30 mismatch, 62 dangling tracks, 18 dangling vias |
| Manufacturing checks | 214 front-side footprints, 1382 through vias; no filled/capped vias or drill/paste intersections; no new findings |

Every tracked project file remains byte-identical to 40bbfed9 after independent refill. Authoritative R5 and the accepted candidate are untouched. The retained `project/` is therefore an unchanged experimental project, not a new routing candidate. Session/cache files are outside that tracked-design comparison.

Evidence: `stdout.json` (full Kelvin report), `runtime.json`, `command.json`, `drc.json`, `verification.json` and `preservation.json`.

Conclusion: giving this shove-enabled configuration ten minutes allowed it to finish, but did not resolve any selected connections. No further experiments or changes were made.
