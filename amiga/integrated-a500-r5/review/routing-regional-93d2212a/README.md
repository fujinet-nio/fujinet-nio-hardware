# Regional routing recovery checkpoint

Baseline: 93d2212a. The reviewable board is `accepted-usb/integrated-a500-r5.kicad_pcb`; the authoritative R5 is unchanged.

| Requirement | Implementation / check | Remaining limitation |
|---|---|---|
| Recover useful regional routing | D2-to-U2 PC_DN completed; C3 moved to (12.5,79), R2 to (22,80.5); local mux supply/ground escapes and FLASH_RP/FLASH_ESP/ESP_EN rerouted together | U1 PC branches, LINK and ESP USB paths remain open |
| Preserve accepted circuitry | All previously connected nets remain connected; no power/GND opens; RP USB copper unchanged; schematics and groups unchanged | Board still has 22 joins (baseline 23) |
| Ordinary four-layer manufacture | Through vias only; no filled/capped vias or drill/paste intersections | Final return-path, impedance and manufacturing review outstanding |
| Independent validation | Native KiCad schematic parity: 0; DRC: no new geometry findings, existing 4 J1 hole findings, U30 library mismatch, 53 dangling tracks and 10 dangling vias | DRC is not electrical sign-off |

The PC reference-plane sampler found 37 missing samples near D2, all already missing at the baseline; no newly missing samples. These require final review/correction, not an exemption. Summed PC copper lengths are not shared-net endpoint skew measurements. RP reference checks likewise found no new missing samples.

See `evidence/usb-verification.json`, `usb-drc.json`, `usb-reference-baseline.json` and before/after PNGs. C3/R2 positions and R6 reference are the only footprint-level changes. All 214 footprints remain front-side. No authoritative transfer or fabrication release.

Independent RP/flash and bus-buffer regional experiments are not accepted and must not replace this checkpoint until all displaced connections and geometry have been validated.
