# R6 host 02 • Upper data byte

Review candidate derived from host-01. Open joins fell from 29 to 23. D8, D9, D10, D11, D13 and D14 now reach J40. Host D0–D7, D12 and D15 retain their previous copper. The 32 three-pad nets in bus.json have the expected endpoints and no reported opens across both halves of the buffered bus. This establishes connectivity only.

![Host data routing](R6-host-02.png)

## What changed

The six branches leave U45 to the west, avoiding the USB mux area, and follow the lower edge towards J40. Tracks are 0.15 mm wide with 0.45 mm through vias and 0.20 mm drills. Centre spacing is 0.365 mm beside the switches and 0.34 mm near the debug header, tightening locally to 0.288 mm. The board went from 701 to 725 vias.

The U45 escapes for Z_D8–15 changed together with RP_RUN, TX_HI_N and the FLASH_RP and FLASH_ESP recovery controls. Two ground vias were added near U45 and U47 and one moved 0.19 mm near U9. Both inner planes have ground fill at the three centres (ground.json).

## Return paths

The fill.json screen samples new track centrelines at approximately 0.025 mm intervals against adjacent ground fill. The last column excludes samples within 0.8 mm of that route's new vias. Values are aggregate lengths, not individual gap sizes. The exclusion helps isolate via clearances and does not certify the return path.

| Host line | J40 pin | Added mm | Added vias | Outside GND mm | Outside beyond 0.8 mm (mm) |
|---|---:|---:|---:|---:|---:|
| D8 | 80 | 153.312 | 3 | 3.233 | 0.000 |
| D9 | 78 | 152.469 | 3 | 3.259 | 0.000 |
| D10 | 76 | 151.627 | 3 | 3.271 | 0.000 |
| D11 | 71 | 153.078 | 4 | 4.281 | 0.000 |
| D13 | 67 | 155.906 | 4 | 5.199 | 0.673 |
| D14 | 65 | 153.050 | 4 | 5.656 | 1.100 |

The following percentages count whole-net samples at the centre and edges outside adjacent ground fill (comparison.json). Higher fractions warrant inspection. The 18 monitored USB and QSPI nets retained identical sampling results (prior.json).

| Adjusted net | Before | After |
|---|---:|---:|
| TX_HI_N | 5.6% | 5.6% |
| Z_D8 | 20.5% | 20.5% |
| Z_D9 | 20.1% | 20.1% |
| Z_D10 | 21.8% | 21.8% |
| Z_D11 | 22.5% | 22.5% |
| Z_D12 | 25.9% | 26.9% |
| Z_D13 | 22.9% | 21.5% |
| Z_D14 | 19.0% | 19.0% |
| Z_D15 | 19.4% | 19.4% |
| RP_RUN | 11.5% | 10.4% |
| FLASH_RP | 13.7% | 13.6% |
| FLASH_ESP | 8.9% | 9.1% |

## Review before transfer

The long parallel runs need timing and crosstalk assessment. Inspect D13 and D14, reference continuity at layer changes, reset and recovery routing, and power distribution. KiCad 10.0.8 retained 128 baseline DRC findings including four hole-clearance findings. Zero schematic parity errors and no via drill intersections with pasted pads were detected. Placements, rules, stackup, zone outlines and unrelated copper were preserved. See host02-check.json for board hashes and comparisons. No authoritative board changed. Do not fabricate.

Next inspect AMIGA_A5, then the higher addresses. Eleven address joins remain, seven on Z_A19–23 and four on AMIGA_A5 and AMIGA_A21–23. The other twelve are strobes and controls.

## Reproduce from the hardware repository root

Use KiCad 10.0.8 with its Python bindings and matching libraries, the host-01 candidate and existing r6.py, qspi.py and control_prior.py helpers. The R6 trial inherits the integrated-a500-r5 project filename. Generated UUIDs may differ. The first command builds a separate candidate. Subsequent checks inspect the supplied candidate against its recorded report.

```sh
r=amiga/integrated-a500-r6
t=$r/tools/r6-checks
b=$r/trials/host-01/candidate
d=$r/trials/host-02
a=$d/candidate
/usr/bin/python3 "$t/check_host02.py" "$b" --out /tmp/r6-host02
/usr/bin/python3 "$t/host02_bus.py" "$a"/*.kicad_pcb "$d/host02-check.json"
/usr/bin/python3 "$t/host02_ground.py" "$a"/*.kicad_pcb
/usr/bin/python3 "$t/host02_fill.py" "$a"/*.kicad_pcb
/usr/bin/python3 "$t/host02_compare.py" "$b"/*.kicad_pcb "$a"/*.kicad_pcb
/usr/bin/python3 "$t/control_prior.py" "$b"/*.kicad_pcb "$a"/*.kicad_pcb
```
