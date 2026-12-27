# R6 Host 03 • J40 address lines

Host 02 review copy, 23 → 19 open joins. All 23 host-side address signals now connect J40 to U40–U42. The separate internal address nets Z_A19 through Z_A23 still have seven open joins. Twelve strobe and control joins remain. The authoritative PCB has not changed.

![Address routing and buffer detail](R6-host-03.png)

## What changed

A5 leaves U40.6 and crosses beneath the 3.3 V feed on B.Cu. The A4, A6 and A16 approaches changed to make room. The A6 via moved 0.215 mm and its local track width went from 0.20 to 0.15 mm. No supply copper moved. Routing A23 and A22 first left room for A5 and A21. The retained alternative uses 25 additional through vias (725 → 750), two fewer than the first connected version. Each uses a 0.45 mm pad and 0.20 mm drill.

| Signal | Buffer | J40 | Trace mm | Vias | Outside ground mm | Beyond via areas mm |
|---|---|---|---:|---:|---:|---:|
| A5 | U40.6 | 21 | 35.502 | 6 | 7.567 | 1.100 |
| A21 | U42.6 | 58 | 53.874 | 7 | 9.196 | 0.987 |
| A22 | U42.7 | 57 | 59.972 | 6 | 10.173 | 2.844 |
| A23 | U42.8 | 59 | 55.288 | 6 | 8.191 | 1.871 |

The two right columns sum centreline samples outside adjacent ground fill at approximately 0.025 mm intervals. The last column excludes points within 0.8 mm of each route's own vias. These are aggregate estimates, not continuous gap lengths. See fill.json. The exclusion does not imply those transitions have good return paths.

## Electrical review still required

Prioritise the A22 return path and the layer changes on all four lines. Check bus timing, loading and crosstalk before accepting the copper. The whole-net centre and edge sample fractions outside ground rose on A6 (6.2% → 7.8%) and A16 (7.7% → 9.6%). A4 changed from 8.8% to 8.7%. See comparison.json. Matching USB and QSPI sample counts on the 18 monitored nets are recorded in prior.json.

All 32 data nets retained their copper. The following counts of samples outside ground changed after zone refill (data.json).

| Net | Before | After | Samples |
|---|---:|---:|---:|
| /AMIGA_D0 | 617 | 672 | 16275 |
| /AMIGA_D7 | 516 | 662 | 18579 |

## Evidence and continuation

KiCad 10.0.8 refilled zones and reported the same 128 DRC findings, including four hole-clearance findings, and zero schematic parity errors. The through-via and pasted-pad drill screens passed. The comparison checked placements, outline, zone definitions, rules, stackup and unchanged copper outside the seven named nets. See host03-check.json for hashes and deltas, address.json for the J40 pin map and internal opens, and bus.json for the 32 buffered data nets.

Next investigate the U20 and U42 escapes for Z_A22 and Z_A23 together. Each needs two joins including U66. Keep Z_A19–21 in view when planning access to U66 and U64. The exploratory grid search did not find direct paths for A22 and A23 on the internal side. That does not establish that a placement change is necessary.

Review only. Do not fabricate.

## Reproduce

Run from the hardware repository root with KiCad 10.0.8, matching Python bindings and libraries, and the earlier r6-checks helpers. The inherited project filename contains r5. The first command builds a fresh isolated candidate from recorded geometry. UUIDs can vary. The remaining checks read the supplied candidate.

```sh
r=amiga/integrated-a500-r6
t=$r/tools/r6-checks
b=$r/trials/host-02/candidate
d=$r/trials/host-03
a=$d/candidate
/usr/bin/python3 "$t/check_host03.py" "$b" --out /tmp/r6-host03
for s in host03_address host02_bus; do
    /usr/bin/python3 "$t/$s.py" "$a"/*.kicad_pcb "$d/host03-check.json"
done
/usr/bin/python3 "$t/host03_fill.py" "$a"/*.kicad_pcb
for s in host03_compare host03_data control_prior; do
    /usr/bin/python3 "$t/$s.py" "$b"/*.kicad_pcb "$a"/*.kicad_pcb
done
```
