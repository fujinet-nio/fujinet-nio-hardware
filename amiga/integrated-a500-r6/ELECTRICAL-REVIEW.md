# Amiga 500 R6 · Electrical review

**Working project** — [ER 11 candidate](trials/er-11/candidate/integrated-a500-r5.kicad_pro). The inherited R5 filename is intentional. Keep the root board, ER 07 and ER 10 unchanged. No manufacturing or promotion yet. Four layers, ordinary through vias and a £100 hard prototype ceiling. No cost or assembly quote yet.

**Resume at ER 12** using the ER 11 project. Check ESP32-S3 module antenna clearance on every layer and against the enclosure, SD access and routing, straps, reset, UART, LEDs and debug accessibility. Check that the firmware agrees with the mode table. Update this tracker and handover after each milestone. Carry findings below forward. Reopen a completed review only if its inputs change.

| Milestone | Scope and disposition |
|---|---|
| ER 01–04 | Bus and control return improvements, including strobe, TX_LO_N and WAIT_SINK. Final board-wide screen remains ER 14. |
| [ER 05](trials/er-05/README.md) | Retain RP regulator layout. L20 dot belongs on the DVDD end. Verify actual assembly. |
| [ER 06](trials/er-06/README.md) | Positive rail DC estimate under assumed loads. Ground, current transients and stability remain separate. |
| [ER 07](trials/er-07/README.md) | C37/C38 ground improvements. Input for ER 08–09. |
| [ER 08](trials/er-08/README.md) | Retain crystal circuit. Validate startup with SWD active and inactive. |
| [ER 09](trials/er-09/README.md) | QSPI and support reviewed. No new board. Preserve C87 and test flash timing. |
| [ER 10](trials/er-10/README.md) | 17 ground vias added. **Open power gates below.** |
| [ER 11](trials/er-11/README.md) | D2 and D3 changes, USB review. **Open protection and impedance gates below.** |
| ER 12 | ESP32, antenna, SD and peripherals. Next. |
| ER 13 | Amiga interface timing, 5 V tolerance, bus isolation, sequencing, reset, IRQ and XRDY safety. |
| ER 14 | Board-wide reference, timing, supply and signal regression. Resolve electrical gates or keep release blocked. |
| ER 15 | DRC/ERC dispositions, J1 clearances, connector fit, antenna/mechanical envelope, assembly and DFM. |
| ER 16 | BOM, actual component packages, availability, fabrication, shipping, tax and prototype cost. |
| ER 17 | Final native regressions and explicit promotion of the selected project. No automatic transfer. |

## Decisions still needed before fabrication

- ER 10 — coordinate U8 overvoltage limits with U9/U4 ratings. Resolve the U5 output network with the actual C117 ESR and capacitance, local AVIN and feedback layout, startup load and transient stability evidence. Verify U8 thermal pad, inrush, U95 limit and rail margins. Preserve cold-only mode changes.
- ER 11 — confirm the actual fab cross section and evaluate the remaining D2 supply inductance, D3 CC paths, disabled mux stubs, U1 reference gaps and ESP programming mismatch. Decide if additional local suppression or rerouting is warranted. No USB compliance claim.
- Current KiCad 10.0.8 baseline is zero opens and zero parity issues, with 128 DRC findings (four J1 hole clearances, 123 silk and one library mismatch). Historical ERC dispositions require a fresh check at ER 15. Do not waive findings on count alone.
- Separate physical bring-up from pre-order design review. First energise with the Amiga disconnected, current-limited supplies and bus arm open. Verify sequencing and absence of backfeed, power transients, oscillator, flash and USB before host testing. Require ER 13 safety review before any host connection.

## Reproduce ER 09–11

Use the previously committed R6 helpers, KiCad 10.0.8 Python bindings and CLI, and Python with NumPy and SciPy for the last two tools. Run from the hardware repo root under Bash. The baseline extractors use the saved PCB hashes. Rebuilds can have new item UUIDs, so use the shipped ER 10 checkpoint to rebuild ER 11.

```bash
set -e
r=amiga/integrated-a500-r6
t="$r/tools/r6-checks"
w=$(mktemp -d)
for n in 07 10 11; do
  p="$r/trials/er-$n/candidate"
  /usr/bin/python3 "$t/er09_11.py" "$p"/*.kicad_pcb "$w/$n"
done
for pair in 07-10 10-11; do
  a="$r/trials/er-${pair%-*}/candidate"
  n=${pair#*-}
  b="$r/trials/er-$n/candidate"
  /usr/bin/python3 "$t/check_er$n.py" "$a" --out "$w"
  /usr/bin/python3 "$t/er04_reference.py" "$a"/*.kicad_pcb "$b"/*.kicad_pcb > "$w/$n/nearby.json"
  for c in host10_links host09_links host08_links host07_links host06_power host02_bus host03_address; do
    extra=()
    case "$c" in host02_bus|host03_address) extra=("$r/trials/er-$n/er$n-check.json");; esac
    /usr/bin/python3 "$t/$c.py" "$b"/*.kicad_pcb "${extra[@]}" > "$w/$n/$c.json"
    diff -q "$r/trials/er-07/$c.json" "$w/$n/$c.json"
  done
done
/usr/bin/python3 "$t/er10_sites.py" "$r"/trials/er-{07,10}/candidate/*.kicad_pcb
/usr/bin/python3 "$t/er11_sites.py" "$r"/trials/er-11/candidate/*.kicad_pcb
python3 "$t/er11_modes.py" "$w/11/usb.json"
OPENBLAS_NUM_THREADS=1 python3 "$t/er11_field.py"
```

Path reports use explicit endpoints and collinear tees. They cannot resolve every contact through a pad or a copper overlap. A missing graph walk is not an open reported by KiCad. Ground-via distances exclude component holes. The ground sampler checks adjacent stored zone fill, not actual current flow. Native comparison separately refills and reloads each candidate. The main input path to U5 uses an explicit centreline approximation across touching copper fingers.
