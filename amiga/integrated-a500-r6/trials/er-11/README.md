# ER 11 · Shared full-speed USB and protection

[Working candidate](candidate/integrated-a500-r5.kicad_pro) · [Native verification](er11-check.json) · [Before](usb-before.json) · [After](usb.json) · [Mode paths](modes.json) · [Cross-section estimates](impedance.json)

![D2 and D3 before and after](R6-ER11.png)

## Protection changes

The two front data tracks from J1 A6/A7 to D2 measure 2.472 mm each. D2 ground is 1.063 mm from a via. D2 pin 5 originally ran around J1 to C4 over 43.506 mm of 0.20 mm copper. Replaced it with 18.392 mm of 0.26/0.35 mm copper including two transitions, a 58% planar length reduction. The new path has 2.092 mm outside adjacent ground fill around its own transitions. Two nearby ground stitches link In1 and In2. D3 pin 3 now has a 1.005 mm front ground branch. The earlier explicit endpoint walk was 4.820 mm, but overlapping ground copper could provide shorter paths. The quantity is not measured inductance.

A more direct trial conflicted with 3V3_AON and USB clearance. It was discarded. No USB data, CC, enable or Amiga signal copper was changed. The two CC runs from J1 to D3 are 5.684 and 6.507 mm with two transitions each. D3 protects CC only. The D2 connection remains longer than desirable and exercises two vias. Check clamp behaviour, coupling to nearby enable wiring and whether local bypass or relocation is warranted before release. Do not use the Amiga as an ESD test fixture.

## Connectivity by cold-selected mode

J2 uses a single shunt. Disconnect USB and host power before changing it. With RUN selected, U1 and U2 select D1 (LINK). With RP selected, U1 selects D2 (PC) and U2 is disabled. ESP selects D2 at U2 and disables U1. D1/D2 here denote mux channels, not component references. The disabled switch still presents a physical branch on PC. FLASH_RP operates Q1/Q3, FLASH_ESP operates Q2/Q4. A powered USB data host advertising at least 1.5 A is required by the board's enable circuit. A charger alone cannot program either processor.

| Path | D+ mm | D− mm | D+ / D− vias | Absolute difference mm |
|---|---:|---:|---:|---:|
| J1 A contacts → RP | 72.575 | 74.995 | 6 / 4 | 2.420 |
| J1 B contacts → RP | 75.327 | 75.995 | 6 / 6 | 0.668 |
| J1 A contacts → ESP | 87.865 | 100.730 | 4 / 4 | 12.865 |
| J1 B contacts → ESP | 90.617 | 101.730 | 4 / 6 | 11.113 |
| RUN, RP ↔ ESP | 84.067 | 85.806 | 6 / 6 | 1.738 |

The table sums selected series legs and excludes package internals, resistors, via barrels and unused branches. In ESP programming mode the PC traces continue past the U2 taps to the disabled U1, about 15.24 mm on D+ and 8.85 mm on D−. These are physical stubs. RUN bypasses the PC branch through the two muxes. A single net-length comparison misses these differences.

At 25 µm sampling, approximately 45.8 mm of each RP programming conductor, 68.6 mm for ESP and 55.3 mm for RUN has a parallel mate on the same layer at 0.150 ± 0.025 mm edge gap. This is a geometry diagnostic, not a USB test limit. The largest mismatch is ESP programming, driven by asymmetric switch escapes on both sides. Avoid adding meanders until actual full-speed behaviour is known. Check both plug orientations on both programming modes, cold recovery, repeated enumeration, sustained transfers and RUN with one processor configured as USB host and the other as device. Verify firmware VBUS assumptions. Confirm the U1 RP_DM edge concern (0.939 mm outside adjacent fill on one sampled edge even though the centre is covered). The processor side of R22/R23 still has two vias per leg and about 8.8 mm of copper. The ESP side of R30/R31 is about 2.5–2.6 mm. No eye diagram, compliance or ESD pass is implied.

## Impedance

The nominal straight pair is 0.20 mm wide, 0.15 mm gap, 35 µm copper over 0.1855 mm dielectric with assumed relative permittivity 4.74. Both outer faces use the same nominal geometry. A 2D odd-mode electrostatic estimate gives **90.6 Ω** with a 20 µm rectangular conformal mask model at assumed 3.8 relative permittivity and **96.7 Ω** unmasked. A wider 0.25 mm gap gives 101.6 Ω masked. The unmasked result changed by 0.03 Ω when the box increased from 1.6 to 2.4 mm at 5 µm resolution. Actual fabrication geometry, etched profiles, mask, copper roughness, pads, vias, neighbour coupling and plane openings remain outside this model. Obtain the fab stackup and impedance estimate before release.

## References

[TI mux pinout and truth table](https://www.ti.com/lit/ds/symlink/ts3usb30e.pdf) · [ST D2 layout guidance](https://www.st.com/resource/en/datasheet/usblc6-2.pdf) · [TI D3 layout guidance](https://www.ti.com/lit/ds/symlink/tpd2e2u06.pdf) · [RP2350 §5.1](https://datasheets.raspberrypi.com/rp2350/hardware-design-with-rp2350.pdf) · [ESP32-S3 USB guidance](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html)

See [tracker](../../ELECTRICAL-REVIEW.md) for the build and release gates.

## Final regression

KiCad 10.0.8 refill, save and reload retained zero opens and parity errors with the same 128 DRC identities. Five through vias were added, two on VBUS_PROTECTED and three on ground. [All five](sites.json) passed the annulus-to-pasted-pad screen. Each ground site has 72/72 ground samples at a 0.28 mm radius on each inner layer. The supply transitions have ground stitches 0.825 and 0.849 mm away. [Adjacent reference sampling](nearby.json) recorded no losses on unchanged nearby nets. The seven host regression reports matched ER 07, flash and ER 10 power walks were unchanged, and all USB data path records matched ER 10. The CC1 nearest-ground-via distance changed because of the D3 via. Full-board via count is now 920.
