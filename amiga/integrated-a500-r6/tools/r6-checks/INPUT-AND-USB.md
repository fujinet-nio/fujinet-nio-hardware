# FujiNet R6 — Trial 01 local checks

Keep the routed Trial 01 checkpoint. Neither experiment needs Kelvin. Both have already been run here with KiCad 10.0.8. The two JSON reports are included. No copper is approved or transferred. These experiments are independent and should not be chained together.

## Reproduce only if you want to inspect the candidate boards

Extract this zip. From the extracted directory, set SRC to the absolute path of the checked-project directory inside amiga/integrated-a500-r6/trials/01-long-20261227T170611Z-saboxuhu on the hardware checkout. Use the project with the inherited R5 basename. Run with the same KiCad 10.0.8 libraries and Python pcbnew bindings as the owner-run script.

```sh
/usr/bin/python3 r6.py probe "$SRC"
/usr/bin/python3 usb_names.py "$SRC"
```

Each command prints a new sibling directory. Open its candidate/integrated-a500-r5.kicad_pro. Only work on the candidate. Refill zones before judging ground returns. Do not commit temporary project trees by accident. The input PCB hash is checked. Keep the rest of the checked project at commit 79264627 as well. No installation, uploads, AI service, automatic git operations or long autorouting runs are involved.

## Evidence

The source is [R6 Trial 01](https://github.com/fujinet-nio/fujinet-nio-hardware/tree/e800778c/amiga/integrated-a500-r6/trials/01-long-20261227T170611Z-saboxuhu). Both copies had the same 75 open joins by net, zero schematic parity errors and 131 existing DRC findings matching by type and affected item IDs. Those include 4 J1 hole clearances, one library mismatch and 126 silk findings. Local library setup can affect library counts. The power test compares tracks/vias and runs a drill/paste screen. It reworks two nets, including GND. The USB experiment checks the pad mapping and net classes. Neither test establishes signal integrity, thermal performance, power-up, EMC or fabrication readiness.

### Input path

U8.5 (TPS259630 output) and U9.1 (LM66100 input) are 5.385 mm apart. Two GND branches block the direct connection. The original 0.20 mm path crosses to the back and returns to the front. The test connects U8.5 through C102.1 to U9.1 with 0.60, 0.45 and 0.35 mm front segments. Three new 0.45/0.20 mm through ground vias replace the crossing ground branches. Two VBUS_LIMITED vias disappear. Net board change is one extra via. The new ground connections require a return-path review.

| VBUS_LIMITED | Trial 01 | Probe |
|---|---:|---:|
| Summed track centreline including pad overlap | 41.95 mm | 5.45 mm |
| Layer changes on this net | 2 | 0 |
| Nominal track-only resistance | 103.32 mΩ | 5.30 mΩ |

A separate endpoint search treating pads as ideal conductors found 40.75 mm on the old path. Compare like for like using the summed lengths above. Resistance uses 0.01724 Ω mm²/m and 35 µm copper at about 20 °C, summed L/W. Overlap, vias, spreading, etching, temperature, contacts, devices and return conductors are not modelled. At 1 A the numerical values in mΩ are the same in mV. This is an illustrative current, not a prediction or a thermal rating.

## Routing policy for the next candidate

Use the named groups below as engineering review groups. No global class change is applied. The R6 project contains Default and USB90_F_In1. The two custom rules cover inner ground and via type. Kelvin additionally inferred eight power nets, reported no detected decoupling or switch-node role in the Trial 01 digest, and reported two GND width relaxations. The digest cannot tell us that every bypass capacitor was evaluated. Net class defaults alone are insufficient.

| Group | Decision |
|---|---|
| VBUS_C, VBUS_LIMITED, VBUS_PROTECTED, 5V_MAIN | Review J1 → U8 → U9 → U4 → U5 pins 11/12 in sequence. Use short wide paths or local pours, with deliberate short pad entries. Start by inspecting the tested U8–U9 change. Check U8 input routing next. Validate protection thresholds and device losses separately. |
| Main 3V3 | Start at L1.2. Size common trunks for downstream loads, then branches for their own loads. U5.14 is VOS and needs a quiet connection at the output cap. Never apply a main-trunk minimum indiscriminately to sense or fine-pitch stubs. |
| 3V3_BUS and 3V3_AON | Separate supplies. Preserve isolation. The repository allocates ≤100 mA to the host interface and 1.2 A before LED allowance to main 3V3. Do not assign 1.2 A to every input, branch or CPU pin. |
| BUCK_SW, BUCK_FB, RP_LX, RP_DVDD, RP_VREG_AVDD | Engineer U5 and U20 locally before ordinary routing. Check C24/C25, L20 winding orientation and PGND against the Raspberry Pi reference. Check U5 switch loop and sense path against TI. Power width alone cannot enforce these geometries. |
| Crystal, QSPI and USB | Keep outside the ordinary-net pass. Examine crystal loop and return, QSPI transitions and nearby ground continuity. USB needs independent pair geometry, reference and transition checks. |
| Remaining bus and control nets | Use the scoped runner only after the local decisions. Include control/timing review before acceptance. |

For DC sizing with the same 35 µm assumption, approximate minimum width in mm for a chosen trace drop is 0.493 × length in mm × current in A / drop in mV. For example, 50 mm carrying 1.2 A with 50 mV allocated to that trace alone gives 0.592 mm before allowances. This is an example, not an approved drop budget. Establish actual peak currents, permissible load voltage, source tolerance, via and device losses, return losses and thermal margin before fixing global widths. A class default is a routing preference. Use reviewed KiCad rules where a minimum must be enforced, and verify actual segments.

## Kelvin 0.2.0

- [Command contract](https://github.com/hridaya423/kelvin/blob/v0.2.0/crates/engine/src/core/pcb_route_contract.rs) and [protection](https://github.com/hridaya423/kelvin/blob/v0.2.0/crates/engine/src/core/pcb_route_protect.rs). Repeated --net selects what may be connected. Global --shove may move unrelated existing copper. No shove or unlock leaves existing tracks fixed by design. Compare the actual output. The saved R6 trials began unrouted and did not test this guarantee.
- [Standalone scripting](https://github.com/hridaya423/kelvin/blob/v0.2.0/crates/cli/src/once.rs) exposes the engine via kelvin do without MCP. The script has a 120-second overall ceiling. The board.autoroute command supports keep_nets, keep_regions_mm, unlock_nets, unlock_regions_mm and intent_overrides. A region selects connections with an endpoint inside, not a fence on their paths. Keep wins over unlock. Use a small preview first. The 30-minute route belongs on the separate pcb autoroute CLI. The short CLI lacks the full masks.
- [Pair matcher](https://github.com/hridaya423/kelvin/blob/v0.2.0/crates/engine/src/pcb/drc/dp_suffix.rs) and [fallback](https://github.com/hridaya423/kelvin/blob/v0.2.0/crates/engine/src/core/pcb_route_auto.rs#L605-L640). On a copy only, usb_names.py aliases six DM names to DN consistently in schematics, project and PCB. The component pin name USB_DM is unchanged. Names and net class assignment are necessary inputs, not proof of coupled routing. Do not merge renamed copper directly. Restore names and assignments consistently, update name-based checks and rerun parity. The existing 0.20 mm width and 0.15 mm gap are provisional. Require actual paired routing, layer and return continuity and verified fabrication stackup. No USB copper was generated.

### Optional ordinary routing stage

No stage is needed to inspect the results. After reviewing critical copper, use a separate candidate and one or more explicit open net names from ordinary.json, which lists the original 49 distinct Trial 01 bus/control nets. It deliberately excludes USB, CC2 and power. Example only, after reviewing timing and control implications:

```sh
/usr/bin/python3 r6.py stage "$SRC" --net /Z_D1 --net /Z_D6
```

Use the reviewed candidate directory as the next source. Each invocation takes a fresh copy. Kelvin has a 180-second internal budget for this small diagnostic and no shove, retry or force. Stage rejects existing copper geometry changes, new copper on other nets, new opens by net, no progress, changed project/rules, parity or new item-based DRC findings. Read review.json only after a successful exit. A failed run may leave scratch files. Counts and bounding checks cannot prove return continuity or invisible electrical quality. The runner assumes this R6 board format and through vias. It is deliberately conservative about resegmented tracks. No automatic continuation or transfer.

The installed Kelvin executable was unavailable in the review environment. The optional Kelvin invocation has not been exercised. The copy, native comparison and probe paths were exercised on KiCad 10.0.8. Synthetic guard tests rejected an old track removal, added finding, new open and changed structural summary.

A read-only example for the local scripting interface, source-checked only:

```sh
kelvin do "$SRC/integrated-a500-r5.kicad_pro" 'return kelvin.query("board.autoroute_intent",{nets:["/RP2350B and support/RP_LX","/Protected USB input/VBUS_LIMITED"],only_non_signal:false})' --json
```

## Electrical references

- [Board requirements, R8–R9](https://github.com/fujinet-nio/fujinet-nio-hardware/blob/e800778c/amiga/docs/a500-board-requirements.md)
- [Raspberry Pi hardware design with RP2350, regulator and oscillator](https://datasheets.raspberrypi.com/rp2350/hardware-design-with-rp2350.pdf)
- TI layout and pin references for [TPS2596](https://www.ti.com/lit/ds/symlink/tps2596.pdf), [LM66100](https://www.ti.com/lit/ds/symlink/lm66100.pdf), [TPS22917](https://www.ti.com/lit/ds/symlink/tps22917.pdf) and [TPS62130](https://www.ti.com/lit/ds/symlink/tps62130.pdf)
