# R5 routing continuation from 10260148

Internal recovery checkpoint: **60 → 50 open joins**. Candidate only; authoritative R5 is unchanged. Not for fabrication.

Completed Z_A14, HOST_RESET_N, AMIGA_D1, Z_D1 and Z_D15; reduced main 3V3 opens from six to three and connected both sets of duplicated USB-C data contacts. The PC USB trunk remains unfinished.

Native saved-board DRC finds zero schematic-parity findings and no new clearance, short, track-width or hole-spacing violations. Existing four J1 hole-clearance findings and U30 library mismatch remain. There are 69 dangling-track and 21 dangling-via findings; partial routes are retained for continuation.

All 214 footprints, labels, pad nets, locks and groups are unchanged. All 1,450 protected original copper items are unchanged. The 1,316 through vias have no drill intersections with pasted pads, and none require filling/capping. Rules and schematics are unchanged. No net's open-join count increased.

Native PNS operations commit before saving. KRT data batches that split power connectivity were rejected. Accepted new KRT power branches were widened to 0.20 mm and independently rechecked. MCP add_via fails on a KiCad 10 enum mismatch, so checked via sites were instantiated through the native pcbnew API; no tooling changes were made.

See [candidate](candidate/integrated-a500-r5.kicad_pcb), [verification](evidence/verification.json), [critical preservation](evidence/critical-preservation.json) and [DRC](evidence/final-drc.json). Further small control/power routing and targeted tail cleanup are in progress in this same work session.
