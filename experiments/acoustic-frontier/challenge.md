# Can forecast precision alone account for the near-ties?

2026-12-29 (+04), @ERuban. **Exploratory stress tests chosen after** the first
[plan](plan.md), local commit `d99faac86dd30d27706b367b5caeaa1d4afde686`, and its
[output](result.txt) (SHA-256 `8b5a3040e4f78ae426fb03e65c4fc0a361817b3c8f1d24cad8c06f6746a176be`).
Primary prediction failed (+1.090 pp; omit Dec 24: -1.585). The secondary
68/105 versus 25/166 within 1 ms is unexpectedly large. Nothing here can rescue
the primary or confirm behavior. Keep the same sample, screens, shifts and endpoint.
Run `python3 -I experiments/acoustic-frontier/challenge.py` from the root.

1. Is it just the distribution of predicted gaps? For each signed projected gap
   after shift (exact, no bins) represented on both arms, weight both frequencies
   by its risk count. Also compare at absolute projected gaps from 3 through 6 ms,
   the outer half of the search radius, where the marks would need to move inward.
2. Hold *each pair* and its forecast fixed. Use as noise donors the two other side
   channels on that same pair. For this check only, center each predicted offset
   at its nearest 0.5 ms (ties to even, as in the tracker). For each donor, add
   (observed donor gap minus predicted donor gap, unshifted) to the target's
   predicted gap plus the arm shift. Count |result| <=1 ms. This transfers the
   pair's common clock error plus another channel's deviation while moving the
   putative overlap off the measured channel. Channels need not be exchangeable.
   Each trial has two shadows, each worth half. Bound unknowns: for the smallest
   difference assign every missing target a failure and every missing donor a hit;
   reverse for largest. For difference of differences subtract the opposite control
   endpoint from the risk endpoint. These are marginal worst cases for these
   fixed rows, not simultaneous feasible reconstructions or confidence intervals.
   Show the count if both donor marks and target marks are complete throughout;
   also report omit-date, outer half, nonreuse and reverse-order sensitivities.
3. Could a special subset of clocks dominate? Show each target buoy and the
   stricter subcase of the original reversal screen where both other sides reverse
   by the same original margin. For each date give the within-1-ms arm difference.
   Show the largest count among individual ordered track-pair/side strata.

A contrast disappearing with exact forecast matching or permitting zero in the
pooled shadow range weakens the case for location-specific compression. Survival
still cannot distinguish genuine overlaps from a shared correlation peak, echoes,
tracking mistakes, local drift or selection of the listed clicks. This probes
measurement access, unlike the tagged [next-click](../../theories/failed/near-collision.md)
and [masking](../../theories/current/collision-coverage.md) studies. No new raw data.
