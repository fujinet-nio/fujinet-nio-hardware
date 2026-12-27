# R6 main power 01 — review candidate

Continue from rp-regulator-01. This is a separate project, retaining the inherited integrated-a500-r5 file stem. No transfer to either authoritative board. The saved project is in candidate/. Open integrated-a500-r5.kicad_pro there.

![Front copper comparison](mainpower.png)

## Changes

- J1 to U8 now has a dedicated 0.72 mm rear feed with paired through vias at each end. Short pad connections and qualification branches are narrower. Total VBUS_C copper increased from 41.81 to 48.94 mm across all branches.
- U8.5 to U9.1 via C102 now stays on the front. VBUS_LIMITED total trace length fell from 41.9515 to 5.4467 mm and its two vias were removed. Revised the U9 to U4 load path and local ground returns.
- U4 to C7 and U5 now uses a 0.85–0.90 mm main feed with narrower pad escapes. Added ground vias at C7.
- U5 pins 1–3 feed a 0.98 mm common switch trace to L1 instead of 0.20 mm. L1 to C8 uses 1.10 mm. The three pin connections use 0.25 mm each. The switch net has more total centreline length across the three branches. Keep the switching area under review.
- U5.14 senses C8 on a dedicated front trace. R7 takes a separate branch back to C8. SAFE no longer passes between L1 pads on the front. Review the rear layer under L1, including AMIGA_D12 and RP_RUN, for noise coupling. See [TI TPS62130 layout guidance, section 11](https://www.ti.com/lit/ds/symlink/tps62130.pdf).
- Connected CC2 between the existing J1.B5 / D3.2 branch and U3.2, with local 3V3_AON and ground changes. This completes CC connectivity only. Check the nearby escape space when routing D2 and USB data.

## Evidence and handover

KiCad 10.0.8 refilled and saved the project. A second native DRC with parity comparison found 72 → 71 open joins, CC2 only. All 131 previous findings remain by type, severity and affected UUIDs, including four hole clearances, one footprint mismatch and 126 silkscreen findings. Zero parity errors. No locked track changes. Footprint positions, pads, board edges, zone outlines, stackup, rules and schematics compared unchanged. Through vias only, 580 → 595 overall. No via drill overlaps found by the pasted-pad screen. No inner non-ground tracks.

See mainpower-check.json for hashes, item counts and remaining nets. Lengths sum all segments on each named net, including branches. Native connectivity traversal also found J1 VBUS pads to U8.4, U8.5 to U9.1, U9.3/6 to U4.1, U4.6 to C7.1 and U5.10–13, U5.1–3 to L1.1, L1.2 to C8.1 / U5.14 / R7.1 and J1.B5 to D3.2 / U3.2.

Next, assess downstream 3V3 bottlenecks against expected load and copper thickness before preserving this layout for further routing. Check input pad necks and current sharing, regulator loops, return paths, crystal and QSPI. Twenty USB data joins and 51 other joins remain. No thermal, voltage drop, EMC, USB performance or fabrication approval.

## Reproduce from the hardware repository root

Requires the existing r6.py, KiCad 10 Python bindings, kicad-cli and the same library configuration. The input hash is pinned. The command creates a fresh comparison directory and leaves its input alone. New track UUIDs can differ.

```sh
r=amiga/integrated-a500-r6
/usr/bin/python3 "$r/tools/r6-checks/check_mainpower.py" "$r/trials/rp-regulator-01/candidate" --out /tmp/r6-mainpower
```
