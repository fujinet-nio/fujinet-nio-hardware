# R6 lessons
R5 dense-layout Kelvin tests closed none of 15 selected joins, even with shove. This is evidence about populated R5, not clean R6. Start from actual pad ordering; test routing before freezing placement. A buffer rotation can remove crossing pressure; chip and bypass geometry must be assessed together.

Native pcbnew removed-object wrappers must remain referenced until save/process exit in this environment. Temporary group/zone deletion lists caused SWIG lifetime errors during clean-copy preparation. No failed initialisation modified R5; the saved clean copy is the recovery point. Do not repeat initialisation.

Initial placement checks caught and cleared cell-boundary overlaps before routing. Matching TX/RX channel direction matters more than independently minimizing each buffer distance. Trial 01 ran on the complete provisional placement; see result below.

Native DRC truncates unconnected listings at 499 on this board. Use pcbnew BuildConnectivity/RecalculateRatsnest/GetUnconnectedCount(False) for the full join count (736 before trial); choose routing nets from actual pads, not the truncated list. This was corrected before the initial trial ran.

Trial 01 (Kelvin 0.2.0, 211 selected nets, --shove, --force, internal/external 600 s): timed out after 600.080 s with empty logs and no saved copper. The input/output have 736 native joins. This does not establish that the placement is blocked, nor that no internal routes were found. A retry is worthwhile only under a reviewed plan that yields partial saved evidence; no placement-specific retry is justified by this result. Second trial unused.

For the approved long repeat, eliminate the external watchdog so Kelvin can complete its own save/check path under the 12-hour internal budget. The preparation-only runner test validated extraction and post-checks without consuming a routing trial. Long-run routing outcome remains unknown.

## Owner-run extended Trial 01 — reviewed
The identical placement/scope completed in 1749.645 s with a 12-hour internal budget and no external watchdog: 736 → 75 joins. Thus the earlier ten-minute timeout did not establish a layout failure. Walkaround closed 655, shove added six; 20 of the remaining joins are excluded USB, 55 are targeted opens. No need to repeat the same full-board run.

Connectivity is useful but power/clock quality remains separate: RP_LX and two DVDD joins are open, connected main rails are narrow/branched, QSPI uses two vias per signal, and XOUT uses two vias. Ground-plane continuity must be checked around antipads even when no inner signal tracks exist. Prioritise critical circuits and USB space before locking the 661 completed connections. See the extended trial REVIEW.md and metrics; no further routing occurred during review.

## Revised placement preparation
Matching TX/RX channel order alone missed the physical separation from J40: its data pins are at y=87.4–115.34 mm. Evaluate host branches and MCU branches together. Trial 02 reduces combined data HPWL 45.6% but increases RP-side data and non-data bus estimates; only the owner-run comparison can establish whether that trade improves routability. Native checks preserve the x=87 mm connector exclusion and the RP cell rigid geometry; no electrical pin swaps or routing performed.

Preparation-only runner check passes without starting Kelvin: this verifies disposable copying and all validation plumbing before an expensive owner run. The long-run result, not HPWL alone, will decide whether revised placement is better.

## Trial 02 result — placement HPWL was not a routing predictor
The 45.6% lower combined-data HPWL did not improve end-to-end completion: host-data open nets fell 14→7, but joins only 14→12 and RP data joins rose 2→6. D3–D7 each became split into three islands (two missing joins). Total opens 75→92, with 20 excluded USB in both. Shorter total saved copper/fewer vias partly reflects missing routes. Match both net completion and island count, and review control/address fallout.

Both broad trials complete in about 29 minutes; more runtime is not indicated. RP_LX improves in Trial 02, while VREG_AVDD, crystal XIN vias and buck-feedback transitions regress. Neither establishes critical-route quality. Retain Trial 01 as the lower-rework baseline; a hybrid is a hypothesis, not a demonstrated win. Stop broad trials and seek a scoped engineered critical-routing pass. Evidence: trials/02-long-20261227T180726Z-fw6xcblg/REVIEW.md.
