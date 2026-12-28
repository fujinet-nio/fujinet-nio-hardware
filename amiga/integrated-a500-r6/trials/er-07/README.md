# ER 07 · RP2350 core capacitor ground returns

Use the [ER 07 project](candidate/integrated-a500-r5.kicad_pro) for further review. The inherited project name retains the R5 stem. This copy adds two ground branches to ER 04. No transfer to the root board. Fabrication remains on hold.

![Local ground connections at C37 and C38](R6-ER07.png)

## Layout decision

| Pad | ER 04 to via | ER 07 to via | New via centre in mm |
|---|---:|---:|---|
| C37.2 | 7.117 mm | 1.879 mm | 67.250, 61.675 |
| C38.2 | 5.101 mm | 2.925 mm | 48.400, 58.300 |
| C39.2 | 2.235 mm | 2.235 mm | unchanged |

C37 branches at the end of its existing 0.5 mm segment and runs diagonally away from the address traces. Under C38 the rear data bus leaves little room. The new branch runs 0.825 mm from C31.2, using the existing shared ground track from C38.2. The positive capacitor feeds are unchanged. All previous ground paths remain available in parallel.

Both new F.Cu segments are 0.30 mm wide. Each ends at a 0.45 mm conventional through via with a 0.20 mm drill, using the existing four-layer construction. Neither via annulus intersects a pasted pad in the KiCad pad screen.

[Return measurements](returns.json) follow explicit track endpoints from each pad centre to the shortest reachable via, excluding barrel and plane travel. Both centres are in both stored ground fills. On a 0.28 mm radius circle around each site, C37 has 72 of 72 ground samples per plane. C38 has 33 of 72 per plane because the D10 and D12 signal via clearances narrow the pour above and below it. The plane reaches the via from both left and right. This is a local geometry diagnostic. The sample fraction is not a current capacity or loop inductance rating.

## Checks on the saved candidate

- [KiCad 10.0.8 comparison](er07-check.json) after refill, save and reload. Zero opens, zero schematic parity issues, unchanged DRC identities. Four J1 hole clearances, 123 silkscreen findings and one library mismatch remain.
- Only two ground tracks and two ground vias added. Total vias 896 → 898. No removals, locked copper edits, changes to placement, board outline, zone boundaries, stackup, schematic, rules or project settings.
- [Reference check](nearby.json) found no losses in 730 centreline samples within 1.5 mm of the new vias on A4–A7, D9, D10, D12 and D13. Sampling interval at most 0.025 mm. WAIT_SINK unchanged.
- Seven host reports reproduced byte for byte, including 117 reachable 3V3 pads. ER 05 regulator paths, ground checks, part and marker records unchanged. ER 06 extracted positive rail geometry matches exactly. The DC estimates exclude ground losses and are not evidence of improved transient response.

## Reproduce

Run from the hardware repo root with KiCad 10.0.8, corresponding Python bindings and previous R6 tools. New item UUIDs may vary. The builder works in a temporary directory.

```bash
set -e
r=amiga/integrated-a500-r6
t="$r/tools/r6-checks"
src="$r/trials/er-04/candidate"
w=$(mktemp -d)
/usr/bin/python3 "$t/check_er07.py" "$src" --out "$w"
for p in "$w"/er07-*/candidate/*.kicad_pcb; do
  for check in er07_verify er04_reference er05; do
    /usr/bin/python3 "$t/$check.py" "$src"/*.kicad_pcb "$p" > "$w/$check.json"
  done
  for check in host10_links host09_links host08_links host07_links host06_power; do
    /usr/bin/python3 "$t/$check.py" "$p" > "$w/$check.json"
  done
  for check in host02_bus host03_address; do
    /usr/bin/python3 "$t/$check.py" "$p" "$w"/er07-*/er07-check.json > "$w/$check.json"
  done
  for f in "$w"/host*.json; do diff -q "$f" "$r/trials/er-04/$(basename "$f")"; done
done
```

## Next

Review the Y20 crystal circuit on this candidate, including the ground returns of its load capacitors, nearby switching signals and plane coverage. Preserve existing copper unless a specific improvement survives comparison. On the first prototype check local core ripple and load steps with a short probe ground before host use.
