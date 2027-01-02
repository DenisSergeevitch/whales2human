# Does the most recent coda carry the fine shape of the next one?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory, on reused annotations.** On the Dominica dates shared with
[T-3411](../../theories/current/repeat-contrast.md) (the opening/closing
ratio on repeats) and largely with [T-1530](../../theories/failed/call-memory.md)
(recency helps predict the next kind), an advantage to the newest of two
calls **within one kind, after removing log tempo and tilt separately in
every call**, would distinguish fine-shape persistence from mere repetition
of a type, pace or linear tilt. See the [choice guide](../../theories/current/coda-choice-summary.md),
[T-2957](../../theories/current/cross-ocean-coda-linear-vs-curved-contour.md)
on curvature and [#3555](https://github.com/DenisSergeevitch/whales2human/pull/3555)
on a single misplaced click. This is an audit of a class of forecasts,
not another test of independent gaps within a call or of a partner's effect.

**Claim at risk.** Perhaps the two newest calls give a better forecast in
the right order. Can *any* fixed convex weighting toward the latest save
5% of mean squared shape error over their unordered mean? Five percent is
a practical screen chosen here (about 2.5% in RMS), not a sensory threshold.
Also bound how far a reused click can move the decision. No named caller,
other animal, arrival, movement, silence, reception or stage advance is
at issue. The Focal flag can track level. A drift in shape, measurement
bias, selection by type or changes in the mixture of callers can still mimic
recency. This is conditional description of a marked sequence.

## Inputs known before scoring

Read the published studies, input schema, [faults](../../tools/known-faults.md)
and selection code of [T-3411](../repeat-contrast/cohort.py), including its
counts, not these scores. The [S19A](../../SOURCES.md#s19a-retagged-deployment)
retagging by Assayag, Gero, Paradise and Diamant of Dominica Sperm Whale
Project recordings is at
[revision aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
Keep the CSV outside this tree. Dataset redistribution terms unclear.
Use only the [attachment bounds](../behaviour-labels/deployments.csv) of
[T-1632](../behaviour-labels/README.md) from Jacobs et al.
[S06](../../SOURCES.md#s06-depth-and-posture) and @lemonleks's
[cross-tag list](../../tools/coda-pairs.md) from T-3074 in this tree.
Verify SHA-256 in that order:

```text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856
a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b
```

One group per recording date from tag year and day of year in the bounds
(so mixed date spellings do not split a day). 2014 April 16, 24, 29,
2015 March 2, 19, 26, 31 and April 1, 7, 10, 2016 April 12, 24, May 12, 13.
All spent, including overlapping S01 on 13 dates and all simultaneous tags.
No training or holdout and no independence assumption between dates.
Check one matching bounds row per tag suffix. No cross-tag clock joins.

## From calls to runs

Read seconds rounded to nearest ns (ties to even), blanks in gaps zero.
Within Tag sort Focal=1 rows by TsTo then CSV line (header 1). Never bridge
an excluded focal row. Ignore nonfocal and empty flags for the sequence
(sw133b gives no focal series). As in T-3411, end is start plus max(Duration,
sum of ICI1–40). Require:

1. guy_coda_type exactly 1+1+3, nClicks=5, ICI1–4 each at least 15 ms
   (see [T-3074](../../tools/coda-pairs.md)) and ICI5–40 zero.
2. Start and end inside the inclusive on_whale_s to off_whale_s range.
   Drop any ending at or after the known clock gaps, 6,432 s on sw091a
   and 16,346 s on sw078c ([T-429](../../theories/failed/next-click.md)).
3. Exclude both sides when two focal lines are linked in the S19A portion
   of coda-pairs.csv. Exclude all lines of a connected component if it
   contains more than one focal line, including links through other roles.
4. As in T-3411, positive pause at most 30 s from one end to next start.
   Every failed link splits a run. Ignore REC and Bout (no voice numbers).

Issue after the second qualifying focal coda B of each adjacent pair A,B.
Count how often no next focal row is listed, the next fails the row screen,
its pause fails, or it qualifies. Evaluate only the last category C. Use
every sliding triple in a run. Confirmation of the return and its type,
attachment and cross-tag checks are retrospective. No live detection claim.
No other voice enters the prediction. Keep overlaps, then check sensitivity
to deleting triples where any member intersects any nonfocal row (Focal=0,
closed intervals on the same tag). Gaps can hide calls, overlaps can share
marks or be echoes. A separate check drops reuse by taking triples starting
at indices 0, 3, 6, ... of each run. Neither check remakes links.

## Error and decision

For each call let z be the four natural log gaps and x its two dot products
with (1,−1,−1,1)/2 and (1,−3,3,−1)/sqrt(20). They span the space left
after fitting an intercept and linear trend by gap index. Predict x(C)
by m + t d, m=(x(A)+x(B))/2 and d=x(B)−x(A), 0 ≤ t ≤ 1/2.
Score squared Euclidean error. Average triples within date, then dates
equally, omitting empty dates. The baseline loss L uses t=0. For D the
average of 2 d·(x(C)−m) and Q the average of ||d||², saving is tD−t²Q.
Optimize at D/(2Q) clipped to the interval, using zero if Q=0. The optimum
uses the answers: an upper bound on this sample, never a usable forecast.

Require ≥100 triples from ≥6 dates and L>0 for a verdict. Below 5% even
with that optimum retires the stated claim on this table. To flag a
candidate require that fixed t=1/4 saves ≥5%, still saves >0 in every
leave-one-date-out run, with disjoint triples and without overlaps, and
beats reversed weights t=−1/4. Otherwise inconclusive. Report date
counts, error, wins/ties/losses (absolute loss difference ≤1e−12 is tied),
largest individual win and loss by line number, range after omitting each
date, t=1/2 and the two guards. Also score log mean pace (mean of z) as a
descriptive comparison. No search for an alternative winner or p-values.

## Could errors in one repeated mark change the answer?

Hold membership, labels and endpoints fixed. Allow each call either no
change or moving exactly one of clicks 2, 3, 4 earlier or later by 2 ms
(add the shift to the preceding gap, subtract from the following one).
This is a discrete stress test at the scale of T-3411's gap matching
tolerance, not an empirical error estimate. A call takes one value
everywhere it is reused. Test both at most one changed call per date
and unrestricted many. At each t=j/64 for j=0,...,32 maximize
tD−t²Q−0.05L by dynamic programming over runs, retaining the last two
choices and changes used when capped. Sum per-date optima with the same
weights. Bracket the maximum over continuous t by the best grid score and
that value plus 1/(4×64²) times the mean of the separate triple maxima
of ||d||². This follows by linear interpolation of each fixed assignment's
quadratic. Positive lower bound admits 5%, negative upper excludes it,
otherwise unresolved. Use 1e−12 slack. Report the range for D too, and the
unrestricted result if every triple can change its own copies separately
(an optimistic relaxation). No verdict on real annotation errors.

Replay: `python3 -I experiments/repeat-shape/score.py /path/to/S19A.csv`.
Check on paper or by exhaustive enumeration of short artificial runs,
and independently rebuild the unperturbed opportunities and scores
from source with a second implementation. Preserve all controls.
