# R6 lessons
R5 dense-layout Kelvin tests closed none of 15 selected joins, even with shove. This is evidence about populated R5, not clean R6. Start from actual pad ordering; test routing before freezing placement. A buffer rotation can remove crossing pressure; chip and bypass geometry must be assessed together.

Native pcbnew removed-object wrappers must remain referenced until save/process exit in this environment. Temporary group/zone deletion lists caused SWIG lifetime errors during clean-copy preparation. No failed initialisation modified R5; the saved clean copy is the recovery point. Do not repeat initialisation.

Initial placement checks caught and cleared cell-boundary overlaps before routing. Matching TX/RX channel direction matters more than independently minimizing each buffer distance. No R6 routing trial yet; no failed-routing conclusions yet.

Native DRC truncates unconnected listings at 499 on this board. Use pcbnew BuildConnectivity/RecalculateRatsnest/GetUnconnectedCount(False) for the full join count (736 before trial); choose routing nets from actual pads, not the truncated list. This was corrected before the initial trial ran.
