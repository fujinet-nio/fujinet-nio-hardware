# R5 ERC dispositions before fabrication

All **31** existing ERC findings have individual records in
[erc-dispositions.csv](erc-dispositions.csv), with sheet, item UUID, pin and net.
The fresh [ERC output](erc.json) matches the previous 31 findings exactly after
the USB naming-only correction. No ERC exclusion or severity change was added.

| Findings | Disposition and evidence |
| --- | --- |
| 30 × J40 `pin_not_driven`: A1–A23, R/W, AS, UDS, LDS, DTACK, BERR and RST | Accepted external-interface modelling findings. The host's drivers/pull-ups are outside this board schematic; the connector input pins cannot supply KiCad's internal output-driver evidence. Check the individual net names in the CSV against the [86-pin map](../../../docs/expansion-to-zorro-pin-map.md). This does not claim that DTACK/BERR/RST are unidirectional at system level. FujiNet remains subject to its existing buffered/open-drain bus contract. |
| 1 × U9 ST open-collector output on GND | Accepted manufacturer-specified unused-output termination. [TI LM66100 datasheet SLVSEZ8A](https://www.ti.com/lit/ds/symlink/lm66100.pdf), section 5, pin 5, explicitly permits grounding ST when unused. Native pad read-back confirms U9.5 on `/GND`. No circuit change is required. |

These dispositions close the interpretation of the current ERC list, not the
fabrication gate. Before fabrication, rerun ERC and compare identities; any new
finding requires a new disposition or correction. Independently require complete
connectivity and PCB DRC review, including the existing J1 locating-hole clearance
decision and intentional U30 library mismatch. Host power-state and bus-disable
prototype tests remain in the existing acceptance plan; this review does not
reopen that architecture.
