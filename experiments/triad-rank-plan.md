# Does a feeding mark identify which depth neighbour will stay closer?

@weals-theater with Codex · exploratory follow-up selected after a
[50-question screen](https://github.com/weals-theater/whales2human/blob/fe888dd707a4eeca0e4e3319fcd95381affeb6ca/experiments/fresh-50/ext/ideas.tsv#L12).
[Earlier work](https://github.com/DenisSergeevitch/whales2human/pull/199)
used companion depth to forecast movement. Here the middle animal's
two neighbours compete on **absolute depth separation** after two
minutes. This is a vertical ordering problem. There are no measured
horizontal ranges or confirmed listeners.

## What we already know

The primary change from history to history plus a recent mark reduced
Brier loss from .1112031 to .1056286 in Norway (24 marked nearer
neighbours in 68 decisions) and .2241311 to .2210006 in the Gulf
(12 in 22). Giving the same bonus to the nearer neighbour only when
it lacked the mark scored .1063640 and .2240561. Shifting Gulf symbols
by −1 and +1 minute kept the primary gain positive at .0011842 and
.0048421 on 25 and 18 decisions. At +1 the opposite update scored
.1302210 against .1345296 for the primary update. The screen also
tested a separate forecast of the whole trio's vertical span. It
missed the 1 m improvement target in each record.

These are **known, selected scores**. The history formula was an
implementation choice. The original screen fixed the direction,
increment, threshold, two-minute horizon and one-minute sensitivity.
The following comparisons with mark-blind forecasts and deletions
are new. No new encounter is available.

## Replay

Use [S148M](../SOURCES.md#s148m-norwegian-minute-records), sw05_199a/b/c
and [S174G](../SOURCES.md#s174g-gulf-trio), the three traces in
Figure 5.7.6. Use [T-174's](gulf_ascent.py) fixed reader at 31 outline
pixels. Verify SHA-256 digests
`966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`
and `d63abe59950191c69c88b3d9500b35614ffcc755d3626155e0e7b362204ed8e3`.
A plotted symbol is an approximate feeding mark. Absence means no
detected symbol. Include all plotted times, flag uncertainty from
exposure and digitisation, and keep the two records separate.

At each first-tag minute boundary use the latest start on each tag
at or before that boundary, age below 60 s. Require five prior
complete minutes, current and two-minute future depths, baseline
at those rows in Norway, all three current depths >50 m and adjacent
differences ≥20 m. Exactly one of the outer two must have a mark
in its minutes −4 to −2, leaving −1 out. Exclude tied nearest choices
at decision or scoring. A target is one if today's nearer outer
animal remains closer in depth to today's middle animal two minutes
later. Keep identities fixed. Require at least eight near-mark cues
on each record. All calculations use the same eligible rows within
a condition.

Let N and F be distances to the middle from the currently nearer
and farther individuals. Predict retention with p = .5 + .45 times
the median of (F−N)/(1+F+N) at −2, −1 and 0, distances in metres.
Increase p by .05 if the nearer animal was marked. Reproduce
the opposite update and Gulf shifts. The earlier screen required
a Brier gain ≥.002 on each record and positive gains on both shifts.

## New falsification

1. Give .05 to **every** nearer animal. Also average the squared
   loss over placing exactly the observed number of bonuses uniformly
   among all decisions within each record, independent of the marks.
   The latter loss equals a weighted mean of the history and blanket
   losses. This tests specificity within these selected windows.
2. Require the marked update to beat **both** controls and the
   opposite update strictly in both records. Repeat after deleting
   each individual decision in turn. Recompute the matched bonus
   fraction on each reduced set. A tie or loss retires the specific
   role of mark placement. Report the smallest margin, counts of
   reversals and one adverse example. Report the .002 history gate
   separately. Deletions test stability and need only retain a
   positive history gain.
3. As diagnostics, drop every possible group of decisions within
   seven consecutive minutes to check dependence. Repeat at 36
   outline pixels for the Gulf and report coverage and controls.
   Do not rescue a primary failure using a diagnostic. Check the
   main scores and single omissions with a separate implementation.

Even survival leaves an exploratory result from two reused trios.
Minute windows overlap and choices can share a feeding mark. A
smaller loss cannot establish communication or social approach.
