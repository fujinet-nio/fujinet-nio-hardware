# Host 10 • First R6 candidate with zero open joins

Open the KiCad project inside this candidate directory. Its filename retains the inherited R5 stem. The project here is the Host 10 review copy. Keep this as a reference for connectivity while developing the electrical revision.

![New branches](R6-host-10.png)

| Net | Connected pads | Added mm | Added vias | Outside adjacent ground mm |
|---|---|---:|---:|---:|
| ACK_REQ | R64.3, U20.55, U98.6 | 18.948 | 3 | 4.034 |
| Z_READ | U20.53, U43.16, U64.11, U71.2 | 32.942 | 6 | 11.186 |
| Z_UDS_N | U20.49, U43.18, U64.9 | 174.721 | 18 | 30.396 |

The board has 891 through vias. KiCad 10.0.8 found zero unconnected items after refill and again on reopening, with zero schematic parity errors. All 128 existing DRC findings retained their identities. Independent copper traversal reached the expected pads for the 46 address networks, the twelve control nets closed in Hosts 08–10 and all 117 pads on 3V3. The drill-in-paste screen passed. See host10-check.json for board hashes and exact copper changes.

The last connections share space with IRQ_REQ, Z_CFGIN_N, LO_ACTIVE, RX_HI_N, DATA_DRIVE and the A19/A21/A22/A23 branches. The UDS escape uses a short back-layer crossing near D10 and D12–D14. The layout adjusts the C31 supply approach, the 3V3 bend near L20 and one front ground link between C38 and C33. Inspect return paths for those decouplers. Tracks go down to 0.125 mm. Added vias use 0.45 mm copper and a 0.20 mm drill.

## First electrical review

Z_UDS_N has the most signal copper on the board at 189.351 mm across all branches. The new 174.721 mm section detours around the perimeter and uses 18 vias. Treat it as the first route to shorten. A shorter experiment of about 144 mm used 22 vias and crossed ground copper. It was rejected. TX_LO_N ranks second at 174.045 mm of total copper. Whole-net lengths include branches and exclude via barrels. Measure actual driver-to-receiver paths and loading for timing analysis.

These measurements sample the new branches on the final refilled board at intervals up to 0.025 mm. Each layer transition ends a continuous span. Locations are the first sample in the longest span in board coordinates, in mm. The totals include antipads. They flag places to inspect for return current detours. Electrical performance still needs analysis and prototype testing.

| Branch | Total outside GND mm | Longest span mm | Layer | Start x, y |
|---|---:|---:|---|---|
| Z_UDS_N | 30.396 | 1.520 | F.Cu | 48.31, 62.04 |
| Z_AS_N | 24.726 | 1.623 | B.Cu | 56.30, 87.95 |
| Z_LDS_N | 22.664 | 1.420 | B.Cu | 68.99, 85.85 |
| WAIT_SINK | 22.641 | 1.671 | F.Cu | 80.01, 56.15 |
| TX_LO_N | 16.076 | 1.419 | B.Cu | 16.91, 95.86 |
| Z_READ | 11.186 | 1.284 | B.Cu | 57.25, 79.49 |
| AMIGA_AS_N | 5.101 | 0.762 | F.Cu | 93.00, 44.01 |
| ACK_REQ | 4.034 | 0.930 | F.Cu | 52.05, 77.61 |

Review the U20 regulator loop, local ground access, host timing, QSPI, clock and differential USB paths against the selected fabrication stackup. Recheck all address and data lines after changes. Preserve J40 geometry, edge access and antenna keepout. Continue with conventional four-layer fabrication and check the quote against the £100 prototype ceiling.

## Manufacturing hold

At J1 the mounting holes are 0.1944 mm from ground pads A1, A12, B1 and B12 against the 0.2500 mm project rule. Verify the connector drawing and fabrication tolerances before changing the footprint or rule. Remaining findings comprise 58 silk overlaps, 64 silk over copper, one silk edge clearance and one library footprint mismatch. ERC disposition and assembly review remain open.

## Reproduce

From the hardware repository root with KiCad 10.0.8, matching Python bindings and the preceding R6 helpers, run

```sh
r=amiga/integrated-a500-r6
/usr/bin/python3 "$r/tools/r6-checks/check_host10.py" "$r/trials/host-09/candidate" --out /tmp/r6-host10
for check in host10_links host10_fill host09_links host08_links host07_links host06_power host10_review; do
  /usr/bin/python3 "$r/tools/r6-checks/$check.py" "$r/trials/host-10/candidate/"*.kicad_pcb
done
```
