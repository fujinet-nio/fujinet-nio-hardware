# R6 lessons
R5 dense-layout Kelvin tests closed none of 15 selected joins, even with shove. This is evidence about populated R5, not clean R6. Start from actual pad ordering; test routing before freezing placement. A buffer rotation can remove crossing pressure; chip and bypass geometry must be assessed together.

Native pcbnew removed-object wrappers must remain referenced until save/process exit in this environment. Temporary group/zone deletion lists caused SWIG lifetime errors during clean-copy preparation. No failed initialisation modified R5; the saved clean copy is the recovery point. Do not repeat initialisation.

Initial placement checks caught and cleared cell-boundary overlaps before routing. Matching TX/RX channel direction matters more than independently minimizing each buffer distance. Trial 01 ran on the complete provisional placement; see result below.

Native DRC truncates unconnected listings at 499 on this board. Use pcbnew BuildConnectivity/RecalculateRatsnest/GetUnconnectedCount(False) for the full join count (736 before trial); choose routing nets from actual pads, not the truncated list. This was corrected before the initial trial ran.

Trial 01 (Kelvin 0.2.0, 211 selected nets, --shove, --force, internal/external 600 s): timed out after 600.080 s with empty logs and no saved copper. The input/output have 736 native joins. This does not establish that the placement is blocked, nor that no internal routes were found. A retry is worthwhile only under a reviewed plan that yields partial saved evidence; no placement-specific retry is justified by this result. Second trial unused.

For the approved long repeat, eliminate the external watchdog so Kelvin can complete its own save/check path under the 12-hour internal budget. The preparation-only runner test validated extraction and post-checks without consuming a routing trial. Long-run routing outcome remains unknown.
