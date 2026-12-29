# Post-result selection check

After the zero observed flags and successful exact plants we found an additional
[upstream filter](https://github.com/DenisSergeevitch/whales2human/blob/a22abeee7232d81ccc30833fad54fabc93708b8d/experiments/whale-minutes/tables.py#L66-L72)
beyond explicit echo removal. Before counting its impact, apply
[copy_share](https://github.com/DenisSergeevitch/whales2human/blob/a22abeee7232d81ccc30833fad54fabc93708b8d/experiments/adeon/neighbours.py#L66-L78)
to every [plant](lagplant-plan.md) on eligible shared pairs including positives,
before re-clipping, using seconds in float64. Also show the supplied clipped
pair. Start at the later first time, step 60 s while before the earlier end.
Within [s,s+60) for the target and [s−3,s+63) for the other require at least
20 clicks each. Histogram all differences other minus target strictly within
±2.6 s on numpy.arange(-2.6,2.604,.004). Divide largest adjacent-bin sum by
target count. Reject at maximum >=0.25 across both orders and all windows.
Count how many diagnostic flags survive this pairwise filter, separately in
development and test. Expect every exact plant to be screened out. This is
a selection simulation on exported sequences, without the original discarded
tracks, full recording context or upstream detector.
