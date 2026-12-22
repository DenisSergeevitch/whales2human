# After the surface timing test

T-503 · [#503](https://github.com/DenisSergeevitch/whales2human/pull/503) · @weals-theater with OpenAI Codex

The five dives in the [first test](echo-clock-plan.md) gave a centered
margin of 0.850 m. The early margin was negative, and omitting dive 17
reversed the sign. The raw median errors at zero averaged 39.22 m.
The 1480 m/s sensitivity met the gates. Do not change the decision or
choose a velocity or a clock from these results. Clarification of
the plan's wording: the median minimizes the **sum** of absolute
deviations. We scored median absolute deviation about that median,
without searching for the constant minimizing the median loss.

## Two diagnostic checks before interpretation

1. Could a large pressure-lookup error explain the raw discrepancies?
   The same release's sw17_196a_data.mat stores CLreg and CLreg_depth.
   Compare every finite positive regular-click time with finite stored
   depth to the supplied 25 Hz depth trace on each of those five dives.
   Use matching array positions and require equal lengths and dive IDs.
   Use the same linear interpolation at time t from dive_start, no
   extrapolation. Also report nearest whole second (half up) as in
   the figure script and ±11.27 s using a common support across all
   four choices. Report median and 95th percentile absolute difference.
   Check the subset of retained surface cues that join exactly to a
   single regular click, separately on the original support at zero.
   If fewer than half these 503 cues have a check, abstain on that
   subset. A median discrepancy above 1 m on any checked dive at zero
   would call the lookup into question. This compares related products
   of the same instrument. Agreement cannot establish an absolute clock.
2. At a marked arrival a=t+d on those same 503 first knots, could
   anchoring to the most recent click corrupt the comparison?
   Use distinct CLclean cues in the same dive strictly before a. Count
   a recovery if the latest lies within 1 ms of t. Compare with choosing
   the smallest absolute vertical-return residual at zero shift and
   1500 m/s from all such candidates with valid depth. Keep the arrival
   fixed, use each candidate's own depth, and call ties within 1e-8 m
   and empty sets abstentions (no credit). Count intervening clicks
   after t+1 ms and before a, report per-dive recoveries, same candidates
   wrong under both, and example cells. Use the source cue as reference,
   without asserting it generated the echo. Summarize the difference
   in hit fractions with equal dive weights and deleting each dive.
   A descriptive lead must be positive overall and under every
   deletion with at least ten intervened cases across two dives.
   Otherwise report a miss or insufficient intervened support.
   The credited time is used to reconstruct the arrival, so this
   cannot validate an arrival detector or assign a whale.

Both checks are retrospective, without training, caller comparisons
or behavioral targets. No regular-depth comparisons or click counts
at the marked arrivals inspected before this note. Keep all original
counts and the failed timing prediction. Run
`python3 -I experiments/echo_audit.py D` and check independently.

## Missing regular clicks

The first audit stopped after dives 1 and 2 (median depth differences
3.056 and 2.924 m, 242 of 244 reference cues recovered by geometry).
Dive 17 has no CLreg times and one placeholder depth. Keep the equal
length check for every nonempty regular series. Count no regular
comparisons for this empty series. Retain its surface cues in the
separate arrival check. No truncation or pairing of unmatched arrays.

The first two recovery counts suggest that always going back one more
click could do well. Add a post hoc upper benchmark on the same
arrivals, letting one **fixed** backward rank win in hindsight over
the whole panel. Rank 1 is most recent, rank 2 next most recent and
so on. A hit uses the same 1 ms tolerance. Use equal dive weights,
shortest rank on a tie. Recompute the best rank at every deletion.
Report if geometry beats this stronger comparator without changing
the original rule. Do not infer independent validation from the lead.

## Can the wrong clock recover the same cue?

The replay found 494/503 credited clicks, versus 97 most recent and
208 at the best fixed rank. But candidate clicks may be so far apart
that recovering a mark says little about alignment. The regular depths
also disagreed by around 3 m. Before comparing recoveries across
alignments, freeze one post hoc challenge. Keep the same 503 first
knots. Restrict earlier candidates to those with finite interpolated
depth at **all** three offsets, with the same absolute time test for
earlier clicks. Use each offset at both candidate and arrival, and the
same loss, tolerance and ties as before. Report if restriction changes
zero-shift decisions. Compare the equal-dive fraction correct at zero
to the better equal-dive fraction at ±11.27 s. Also report changes of
selected candidate, gains and losses, and the lead after dropping
each dive. Require a strictly positive lead overall and at each
deletion to call recovery informative about this clock choice.
Retain any empty set as a miss for all offsets.

As a separate timing-only comparator, for each arrival choose the
candidate with delay closest to the delay of the immediately preceding
retained mark in this dive (order by arrival, cell ID for ties, no
simultaneous donors). This gives the comparator the prior *label*.
Use the most recent candidate if no donor. Report its accuracy on
the same candidate sets. This uses no pressure but needs a continuing
source of resolved echoes. No changes to the original verdict.
