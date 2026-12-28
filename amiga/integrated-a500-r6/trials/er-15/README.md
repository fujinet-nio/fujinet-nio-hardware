# ER15 · Mechanical fit, assembly and design rules

**Recommended for continued review — [J1 trial](j1-trial/integrated-a500-r5.kicad_pro).** The [comparison board](candidate/integrated-a500-r5.kicad_pro) keeps the stock connector. Both derive from the [power trial](../power-review/README.md), including the supervisor HOLD, proposed power parts and SD pull-ups. ER11 is untouched. No order, production exports, connection to a host or promotion. [Open findings](../../FINDINGS.md).

| KiCad 10.0.8 with zone refill and schematic parity | DRC | Opens | Parity | ERC |
|---|---:|---:|---:|---:|
| Power trial | 128 | 0 | 0 | 31 |
| [Presentation changes only](drc.json) | 4 | 0 | 0 | 31 |
| [J1 corner trial](j1-drc.json) | 0 | 0 | 0 | 31 |

[Mechanical measurements](mechanical.json) · [Reference changes](changes.json) · [ERC records](j1-erc.json) · [Individual dispositions](erc-dispositions.csv) · [Assembly index](assembly-index.csv) · [Contact map](J40.csv)

All 214 footprint positions, orientations, values and lock states match the power trial. Track, via, zone and group blocks match. The project and custom rule files are byte-identical. No new rule exclusions. The native findings refer to the existing enabled checks. ERC reports match the power trial sheet for sheet. Thirty inputs originate at the external host. The remaining U9 ST connection is permitted by [TI, LM66100 pin 5](https://www.ti.com/lit/ds/symlink/lm66100.pdf). These are documented dispositions, with controls and contact orientation still requiring physical checks.

## J1 · One corner on each outer ground land

![Connector clearance comparison](R6-ER15.png)

The two physical lands each carry two logical pads, A1/B12 and A12/B1. The [GCT USB4105 B4 drawing](https://gct.co/files/drawings/usb4105.pdf) specifies 0.60 × 1.15 mm outer lands and 0.65 mm locating holes at 5.78 mm pitch. The stock KiCad roundrect has radius 0.15 mm. Its nearest gap is hypot(0.65, 0.16) − 0.15 − 0.325 = 0.1944 mm. The saved polygon approximation slightly overestimates the original rounded gap. Use native DRC for that figure.

The local trial clips only the corner nearest each hole, 0.30 mm along each edge. All pad centres, outer bounds, hole sizes and positions, signal pads, VBUS pads, shield slots and traces stay fixed. New minimum distance is hypot(0.50, 0.31) − 0.325 = 0.2633 mm. KiCad polygon checks independently find that value on all four entries. The full 0.250 mm design rule still applies.

**Outstanding manufacturing decision.** This departs from the rectangular drawing. Copper, mask opening and paste follow the corner cut. Each land loses about 0.0402 mm² or 6.0% of the original roundrect. Check the actual tail overlap and stencil aperture with the assembler. Ask the fabricator to accept the nominal hole registration and mask web. A 0.0133 mm design margin over the rule does not guarantee finished clearance. Keep the stock copy for comparison. Do not silently relax the rule or assume acceptance. The default USB4105-GF-A stake length is 0.95 mm. Confirm the soldering process and actual board thickness.

## Silkscreen, module and stuffing

- All 123 silk warnings cleared. Of 71 references processed, 60 were placed on front silk and 11 moved to F.Fab to avoid ambiguous or off-board printing. These are C117, C25, C29, C34, C35, D131, H1, H2, R11, R8 and U46. The assembly index supplies exact coordinates. It is not a pick-and-place file. Keep the NOT FOR FABRICATION legend until release.
- U30's 62 pad entries agree with the installed KiCad footprint on number, position, size, drill, layer set, shape and rotation. The three outline changes shorten two silk lines at the board edge and put the outer line on F.Fab. A project-local copy retains these changes and the RF exclusion. Do not overwrite it with the generic library version. The U30 and J1 variants derive from KiCad 10 RF_Module and Connector_USB footprints, respectively, under the [KiCad library licence](https://www.kicad.org/libraries/license/). Changes are identified above.
- R37/R64 both measure 0.90 × 0.40 mm lands on 0.80 mm pitch with a 2.60 mm outer span, within [Bourns CAT16-F4, p. 3](https://www.bourns.com/docs/product-datasheets/catcay.pdf). Retain 10 kΩ isolated arrays. C117 pin 1 is 3V3 at (41.7,96), left in component view. Negative is right. L20 dot goes to pad 2, RP_DVDD at (55.7,68.65), right in component view. Inspect both physically. Fit one LED option per channel, J60 open.
- Four copper layers. The project lists 1.581 mm thickness. Confirm actual supplied tolerance against the socket. Of 920 routing vias, 916 use 0.45/0.20 mm diameter/drill and four use 0.60/0.30 mm. The [published fabrication screen](https://jlcpcb.com/capabilities/pcb-capabilities) distinguishes vias from component holes. The 0.45/0.20 geometry sits on the listed cost boundary. No quotation or factory DFM has been obtained. [Drill screen](fit.json) flags no routing via drills in pasted pad shapes. Inspect footprint-owned plated holes at U5 (4), U20 (9) and U30 (12) separately for paste coverage and solder wicking. This check excludes those from the routing-via count.

## Fit and service access

[Print the A4 SVG at 100%](R6-fit-A4.svg). Measure the 100 mm bar first. The figure is a component-side projection for fit checks. It omits socket depth, cable boots, vertical envelopes, enclosure details and most internal parts. Do not use for drilling.

- Board x −6 to 105 and y 3.5 to 120.5 mm, 111 × 117 mm. Four Ø3.2 mm mounting holes at (18,7), (83.5,7), (83.5,117), (−2.5,117). Minimum centre-to-edge 3.5 mm. A 7 mm washer would be tangent to an edge. The closest other pad bounding box at H2 starts 4.391 mm away, on C113. Check both sides for screw head, washer, post and trace clearance. Use insulated hardware during fit checks.
- J40 is a soldered female socket, not a set of mating gold fingers. 43 opposed pairs, 2.54 mm pitch, 106.68 mm between first and last centres. All odd contacts on front, even on back, no paste. Each 9.50 × 1.65 mm land ends 0.584 mm short of the edge. The project names Wing Tat ED86BGFBK as the reference. Check real terminal pitch, slot fit, orientation, solder access and alignment with the A500 housing. Ring out all 86 contacts unpowered against the intended motherboard before any live test. Internal numbering alone cannot prove orientation.
- [Hirose DM3AT drawing](https://www.hirose.com/product/download/?distributor=chip1&lang=en&num=DM3AT-SF-PEJM5&type=2d) gives 16.75, 17.55 and 21.55 mm for overtravel, locked and ejected positions. With footprint rear x 11.025, card edge is at x −5.725, −6.525 and −10.525 mm. Locked protrusion is only 0.525 mm. Release requires pressing 0.275 mm inside the PCB edge. Recess the case around the card and test with a fingertip. Ejected projection is 4.525 mm. J1 body projects about 0.675 mm. Check actual plug insertion.
- U30 antenna projects 5.75 mm. Retain the ER12 enclosure clearance target. Check surrounding metal, wiring and LED leads. J31 and the nearest J2 pins are only about 4.26 mm centre to centre. Test both with a UART plug and shunt fitted. J20 pin 1 is a reference only. Verify switches, shunt access and both probes in the final case.

## Repeat from repository root

Use KiCad 10.0.8 with configured symbol/footprint tables and the repository libraries. Adjust the library root if installed elsewhere. Use a fresh sibling under trials so the symbol table relative path resolves. Python with Matplotlib renders the illustrations.

```bash
set -eu
r=amiga/integrated-a500-r6
t=$r/tools/r6-checks
src=$r/trials/power-review
w=$r/trials/check-er15-local
mkdir "$w"
lib=${KICAD10_FOOTPRINT_DIR:-/usr/share/kicad/footprints}
/usr/bin/python3 "$t/er15.py" "$src/candidate" "$w" "$lib/RF_Module.pretty/ESP32-S3-WROOM-1.kicad_mod"
python3 "$t/er15_j1.py" "$w/candidate" "$w/j1-trial" "$lib/Connector_USB.pretty/USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal.kicad_mod"
for n in candidate j1-trial; do
  tag=""
  if [ "$n" = j1-trial ]; then tag=j1-; fi
  p=$w/$n/integrated-a500-r5
  kicad-cli pcb drc --refill-zones --schematic-parity --format json -o "$w/${tag}drc.json" "$p.kicad_pcb"
  kicad-cli sch erc --format json -o "$w/${tag}erc.json" "$p.kicad_sch"
done
/usr/bin/python3 "$t/er15_check.py" "$src" "$w"
python3 "$t/er15_figures.py" "$w"
```

ER16 can price the J1 trial subject to the register. Do not issue an order or manufacture from these review files.
