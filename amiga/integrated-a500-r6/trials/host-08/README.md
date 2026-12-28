# Host 08 • Buffered address and lower data strobes

Development candidate from Host 07. Open joins fell from 12 to 10. Native copper traversal reached U20.77, U42.11 and U64.1 on Z_AS_N and U20.52, U43.17 and U64.5 on Z_LDS_N. AMIGA_AS_N on the connector side still needs routing.

![Buffered strobes](R6-host-08.png)

| Added branch | Length mm | Through vias | Centreline outside adjacent ground mm | Outside ground more than 0.8 mm from a new via, mm |
|---|---:|---:|---:|---:|
| Z_AS_N | 68.163 | 17 | 24.005 | 4.585 |
| Z_LDS_N | 66.482 | 17 | 22.395 | 3.116 |

The search worked around every existing track with 0.125 mm additions and 0.45 mm through vias with 0.20 mm drills. Keeping all copper favoured repeated layer changes. These are provisional paths for functional layout development. For electrical acceptance, revisit the densest crossings with local copper edits, check reference continuity at the layer changes and assess strobe timing. Ground exposure is accumulated across each route, sampled at up to 0.025 mm intervals. Bus timing and behaviour on hardware remain unverified.

KiCad 10.0.8 refill, native DRC and schematic parity passed comparison with Host 07. The same 128 findings persisted, including four hole clearances. Via count rose from 780 to 814. Drill-in-paste screening passed. The address checks reached all expected pads on 46 networks and 3.3 V traversal reached all 117 pads.

The ten outstanding joins are listed in host08-check.json. Next investigate the host-side strobe routes from J40 to U42 and U43, particularly the buffer pad escapes, before accepting a peripheral detour.

## Rebuild

Run from the hardware repository root with the preceding R6 tools and KiCad 10.0.8.

```sh
r=amiga/integrated-a500-r6
/usr/bin/python3 "$r/tools/r6-checks/check_host08.py" "$r/trials/host-07/candidate" --out /tmp/r6-host08
for check in host08_links host08_fill host07_links host06_power; do
  /usr/bin/python3 "$r/tools/r6-checks/$check.py" "$r/trials/host-08/candidate/"*.kicad_pcb
done
```
