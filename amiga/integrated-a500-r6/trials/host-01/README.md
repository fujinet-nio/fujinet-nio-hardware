# R6 host 01 • J40 low data byte

Continue from this review candidate for routing experiments. It retains the inherited project filename. The authoritative board is unchanged.

![Low byte on both outer layers viewed from above](host01.png)

KiCad 10.0.8 reports 37 → 29 open joins. Only AMIGA_D0 through AMIGA_D7 closed. The processor-side Z_D nets remain connected. Next investigate the six remaining host data connections together (D8, D9, D10, D11, D13, D14). D12 and D15 already connect.

## What changed

The eight traces leave U44 on the rear and go around the top of the buffer cluster, then run down the front beside J40. D5–D7 change layers again at the connector. The connector component exclusion explicitly permits tracks and vias. J40 and all other placements are unchanged.

| Net | J40 pad | Added mm | New through vias | Centreline outside ground beyond 0.8 mm of new vias, mm |
|---|---:|---:|---:|---:|
| D0 | 75 | 132.502 | 2 | 1.756 |
| D1 | 77 | 136.658 | 2 | 0.848 |
| D2 | 79 | 140.815 | 2 | 0.824 |
| D3 | 81 | 144.971 | 2 | 0.848 |
| D4 | 83 | 149.127 | 2 | 0.824 |
| D5 | 86 | 153.869 | 3 | 0.848 |
| D6 | 84 | 152.945 | 3 | 1.545 |
| D7 | 82 | 151.586 | 3 | 0.800 |

The local U44–U46 links remain in place. Four short 0.45 mm tracks now connect J40 ground pads 49, 61, 73 and 85 to individual through vias. Each via centre lies within ground fill on both inner layers after refill (ground.json). The upper ground link near pad 13 also changed. The route adjusts host A1, A2, A9–11, A17, A20, reset, D15, GUARD_OK_RAW and processor-side Z_D3 and Z_D6. See host01-check.json for before and after copper totals, hashes and the open list.

## Electrical review still required

These are long 0.15 mm branches. Centre spacing on the straight vertical sections varies from 0.44 to 0.66 mm. Review crosstalk, edge rates, loading, timing and return continuity before relying on this routing. Check the guard signal after its layer change and the ground connections near J40. Verify the connector mating envelope independently of KiCad clearance.

The largest deterioration among the rerouted neighbours is host A2. Samples outside adjacent ground rose from 9.8% to 13.6%. A17 improved from 13.3% to 8.4%. comparison.json samples both edges and the centre of whole tracks every 0.025 mm or less. The original D0–D7 samples only cover the previously connected fragments. fill.json samples new centrelines, with a separate count beyond 0.8 mm of the vias in each path. Neither test establishes signal integrity.

The 18 monitored USB and QSPI ground sample counts match (prior.json). The board has 701 vias, up from 678. Through-via and drill-in-paste screens passed. Placement, board edges, zone outlines, stackup, project rules, locked copper and unrelated traces and vias were preserved. Schematic parity is clean. All 128 inherited findings remain, including four hole-clearance findings. Do not fabricate this candidate.

## Reproduce

From the hardware repository root using KiCad 10 with matching libraries, CLI, Python bindings and the previously committed r6.py, qspi.py and control_prior.py. Generated item UUIDs may differ.

```sh
r=amiga/integrated-a500-r6
t=$r/tools/r6-checks
b=$r/trials/data-01/candidate
a=$r/trials/host-01/candidate
/usr/bin/python3 "$t/check_host01.py" "$b" --out /tmp/r6-host01
/usr/bin/python3 "$t/host01_fill.py" "$a"/*.kicad_pcb
/usr/bin/python3 "$t/host01_ground.py" "$a"/*.kicad_pcb
/usr/bin/python3 "$t/host01_compare.py" "$b"/*.kicad_pcb "$a"/*.kicad_pcb
/usr/bin/python3 "$t/control_prior.py" "$b"/*.kicad_pcb "$a"/*.kicad_pcb
```
