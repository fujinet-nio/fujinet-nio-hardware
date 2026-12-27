# Kelvin single-pass experiment — 40bbfed9

| Requirement | Execution / evidence | Result |
|---|---|---|
| One bounded pass | Kelvin 0.2.0; --max-seconds 300; external 300-second timeout | Completed in 98.765 s wall time (98.527 s reported); exit 0 |
| Preserve baseline | Complete project extracted from commit 40bbfed9; disposable copy; no shove, retry, force, placement or rule edits | Kelvin wrote no files; all file bytes unchanged |
| Non-USB signals only | 13 selected nets, 15 missing joins | 0 routed; board 19 → 19 joins |
| Independent validation | MCP zone refill, native KiCad DRC with schematic parity; existing manufacturing check | No new findings; parity 0; refill leaves project bytes identical |

## Exact command

```sh
kelvin pcb autoroute /tmp/r5-kelvin-40bbfed9/amiga/integrated-a500-r5/review/routing-regional-93d2212a/pc-candidate/integrated-a500-r5.kicad_pcb --net /ACK_REQ --net /AMIGA_D9 --net /DATA_DRIVE --net /RUN_MODE_C --net /WAIT_SINK --net /Z_A1 --net /Z_A19 --net /Z_A2 --net /Z_A23 --net /Z_AS_N --net /Z_D3 --net /Z_D6 --net /Z_D7 --max-seconds 300 --check full --json
```

This was one invocation and one walkaround pass. Kelvin internally reports 30 searches for 15 joins; no second invocation or retry configuration was used. Its default preset reports variants enabled; no alternative configuration was requested. Logs are `stdout.json`, `stderr.log`, `runtime.json` and `cli-help.txt`.

## Result and validation

Affected nets: none. Selected nets: `/ACK_REQ`, `/AMIGA_D9`, `/DATA_DRIVE`, `/RUN_MODE_C`, `/WAIT_SINK`, `/Z_A1`, `/Z_A19`, `/Z_A2`, `/Z_A23`, `/Z_AS_N`, `/Z_D3`, `/Z_D6`, `/Z_D7`.

All 19 original joins remain, including four excluded USB joins. Native DRC retains four J1 hole-clearance findings, one intentional U30 library mismatch, 62 dangling tracks and 18 dangling vias. No new violations, regressions or parity findings. All 214 footprints, locks, groups, pad nets, copper, power, ground, USB/QSPI protection, stackup, rules and schematic files are preserved byte-for-byte, including after independent refill. There are 1382 ordinary through vias; no filled/capped vias or drill/paste intersections. See `verification.json`, `preservation.json` and `drc.json`.

The retained `project/` is the unchanged experimental project after validation, not a newly routed result. No new image was produced because its PCB is byte-identical to the accepted candidate. Authoritative R5 and the accepted candidate were not modified.

## Obstructions reported by Kelvin

These are router-reported search obstructions, not independent proof of global routing impossibility. Examples:

| Net | Reported local obstacle | Position mm |
|---|---|---|
| /Z_A2 | track of net /RP2350B and support/QSPI_SD1 on B.Cu | [38.7, 54.45] |
| /Z_A19 | via of net /RP2350B and support/RP_DVDD on F.Cu | [42.787497, 64.317306] |
| /DATA_DRIVE | track of net /RP2350B and support/RP_SWCLK on In2.Cu | [43.65, 64.15] |
| /Z_D3 | via of net /3V3 on F.Cu | [41.05, 65.55] |
| /Z_D6 | track of net /Z_D4 on F.Cu | [45.3125, 64.375] |
| /Z_D7 | track of net /Z_D5 on F.Cu | [45.2, 66.65] |

## Suitability for a subsequent regional experiment

Installed CLI confirms repeatable `--net`, `--shove`, and `--retry`; it exposes no explicit spatial-region boundary or rip-up/protected-net allowlist. The [manual](https://trykelvin.app/manual/board/#autoroute) describes selected-item/net routing and optional movement of existing copper. This establishes net targeting and optional shove, but **does not establish controlled regional rip-up with protected-copper guarantees** for this installed CLI. No shove/rip-up experiment was performed. The online [CLI manual](https://trykelvin.app/manual/command-line/) additionally documents a layer flag absent from the installed help; it was not used.

Conclusion: no connectivity improvement from the permitted preservation-only pass. Kelvin provides useful localized obstruction reports, but this test does not qualify it for safe regional reconstruction. No retry, installation, new routing infrastructure, manual routing or placement changes were performed.
