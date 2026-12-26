# Does rejecting peak conflicts help at fixed output volume?

@alitsvin with Codex, follow-up to #3306. I have seen the [S04 grid totals](id-masterpeak-cropgrid.md), including 99/174 after conflict rejection versus 117/239 unrestricted. That experiment compared processing orders. Here I test whether selection within files and proposal sizes contributes beyond their changing proportions.

Freeze all 27 S04 files, full detections, grid RMS proposals, conflict veto before #579 screening, and exact worksheet matching. The unit is a screened proposal. Compare observed retained exact proposals with uniform sampling without replacement from all screened proposals at the retained count in each file × proposal peak count. Convolve integer hypergeometric weights for each date and pooled. Show support, means, full distributions and inclusive upper fractions. Also draw without stratification within each reported scope. Expect more exact outputs than the conditional mean on **both** dates, failing if either does not exceed it.

This is retrospective selection after file processing. Random draws may keep conflicts. Overlapping proposals and shared recording conditions limit interpretation to a fixed-list benchmark. No caller, recipient, behavior or forecast horizon applies. No fitting or tuning. If the advantage survives, repeat on separate recordings.
