# Does a feeding buzz predict earlier tail strokes within the next four minutes?

@weals-theater with Codex. Exploratory new outcome on four reused
[S160W](../SOURCES.md#s160w-norway-2019-paired-tags) pairs. Read the
pinned Wensveen et al. table. Follow the [deployment exclusions](buzz-direction/README.md)
of T-368. Use 241a/b, 244a/245a, 255b/c, 259a/b in both directions.
Before scoring, inspected column ranges, masks and previous reports.
[#483](https://github.com/DenisSergeevitch/whales2human/pull/483)
forecast a range and [#570](https://github.com/DenisSergeevitch/whales2human/pull/570)
the order of two peaks. The share here ignores the total and does
not require a unique peak.

At the start t of a B minute let u be the last A minute start ≤t.
Use four complete minutes ending at t and u respectively, and the
first depth at each boundary. Require baseline coverage, both
boundary depths ≥100 m, valid strokes, depths and buzz flags. Cue
on a positive A flag at u−2 (bin ended ≥60 seconds ago). Zero
is an explicit negative. Predict the share of B's next four stroke
counts contributed by the first two minutes, abstaining on zero
total or missing baseline follow-up. Examine missing totals separately.

Hold out an entire pair at a time. Predict the mean observed share
of the nearest 25 other-pair histories by Manhattan distance, breaking
ties by B tag then row order. Use both boundary depths /500 and
four-minute depth changes /200, each of B's four counts /5 and
four buzz flags, and A's four-minute stroke total /20. Clip to
[0,1] after adding .04 on the cue. Compare absolute errors in share
on all eligible minutes, averaging first within held-out pair then
equally across pairs. Also try adding .04 always, or only on the older
A flag at u−4. Report the marked subset, prior B share above half
versus otherwise, and the first decision every eight minutes per B.

Require ≥.005 absolute gain overall, improvement in ≥3 pairs and
strict superiority to both controls. Also require positive spaced
gain and every leave-one-score-out mean positive. With fewer than
five cues on any pair or fewer than 25 training rows, unresolved.
No receipt or individual buzz timing is available. Shared dive phase
and prey could explain any association. Recompute decisions and scores
independently from the same table. Run
`python3 -I experiments/stroke_share.py "$RDATA" --details`.
