# Trial 01 • RP2350B core regulator review

Open [the candidate project](candidate/integrated-a500-r5.kicad_pro) in KiCad 10. The inherited R5 basename preserves the R6 schematic associations. This is a disposable engineering study from the Trial 01 checked project committed in 79264627. The comparison is against that exact board, independently of the input power and USB naming probes. No additional Kelvin run, placement trial or change to the root design.

![Front copper comparison](regulator.png)

## Reference and orientation

[Raspberry Pi Hardware design with RP2350, figure 4 and section 2.1](https://pip.raspberrypi.com/documents/RP-008280-DS-hardware-design-with-rp2350.pdf) puts the marked inductor end on the filtered output. The R6 cell is rotated 180 degrees relative to that view. The footprint intentionally exchanges the reference drawing's pad numbers. In R6, L20.1 is LX and L20.2 is DVDD. The fab mark at (55.70, 68.10) mm lies on the L20.2 side. See also the [earlier pad-level review](../../../integrated-a500-r5/review/pad-refinement/report.md).

Keep the specified Abracon AOTA-B201610S3R3-101-T. Assembly check for Trial 01 orientation, top view with J40 at right — place the physical dot on the right, towards L20.2 / DVDD. Confirm the pick-and-place rotation and actual part marking before assembly. CAD establishes the intended side only.

The 33 Ω R24 and 4.7 µF C23 form the analogue filter. C24 is 4.7 µF on VIN, C25 is 4.7 µF on DVDD. Pin 65 is the feedback input. It samples the output capacitor side separately from the distribution via. Pin 62 is PGND. Both bypass return pads have local plane vias. The reference is a layout guide, not an electrical certification of this routing.

## Changes and evidence

- RP_LX from U20.63 to L20.1 now runs 4.04 mm on the front with no vias through the C24/C25 pad gaps. Local widths 0.23, 0.28 and 0.45 mm.
- L20.2 feeds C25 and a pair of output vias. Native KiCad connectivity traversal from L20.2 reached U20.10, .32, .51 and .65, plus C25, C37, C38 and C39 on their supply pads. C24.1 reached U20.64 and L1.2. C23.1 reached U20.61 and R24.2.
- RP_VREG_AVDD now stays on the front. Completing DVDD required a local 3V3 crossover and rerouting Z_A12, which drops from four vias to two. Z_A12 remains connected. Other bus nets, crystal, flash and USB tracks were outside the allowed edit set.
- [Machine-readable comparison](regulator-check.json) from KiCad 10.0.8 after zone refill and save. 75 → 72 joins, exactly RP_LX ×1 and RP_DVDD ×2 closed. Per-net open counts elsewhere unchanged. Vias 577 → 580. Through vias only. No via drill intersections with pasted footprint pads under the script's pad screen. Zero parity findings. Same 131 DRC findings compared by type, severity and affected item UUIDs. Existing four J1 hole clearances, one library mismatch and 126 silk findings remain.
- No footprint move, pad net change, stackup, board outline or project rule change detected. Only GND, 3V3, RP_VREG_AVDD, RP_LX, RP_DVDD and Z_A12 track/via geometry changed.

## Limits and next review

This is a connectivity and geometry result. Check load-step behaviour, voltage drop on the shared 3V3 feed and DVDD network, regulator stability, decoupling and ground-plane continuity, Z_A12 timing and USB escape room at pins 66/67. Two nearby output vias share a downstream path. Do not count them as independent parallel supply routes. Confirm effective capacitance and assembly orientation. No simulation, bench measurements or fabrication approval.

The 72 remaining joins include all 20 excluded USB joins. Retain the original Trial 01 board. Do not substitute this candidate automatically. Reproduction and tests are under [tools/r6-checks](../../tools/r6-checks/README.md).
