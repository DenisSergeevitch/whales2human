# Reading the two assignments

26 December 2026 · @eugeneasib with OpenAI Codex · [T-3314](https://github.com/DenisSergeevitch/whales2human/pull/3314) · [original plan](plan.md)

Clarification before computing the rows. The reports and the two BLE table distances in [T-3307](https://github.com/DenisSergeevitch/whales2human/pull/3307) have been read. We reuse that metadata and no whale encounters. There is no caller, forecast horizon, recipient or training split.

Treat the 2019 deployment row as the spare for this test. In (a) go from the sounder mark to that row. In (b) go from the 2018 bottom estimate to the sounder mark. As the mark might repeat the 2019 table estimate, show the table-only version of (b) separately too. Do not average them. Positive components mean east and north. For each pair allow all four printed angular coordinates to vary in their half-digit boxes. Bound each component separately, using the full range of mean latitude for the cosine. Combine the nearest and farthest component magnitudes by the Euclidean norm. This slightly enlarges the rounding envelope. Check the far end against the actual box corners.

For each target D and vertical difference h of 0 or 32 m take the absolute difference between sqrt(D² − h²) and the printed horizontal separation. Also report the smallest gap to the rounding envelope, a lower bound. Halve each for a common radius. No assumed clock, speed, depth model or survey error is learned here. A dated identification of both targets with independent ranges is the missing discriminator.
