# Plan: two codas at once, checked against the second tag of the same day

Track: `[NEW]` (Stage 1 Hear) · owner @aklto · agent Claude Code (Claude Opus 5.5)
· written 2026-12-26 before any outcome below was computed.

## Question

When two codas overlap in time on one Dominica tag, do the published
[S19A](../../SOURCES.md#s19a-retagged-deployment) rows merge, split or drop
them more often than isolated codas, judged by a second tag that recorded the
same moment? And does one fixed splitting rule (a rhythm-continuation
tracker) recover the rows that both tags agree on better than the strongest
simple rival, a gap threshold, on dates not used to choose either rule?

## Which progress check this could pass

Stage 1 **Hear**, check **settled** (now 3 of 4). Settled asks that the
strongest rival be ruled out. For the splitting half of Hear
("split the clicks into calls") the plain rival is a gap threshold. The
splitting half passes here only if, on the held dates, the tracker
recovers more confirmed clusters exactly than the best dev-chosen gap
threshold, with the 95% block-bootstrap interval of the difference
(per cluster) entirely above 0, the tracker recovers at least 50% of the
confirmed overlapping clusters, it loses at most 2 percentage points to
the gap rule on non-overlapping clusters, and there are at least 20
confirmed overlapping held clusters on at least 3 held dates. Otherwise
it fails (difference ≤ 0 or interval touching 0) or is uninformative
(fewer than 20 overlapping clusters or 3 dates). Even a pass leaves the
caller half of Hear ("tell who made each one") open, so the bar would
only move if the maintainer judges splitting alone enough; this plan does
not move it.

## Prior work and how this differs

Merged: [T-2163](../../theories/current/id-blindpartition.md) and
[T-2162](../../theories/current/id-interleaveaudit.md) separate
interleaved marks on the remote S04/S62R recordings with spectra and
level, always given two tracks; [T-1382](../../theories/failed/coda-1382.md)
retired label recovery after artificial interleaving and asked for
"real overlaps with independent assignments". Third-gap thresholds
([T-947](../../theories/current/threshold-transfer.md)) use S19A overlaps
for a timing forecast, not segmentation.

Closest open PRs (from `open-prs.tsv`, searched for overlap, interleav,
split, merge, two tags, S19A, S62R, Hear):

- #3276 (@aklto, same lane, earlier run): on S62R remote sheets a rhythm
  tracker did not beat a gap threshold; reference was the published rows
  themselves. Here the data are the S19A tag rows and the reference is
  agreement with the second tag of the day.
- #3074 (@lemonleks): lists 454 S19A rows that repeat a coda another tag
  heard. It is a duplicate list; it does not score segmentation.
- #1960 (@SeiOkami): S01 vs S19A segmentation (13 fusions) for a rhythm
  forecast. Two annotations, one recording; here two recordings.
- #3292, #2192 (@alitsvin): spectral splits of gap groups on remote
  recordings.
- #3133 (@SeiOkami): delay paths inside Hawaiian overlaps (other data).
- Claim `hear-who-cross-view` (earlier run): caller credits on codas
  logged on two tags. Same pairing idea, different question (who, not
  where a call is cut). Its dev pair 090a/b is kept as dev here.

## Data

S19A `dswp-2014-2016-retagged-maor-2025.csv`, SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
(matches `experiments/inputs.sha256`). Date strings with Hebrew month
names (`מרץ` = 03, `מאי` = 05) are normalised. No S06 sensor data are
used, so no pitch, heading or depth repair is needed.

Already examined before this plan: the row and tag counts per date,
that 934 of 3,933 rows start before an earlier row on the same tag ends,
and the number of strict cross-tag matches per tag pair (below). No
cross-view outcome and no rule score was computed.

## Units and definitions

- **Row** = one published coda on one tag. Click times on its tag clock:
  `TsTo + cumsum([0, ICI1..ICI(n-1)])`, n = `nClicks`. Rows with
  n < 3 or a non-positive ICI among the first n−1 are excluded and
  counted.
- **Tag pairs** (same date, both tags logged): dev 090a/b (2015-03-31);
  held 119a/b (2014-04-29), 078a/c and 078b/c (2015-03-19), 091a/b
  (2015-04-01), 133a/b (2016-05-12). Excluded for lack of a clock
  reference: 078a/b (0 strict matches), 100a/b (2 strict matches, 58 s
  apart), 106a/b and 114a/b (0).
- **Clock offset** o (B minus A, on `TsTo`): strict matches are row
  pairs with equal n and every ICI within 2 ms. For each, Δ = TsTo_B −
  TsTo_A. Mode = the Δ with the most other Δ within 0.5 s (ties: median
  of the tied values). o = median of Δ within 1 s of the mode. The
  offset uses strict matches only; it fixes clocks, not outcomes.
- **Cross-view match** of row r (view A) in reference view B: all B
  clicks (every B row) shifted by −o onto A's clock. For lag δ from
  −0.300 to +0.300 s in 1 ms steps, count r's clicks with a B click
  within ±3 ms of t+δ. δ* maximises the count m (ties: smallest |δ|).
- **Outcome** of r in B:
  - *absent*: m < 3 or m < n/2 (B lists no matching call; not proof of
    an annotation error, the call may be inaudible at B);
  - otherwise let S = B rows owning the matched B clicks;
  - *split*: |S| ≥ 2;
  - *same*: |S| = 1, m = n and that B row has n clicks;
  - *missing*: |S| = 1, m < n;
  - *merged*: |S| = 1, m = n, the B row has more than n clicks and at
    least 2 of its extra clicks lie within ±3 ms of clicks of one other
    A row at that row's own δ*;
  - *extended*: |S| = 1, m = n, the B row has more than n clicks,
    not merged.
- **Overlap status** of r in its own view: *overlapping* if the
  [first, last click] interval of another row of the same tag
  intersects r's interval; *isolated* if no other row of the same tag
  has a click within 1.0 s of r's interval; else *near*.

## Measurement M1 (descriptive)

Share of present rows that are not *same*, and share *absent*, for
overlapping vs isolated rows, both directions of every pair, by date.
Expected: overlapping rows disagree more.

## Test M2 (the check)

- **Clusters**: in each tag view, pool the clicks of all rows of that
  tag, sort, and cut where the gap exceeds 1.0 s. Clusters containing a
  row with an ICI > 1.0 s are unscorable and counted.
- **Confirmed cluster**: every row in it is *same* in at least one
  other tag of the date (for 078c either 078a or 078b). Only confirmed
  clusters are scored. Types: single (1 row), sequential (≥2 rows, no
  overlapping pair), overlapping (≥1 overlapping pair).
- **Score**: a rule is right on a cluster if its partition of the
  cluster's clicks equals the published rows exactly.
- **Gap rule G(g)**: cut the cluster at gaps > g. Grid g = 0.05 … 1.00 s
  in 0.01 s steps; choose the g with most exact clusters on dev (both
  views of 090a/b); ties → median of the tied g values (rounded down to
  the grid).
- **Tracker T(τ, gmax, c1)**: clicks in time order. Each open track has
  last click L and last interval I (none if it has one click). For a
  click at t, candidates are open tracks with 0 < t − L ≤ gmax; cost
  |ln((t−L)/I)| if I exists, else c1. Join the cheapest candidate if
  its cost ≤ τ (ties: the track whose last click is latest), else start
  a new track. Grid τ ∈ {0.2, 0.3, …, 1.2}, gmax ∈ {0.3, 0.4, …, 1.0},
  c1 ∈ {0.1, 0.3, 0.5, 0.7, 0.9}; choose most exact dev clusters, ties →
  first in that order (smallest τ, then gmax, then c1).
- **Held score**: both views of every held pair; each tag's cluster is
  counted once. D = exact(T) − exact(G) over all confirmed held clusters;
  also by type and by date.
- **Uncertainty**: the same moment appears as a cluster in both views,
  so resampling is by 600 s blocks of one date clock (tag B mapped by
  −o; for 2015-03-19 078a and 078b are mapped onto 078c). 2,000 block
  bootstrap draws, seed 2026, of D / N.
- **Sensitivity** (not deciding): all held clusters, confirmed or not;
  the dev date scored with the frozen rules.

## Strongest competing explanation

The two tags were annotated by one team with one convention. If
annotators cut overlaps by rhythm continuation, the tracker matches the
convention rather than the whales; agreement of two views shows the
convention is applied consistently on two recordings whose arrival
order differs, not that it is right. Also, confirmation keeps only
clusters both views agree on, which can drop the hardest overlaps; the
unconfirmed counts and the all-cluster sensitivity show how much. The
test uses only annotated clicks: real audio adds echoes and unmarked
clicks, so a pass here bounds the rule on clean marks only.

## What would make the prediction fail

D ≤ 0, or a bootstrap interval of D/N reaching 0, or the tracker losing
more than 2 points on non-overlapping clusters.

## Dates already used

All S19A dates here were used by many earlier studies (see
[Which recordings count](../README.md#which-recordings-count)); this is
a new question on reused recordings, so the result is exploratory. The
held dates were not used to choose either rule.

## Dated notes (26 December 2026, after scoring and two reviews; nothing above was changed)

- **Order of the verdict rules.** The plan lists "fails (difference ≤ 0 or
  interval touching 0)" and "uninformative (fewer than 20 overlapping clusters
  or 3 dates)" without saying which comes first. The result meets both. `run.py`
  checks the size gate first, and that order was committed together with the
  output, not before it.
- **Several clicks within 3 ms.** The plan does not say which one is taken. The
  program takes the nearest. The counts under the literal reading (any of them)
  are in `out/rejudge.txt`, J8. The verdict is the same.
- **Row count.** "934 of 3,933 rows start before an earlier row ends" is 932 by
  recount over all rows, 927 over the 3,919 kept rows. No score uses it.
- **Prior work missed.** Merged [T-658](../../theories/failed/row-splice.md)
  asked whether one coda becomes two rows on another tag, on the same table and
  tag pairs. Merged [T-1512](../../theories/current/covered-calls.md) asked
  whether overlapping calls are missing on the other tag. The claim
  `hear-who-cross-view` is merged as
  [T-1940](../../theories/current/cross-view-callers.md).
