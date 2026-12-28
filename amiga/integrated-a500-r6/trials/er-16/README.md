# ER16 · How much to test R6 in the UK?

28 December 2026 · [Register](../../FINDINGS.md) · [Interactive calculator](R6-ER16.html) · [Line costs](budget.csv)

**C01 remains on hold.** Aim near £100 and flag a whole prototype order reaching £200 for review. Neither number authorises spending. Keep four layers. Seek one assembled board first. The cheapest model depends on skilled local reflow and inspection being available free. Do not assume a first-time builder can hand-solder the hidden pads. No board, BOM or personal data was uploaded to a supplier.

| Example order | PCBs + delivery | Parts + parts freight | Assembly + supplies | J40 | Total incl VAT |
|---|---:|---:|---:|---:|---:|
| One built locally, four bare spares | £71.26 | £78.00 | £21.60 | £16 | £186.86 |
| Two built locally, three bare spares | £71.26 | £131.85 | £21.60 | £32 | £256.71 |
| Seven difficult placements per board at factory, two completed locally | £71.26 | £131.85 | £47.39 | £32 | £282.51 |
| All SMT at factory, two finished locally | £71.26 | £158.25 | £135.13 | £32 | £396.64 |

Totals use unrounded inputs. These are sensitivity cases. No supplier confirmed assembly eligibility, quantities, parts prices, postage or DFM. A factory sourcing its own parts could change the comparison considerably.

## A useful quote request

Ask for the total delivered to Great Britain for five PCBs with **one** top side populated if offered, otherwise two. Include all SMT materials, loader fees, inspection, setup, overage, VAT and handling. Leave J40, switches, headers and J1 shield soldering for local completion. Ask if the standard four-layer process accepts the vias and J1 lands below. Request actual stack and copper data, no substitutions or production. Resolve H01 before supplying a purchase BOM.

For one assembled board reserve £16 for the socket, £7.20 consumables and £29.60 for local parts and shipping (£2.67 + £22, taxed). That leaves **£147.20 delivered** for the entire factory order at the warning line. For two, reserve £32 + £7.20 + £32.81, leaving **£127.99**. Buying the headers and switches locally without the £22 freight would raise either limit by £26.40. Subtract paid finishing, tools and any extra charges first. A quote replacing these costs must replace the corresponding model rows, not be added to them.

## Bare boards

[JLC calculator](https://cart.jlcpcb.com/quote?stencilLayer=4&stencilWidth=111&stencilLength=117&stencilCounts=5&plateType=1) · [Supplier rules](https://jlcpcb.com/capabilities/pcb-capabilities). Re-enter options when reopening. Five 111 × 117 mm singles, four layers, nominal 1.6 mm FR4, green, white silk, 1 oz outer and inner, lead-free HASL, plugged vias, unspecified stack. Confirm 1.581 mm design, 35 µm copper and 0.1855/1.03/0.1855 mm dielectric spacing or recalculate USB. Confirm finish flatness, plugging and paste with assembler. J40 uses solder tails, no mating gold fingers.

- Observed $55.48 before selecting precision vias. Engineering $25 + board $8.10 + finish $5.30 + inner copper $17.08. Use only as a conditional base. The calculator help states multilayer 0.20 mm holes with diameter ≥0.45 mm avoid the extra charge. All 916 small routing vias meet this exactly. The other four are 0.30/0.60 mm hole/land.
- Selecting the 0.20/(0.30 or 0.35) mm option gave $94.66 including TG155 $3.63, drill $18.15 and four-wire testing $17.40. This is a smaller land class. The 0.25/(0.35 or 0.40) option gave $94.12. Neither represents the actual pad combination. The high case raises the single local build to £224.47. Do not resize vias on this evidence.
- Separately confirm component holes U5 4 × 0.20/0.50, U20 9 × 0.25/0.60, U30 12 × 0.20/0.60 mm. Check solder wicking and stencil. J1 has four plated stakes and two 0.65 mm locating holes. [ER15](../er-15/README.md) chamfer and shield joint review still required.

## What the model counts

KiCad 10.0.8 [schematic export](kicad.csv) matched 210 PCB references, values and footprint names. H1–H4 mechanical only. Omit J130–132 when fitting D130–132. 198 front paste placements + J40, SW1–4, J2, J20, J31 and J60 = 207. Add one mode shunt and one loose spare. Leave J60 open. No enclosure, screws, cables, power supply, tools, failed builds or paid labour.

[Price inputs](prices.json) are indexed DigiKey UK snapshots, potentially stale. Of 77 lines excluding J40, 62 have catalogue prices and 15 have explicit allowances in [the checker](../../tools/r6-checks/er16.py). Ignore unmatched search terms without tiers. Search keys are cost proxies only. The single set is £42.752 catalogue plus £14.20 allowances ex VAT. For each line choose the lowest extended price among captured breaks up to twice demand or ten units, whichever is greater. No guarantee of stock or minimums. Ten priced lines showed zero in indexed data, including U30 and U5. Verify every line again. J40 Wing Tat ED86BGFBK has a separate £16 delivered allowance (£12–20 sensitivity). Verify exact terminal geometry, pitch and orientation. No equivalent accepted.

- R102/R103 must retain 0.1% and 25 ppm/K. Confirm uncommon 34.4k, 67.5k and 312k sourcing before release. Never silently round resistor values. Check C7/C8 X7R, C101 C0G, custom C23–25 and R24 land fit, effective capacitance under bias and C117 polarity/ESR. C113 is a different part. U60/U90/U91 include a price for the held N variant only. Do not order it.
- [U3 datasheet](https://www.onsemi.com/pdf/datasheet/fusb303b-d.pdf) lists a 12-lead 1.6 mm square package. Board uses a TI-named X2QFN pattern with eight 0.20 × 0.65 and four 0.85 × 0.20 mm lands. Overlay vendor drawing and check pin one, numbering, paste and mask before release. Same body size alone proves little.
- [DigiKey UK delivery](https://www.digikey.co.uk/en/supplier-centers/gtk) model assumes £22 below £65, otherwise free. Single supplier assumed. Taking the basket from £56.952 to £65 with useful spares saves £16.74 after VAT versus paying freight (£203.60 total). Splitting stock across vendors can erase that saving.
- Budget assumptions £0.80/USD, £15 PCB shipping, £12 local stencil and £6 consumables before [20% VAT](https://www.gov.uk/vat-rates). No extra VAT on delivered J40. [Import treatment](https://www.gov.uk/goods-sent-from-abroad/tax-and-duty) depends on consignment and collection method. Recheck duty, handling and currency at quotation. Never add VAT twice.
- [Economic PCBA tariff](https://jlcpcb.com/help/article/pcb-assembly-price) uses $8.18 setup, $1.53 stencil, $0.0016 per estimated joint and $3.07 per extended type. Assume eight X-ray inspections at $1.64, six chargeable types for U1/U2/U3/U5/U8/U20/U30 or 35 of 72 for all SMT. Unique front paste pad centres per board are 193 or 930, a billing proxy. Factory parts replace retail lines at 1× by default. Partial assembly assumes remaining work can be done without an extra stencil. Check actual fees, manual solder, panel area, compatible reflow sequence and test. Every ten extra extended types add £29.47 incl VAT.

## Repeat

From R6 with KiCad 10 Python bindings, run `python3 tools/r6-checks/er16.py` against the saved export and ER15 J1 board. The script pins the PCB hash, checks references and writes budget.csv and model.json. For a fresh comparison export with `kicad-cli sch export bom -o /tmp/er16.csv trials/er-15/j1-trial/integrated-a500-r5.kicad_sch` and compare to kicad.csv. The HTML embeds the model.json snapshot for offline use. Refresh that embedded constant if repricing. Do not use the cost table as an order BOM. No changes to copper, schematic, stack or release status.
