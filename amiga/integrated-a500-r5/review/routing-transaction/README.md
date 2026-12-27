# Native PNS transaction lifecycle: confirmed

The independent review identified the cause of the misleading zero-copper
results. **Our old `follow; finish; abort` sequence cancelled provisional
placement.** The bridge also tested BOARD net length before the line placer
published it, incorrectly reporting that `follow` was stuck.

No KiCad routing algorithm, electrical rule, layer configuration or placement
was changed for the test or fix.

## Controlled test

Input: the pre-D2 candidate from f00ce2eb at
`../routing-local-completion/candidate/integrated-a500-r5.kicad_pcb`.
Use its unchanged `.kicad_pro`, `.kicad_dru`, schematics and libraries beside it.
Both cases use single-conductor shove policy and 0.20 mm width. The only requested
connections are D2 PC_DP (2.8625, 81.05) → (5.1375, 81.05) and PC_DN
(2.8625, 82.95) → (5.1375, 82.95), on F.Cu. Intermediate moves are at x = 4 mm.

| Saved result | Copper items (tracks + vias) | Added | Open joins |
|---|---:|---:|---:|
| Input / old follow–finish–abort control | 6,173 | 0 | 78 |
| Unpatched start–move–finish–commit | 6,175 | 2 | 76 |
| Patched explicit-commit sequence | 6,175 | 2 | Same two trace geometries |
| Patched follow–finish–commit | 6,175 | 2 | Same two trace geometries |
| Patched follow–finish–abort | 6,173 | 0 | Input copper unchanged |

Each committed link is a straight 2.275 mm trace, 0.20 mm wide, F.Cu only.
The comparison asserts identical existing copper UUIDs and geometry and identical
new geometry across the three committed cases. Native refill and DRC on control
and explicit-commit outputs find no new copper violations. These test boards
are incomplete R5 boards, not DRC-clean fixtures.

Raw control and raw commit outputs each have 29 extra-footprint parity findings
in this test arrangement. This does not differ with commit and was not expanded
into a separate serialization investigation. Production work uses native
copper-only import into the original candidate, preserving footprint/group
metadata and original copper identities, followed by parity verification.

## Narrow correction

`tools/kicad/pns/prepare_source.py` still starts from pinned sources. It now:

- Measures line-placement progress using native provisional placement state.
  The differential placer's existing published-length criterion is retained.
- Reports staged coordinates separately from actual committed additions/removals.
- Requires explicit commit before saving or starting another pending route.
- Rejects further movement after placement ends until commit or abort. This
  also avoids continuing an ended via placement with invalid active state.
- Preserves abort as cancellation. Commit already called the correct native API;
  its redundant StopRouting call was removed and reporting made explicit.

`ROUTER::CommitRouting()` invokes `CommitPlacement()` and then `StopRouting()`.
No files under KiCad's `pcbnew/router/` were edited. Bridge replacements assert
that their pinned source fragments match before applying.

The existing native routing fixture was rerun with explicit commit: **zero DRC
violations and zero unconnected items**, with its original 95.5121/92.9307 mm
pair lengths. A negative test confirms pending `save` creates no output file
and moving an ended placement is rejected; the following commit still saves
exactly one trace. Cancellation saves no new copper.

## Evidence and reproduction

[Comparison/read-back](evidence/comparison.json),
[old control log](evidence/control.log),
[unpatched explicit-commit log](evidence/explicit-commit.log),
[corrected follow log](evidence/patched-follow.log),
[cancellation log](evidence/patched-cancel.log),
[transaction guard log](evidence/guard.log),
[fixture DRC](evidence/fixture-drc.json).

The `.pns` scripts are retained in `evidence/`. To repeat, copy the pre-D2 project
to a disposable directory, place the scripts there and invoke the existing
`tools/kicad/pns/run` runner. Keep the original project basename for independent
checks. Refill output zones, run native DRC and compare saved copper. The old
control still intentionally cancels its work; its original misleading `follow`
log is retained from the unpatched executable. The new executable hash is in
`comparison.json`; original binary SHA256 was `e29674e21fa6727a8c8e28cbbd59ba278f6a99f0c1446f0734275c6197cf7b61`.

Directed routing resumed from 08086e12 in
[the next candidate](../routing-native-committed/README.md). Authoritative R5
remains unchanged.
