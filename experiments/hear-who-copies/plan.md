# Plan · Is one search click credited to two tagged whales?

Owner @aklto with Claude Code · 2026-12-25 · lane hear-who · branch
`hear-who-click-copies` · **exploratory, reused recordings**.

This file is the first commit of the branch. Nothing below has been scored.
I have looked only at the tag names, click counts, time spans and maximum
depths of the Dominica tags in `clall.txt`; no cross-tag lag has been
computed.

## Stage and check

Stage 1 · Hear, check **settled** ("tell who made each call"; currently 3 of 4).
The study passes it only if every pass condition in [Verdict](#verdict) holds on
both held-out dates. I expect it not to pass: a companion at the wearer's own
depth beside the wearer is not excluded by this design (see Limits).

## Question

[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
(`clall.txt`, Marques et al. supplement; DSWP field teams) lists, per tag,
the usual (search) clicks credited to the tag's wearer, with the tag depth
`z`. On days when two whales carried tags, a click made by one whale can
be detected on both tags and then stands in **both** wearers' lists. One of
those two credits must be wrong. Arrival order settles which: a wearer's
own click reaches its own tag within a few ms of emission and reaches the
other tag later. So with a clock that does not come from these click
lists, a train that reaches tag B clearly later than tag A cannot have been
made by B's wearer.

Questions: (1) how often do the two wearer lists share click trains; (2) in
shared trains, which tag heard first, beyond clock error; (3) what share of
each list's clicks is credited to a wearer that physically could not have
made them (the click-level error rate of the wearer credit); (4) is the
lag at least as large as the depth gap between the two tags requires if the
earlier tag's wearer made the click (if not, neither wearer made it).

This is not a listener claim. Unit of measurement: a 30 s block of tag A
time; blocks are grouped into bouts (shared blocks separated by ≤ 120 s)
and into dates for uncertainty.

## Data

- S429C `clall.txt`, SHA-256
  `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`
  (from SOURCES.md). Columns: row id, `sss` (s on the tag clock), `tag`,
  `z` (m). Tags used: `sw14_119a`, `sw14_119b`, `sw15_078a`, `sw15_078b`,
  `sw15_078c`, `sw15_090a`, `sw15_090b`.
- S19A `retag.csv` (Assayag, Gero, Paradise, Diamant; DSWP), SHA-256
  `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
  (experiments/inputs.sha256). Only `Tag`, `TsTo`, `Date`, `nClicks`,
  `ICI1..ICI40` are read, for the clock. `Focal`, `Whale`, IPIs are not read.
- No S06 file is read. Depth comes from the S429C `z` column of each tag at
  its own clicks, so the compass/posture repairs do not apply; a pressure
  fault in `z` would only weaken the depth check (4), never the arrival
  check (2).

The S429C and S19A times share each tag's elapsed clock: [#1627](../../theories/failed/broken-clocks.md)
found the 119a/b S429C lag band at 1870.1711 s, the S19A coda offset.

## Splits

| Role | Pair(s) | Date | Why |
| --- | --- | --- | --- |
| development | 090a/b | 31 Mar 2015 | largest coda match (≈176 in [T-1940](../../theories/current/cross-view-callers.md)) |
| held out | 119a/b | 29 Apr 2014 | separate date |
| held out | 078a/c and 078b/c (one date; 078a/b only through 078c) | 19 Mar 2015 | separate date |
| excluded | 091a/b | 1 Apr 2015 | S429C 091a times carry an 11.23 s skip after ≈6432 s ([T-429](../../theories/current/coda-clock.md)); a coda clock does not transfer |
| excluded | 100a/b, 133a/b, 106a/b, 114a/b, 061a/b/c, 090c | — | ≤ 1 S19A coda match or no S19A rows for one tag, so no label-free clock |

All dates are reused by many earlier pages (T-1940, T-877, T-297, T-1145,
T-1627); this is not biological replication.

## Method (every constant)

**C1 · Coda clock (label-free).** Normalise S19A `Date` (Hebrew month
names → numbers, as in T-1940's matcher, reimplemented here). For each pair
(A, B) on one date, candidate matches are rows with equal `nClicks ≥ 3` and
every ICI within 2 ms. Offset `o = TsTo_A − TsTo_B`. Keep candidates within
5 s of the pair's modal offset (mode of `o` rounded to 0.1 s), then make
them one-to-one greedily by smallest maximum ICI difference. Fit
`o = a + b·TsTo_B` by OLS if the matches span ≥ 3600 s on tag B, otherwise
use the constant median offset (b = 0). σc = residual SD (for a constant,
SD about the median). Write the table (n, span, a, b in ppm, σc, range) to
`experiments/hear-who-copies/clocks.tsv`.

**C2 · Map B onto A's clock.** `t'_B = sss_B + a + b·sss_B`.

**C3 · Shared-train blocks.** Cut A's clock into 30 s blocks from 0 s. A
block is *covered* if each tag has ≥ 10 clicks in it. For every A click i
and B click j in the block (B clicks taken by `t'_B` in the block widened
by 0.8 s), with |L| ≤ 0.8 s where `L = sss_A,i − t'_B,j`, collect L. Slide
a 2 ms window over L in 0.5 ms steps; n* = the largest number of distinct A
clicks with an L in one window, L* = median L in that window (ties: the
smaller |L|). The block is **shared** if n* ≥ K and n* ≥ 0.3·min(nA, nB).
K is chosen on 090a/b only from {6, 8, 10, 12}: the smallest K whose decoy
count (C4) is ≤ 10 % of the real shared count on 090a/b. If none qualifies,
K = 12 and the decoy rate is reported.

**C4 · Decoy.** Repeat C3 with every B time shifted by +97.3 s and, separately,
−61.7 s (shifts not multiples of typical intervals). Decoy rate = mean
decoy shared count / real shared count, per pair.

**C5 · Arrival order.** Clock error allowance
`e = 10 ms + 3·σc + 10 ppm × (distance in s of the block from the span of the
pair's coda matches on tag A, 0 inside)`. The 10 ms covers path differences of
the calibration codas (≤ 15 m; T-877 found ≤ 8.7 m depth gap at every
shared coda). Class: `A-first` if L* < −e; `B-first` if L* > +e; else
`undecided`. In an A-first block B's credit of the shared clicks is
physically wrong (B's wearer would have heard its own click first); in a
B-first block A's credit is wrong.

**C6 · Depth check.** Δz = |median z of A clicks − median z of B clicks| in
the block. If the earlier tag's wearer made the click, the later tag is at
least Δz − 10 m (5 m nose-to-tag on each whale) farther, so
`|L*| ≥ (Δz − 10)/1500 − e`. A decided block that fails this has a source
that is neither wearer.

**C7 · Error rate of the wearer credit.** For tag X: wrong = number of X
clicks matched (within the n* window) in decided blocks where X heard later;
ambiguous = matched X clicks in undecided shared blocks; denominator = X
clicks in covered blocks. Report per tag and date, with a bootstrap over
bouts (2,000 draws, seed 20261225) for the share.

## Verdict

Primary = the two held-out dates, each scored separately.

- **Insufficient**: fewer than 5 decided shared blocks across held-out dates,
  or held-out decoy rate > 20 %.
- **Credits fail**: wrong share > 5 % of covered clicks on any held-out tag
  with ≥ 3 decided bouts in which it heard later.
- **Credits hold**: wrong share ≤ 2 % on every held-out tag, decoy rate
  ≤ 10 %, ≥ 90 % of decided blocks pass C6, on both held-out dates.
- Otherwise **inconclusive**.

**Pass for Stage 1 "settled"** only with *credits hold* on both held-out
dates **and** at least 10 decided blocks with Δz ≥ 50 m of which ≥ 90 % pass
C6. That would show the wearer lists carry few physically impossible
credits and that shared trains are made at the earlier wearer's depth. A
"credits fail" or "insufficient" result leaves the bar at 3 of 4.

## Strongest rival and other explanations

- **Third whale.** A shared train can come from an untagged whale; then the
  "wrong" credit is wrong for both tags, and the earlier tag's credit is
  wrong too. C6 catches it only when the third whale is far from the earlier
  wearer's depth. Wrong counts from C7 are a **lower bound** on credit errors.
- **Clock error.** Covered by e; reported with e doubled as a sensitivity.
- **Echoes / chance alignment of regular trains.** C4 decoys estimate it.
- **Coverage.** A click missing from a list is not evidence that the tag did
  not record it. Unshared blocks say nothing.

## Limits known before scoring

- Arrival order can show that a credit is impossible; it cannot confirm a
  credit when a companion at the same depth is beside the wearer.
- All dates were analysed before; exploratory.

## Closest open PRs (searched open-prs.tsv for: two tags, tag pair, clock
offset, cross-tag, S429C, clall, copies, detection, both tags, wearer)

- #3063 (two active tracks in one minute on a second recorder) and #3061 (six
  ordered arrivals reject a missing array counterpart): array tracks, not tag
  wearer lists.
- The S429C open PRs (T-2961, T-2972, T-2973 and the other s429c dive pages)
  use each tag's list as the wearer's own clicks and never test cross-tag
  copies.
- Merged and closest: T-1940 (coda credits on two tags, this lane), T-877
  (depth bound on coda credits, insufficient: no shared coda at Δz ≥ 15 m),
  T-749 (2018 audio pair), T-1627 (S429C click-time clock search; 119a/b
  positive control), T-1145 (copy screen used to drop ticks, not counted as
  attribution errors). This study differs: it measures the click-level
  credit error itself, with the clock from codas and depth from the click
  list, at the large depth gaps foraging dives give, where coda tests had no
  data.

## Notes settled while coding (2026-12-25, before the first completed run; committed with the results)

- S19A rows hold at most 40 ICIs (`ICI1..ICI40`). Codas with more than 41
  clicks are compared on their first 40 ICIs (equal `nClicks` still
  required). The first run stopped with an error on such a row before
  printing any result.
- Clock residual SD: for a fitted line, SD with 2 degrees of freedom
  removed; for a constant offset, root mean square about the median.
