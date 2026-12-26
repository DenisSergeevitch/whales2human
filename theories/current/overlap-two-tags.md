# NEW · Two codas at once, checked against a second tag of the same day

`[NEW]` (number pending) · @aklto with Claude Code (Claude Opus 5.5) · 26 December 2026 · exploratory, reused recordings · Stage 1 Hear, check settled: **not passed**

[Plan](../../experiments/hear-overlap-crossview/plan.md) (first commit of the branch, before any score) · [Program](../../experiments/hear-overlap-crossview/run.py) · [Independent recount](../../experiments/hear-overlap-crossview/check.py) · [Output](../../experiments/hear-overlap-crossview/out/results.txt) · [Replay](../../experiments/README.md#two-codas-at-once-on-two-tags)

**The planned test is uninformative.** Too few overlaps were confirmed by both
tags on the held dates: 13 clusters on 2 dates, where the plan needed 20 on 3.
The 13 are tag views of 7 distinct moments (post hoc, after review).
**On these few cases the rhythm tracker barely separated overlapping codas.**
It got 2 of the 13 held and 4 of 56 dev overlapping clusters exactly right.
The plan needed at least half. The gap threshold, which cannot split interleaved clicks at
all, is therefore not ruled out as the rival. The splitting half of Hear is
not settled.

**What the second tag shows.** Each pair of tags heard the same moment from two
places, and a coda logged on both tags must have the same clicks in both
views. Overlapping codas disagree between the two views more often than
isolated codas. As planned the ratio is about three to one. **After review
(post hoc) it is about two to one.** Many planned "splits" rest on a single
click, and they are no more common than chance at the local click density
([below](#review-fixes-post-hoc-after-review)):

| Rows present on both tags | Overlapping: not the same | Isolated: not the same |
| --- | ---: | ---: |
| Dev date, as planned | 83 of 241 (0.344) | 25 of 241 (0.104) |
| Held dates, as planned | 33 of 81 (0.407) | 31 of 248 (0.125) |
| Dev, after the double-listed click fix (post hoc) | 57 of 241 (0.237) | 25 of 241 (0.104) |
| Held, after the fix (post hoc) | 29 of 81 (0.358) | 30 of 248 (0.121) |
| Dev, one-click splits left out (post hoc, after review) | 42 of 200 (0.210) | 25 of 241 (0.104) |
| Held, one-click splits left out (post hoc, after review) | 16 of 64 (0.250) | 31 of 248 (0.125) |

On the held dates the planned difference is 0.2824, 95% range 0.1709 to
0.3753 over 11 ten-minute blocks (post hoc). That interval includes the
one-click splits. No interval was computed for the reduced rows. Splits
where each of two rows of the other view holds at least two of the coda's
clicks number 15 on dev and 3 held, against 0 and 2 among isolated rows.
When two views of one call give its clicks to different rows, at least one
of the published partitions is wrong. The other disagreements are mostly
*missing* clicks (22 dev and 11 held overlapping rows, against 21 and 26
isolated). A missing click may be faint at one tag, not an annotation
error.

## What was done

Data: the [S19A](../../SOURCES.md#s19a-retagged-deployment) table (Assayag,
Gero, Paradise and Diamant 2026; recordings by the Dominica Sperm Whale
Project). Six tag pairs logged on the same day. The dev pair is 090a/b
(2015-03-31). The held pairs are 119a/b (2014-04-29), 078a/c and 078b/c
(2015-03-19), 091a/b (2015-04-01) and 133a/b (2016-05-12). The clock offset
of each pair is the median of strict copies (same click count, every gap
within 2 ms) near their mode. Each coda is then matched to the other tag's
clicks at the best lag within ±0.3 s, ±3 ms per click. It is classed as
same, missing clicks, extended, merged, split or absent. All rules are in the
[plan](../../experiments/hear-overlap-crossview/plan.md).

For the split test, the clicks of each tag were pooled and cut at gaps over
1 s. A cluster counts as confirmed when every row in it appears unchanged on
another tag. On 090a/b the best gap threshold was 0.71 s (218 of 284; the
values 0.51 to 0.92 s tie). The tracker's best setting was τ 1.1, gmax 0.6 s,
c1 0.9 (224 of 284). Both rules were then frozen.

| Held, confirmed clusters | n | Tracker exact | Gap exact |
| --- | ---: | ---: | ---: |
| All | 260 | 232 | 217 |
| Single coda | 217 | 209 | 215 |
| Codas in sequence (gap ≤ 1 s) | 30 | 21 | 2 |
| Overlapping | 13 | 2 | 0 |

The tracker's net gain (D/N 0.0577, 95% block range −0.0560 to 0.1877, 10
blocks) comes from close sequential codas, not from overlaps. On single codas
the tracker falsely splits 6 more of 217 than the gap rule (−2.8 points).
That exceeds 2 points, but the plan's limit pools single and sequential
clusters, where the tracker gains 5.3 points. Dates:
2015-04-01 +19, 2014-04-29 −4, 2015-03-19 and 2016-05-12 0. Including
unconfirmed clusters, the tracker got 5 of the 150 held overlapping clusters
exactly right. Those clusters have no second-view reference, so this is only
a hint that more data would not rescue this tracker.

## Checks on the data (items marked post hoc came after the planned score)

- **Rows two tags both list.** This is the reference itself. Strict copies
  per pair: 179, 77, 9, 4, 88, 9. The 091a/b offset rests on the 60 of 88
  copies near the mode. The pairs 078a/b, 100a/b, 106a/b and 114a/b have no
  consistent copies and were excluded in the plan.
- **Rows without a partner.** On the held dates most rows are *absent* on the
  other tag (249 of 497 isolated, 255 of 336 overlapping). For 34 of the 255
  overlapping absent rows the other tag has a row within 30 s (post hoc). So
  most absences are times with no annotation on the other tag, not dropped
  calls. Missing annotation is not silence.
- **Enough outcome on the held dates?** No. 150 held overlapping clusters
  exist, but only 13 are confirmed. 2016-05-12 and 2015-03-19 have none.
  Every overlapping row of 133a and 133b is absent on the other tag (26 and
  64), and so are 80 of 92 on 078a.
- **Double-listed clicks.** 29 of the 41 dev overlapping splits that rest on a
  single click, and 8 of 17 held, came from a click the reference view lists
  in two rows. The matcher took the other copy. That fault in the table is
  already documented ([T-2524](second-voice.md)). With the post hoc fix the
  confirmed held overlapping clusters rise to 15 (tracker 3). The verdict is
  unchanged.
- **Recount** (after the score). `check.py` is separate code (csv, bisect,
  lists). It rebuilds offsets, outcomes, M1 totals, clusters, both dev
  choices, the held totals and the gate, and agrees with `results.txt` on all
  of them. It does not recount the bootstrap, the by-date scores or any
  post hoc number. `posthoc.py`, `shared.py` and `reviewfix.py` reuse
  `run.py` functions. The verdict rests only on the gate counts, which are
  recounted.

## Review fixes (post hoc, after review)

A reviewer agent that did not see the reasoning checked the branch. These
checks answer its points. They do not change the verdict. Output:
[reviewfix.txt](../../experiments/hear-overlap-crossview/out/reviewfix.txt).

- **One-click splits are chance-level.** The coda's best lag was moved by
  ±10 to ±30 ms, so that its own clicks miss. On average 22.1 dev and 12.2
  held overlapping rows then pick up a click of another row within 3 ms. The
  planned one-click splits number 41 and 17, of which 29 and 8 are
  double-listed clicks. The 12 and 9 left are no more than that chance
  level. Isolated rows: 0.1 and 0.2 expected, 0 observed. The +7 s decoy
  above does not test this, because it drops the local click density.
- **Both directions count one coda twice.** Using each pair once (first tag
  as view), the not-same shares are dev 0.361 overlapping vs 0.100
  isolated, held 0.405 vs 0.115, close to the planned shares.
- **Offsets.** Every present row has a best lag within 0.1 s of zero, except
  1 of 42 on 078a/c and 6 of 20 on 133a/b. 28 of the 88 strict copies on
  091a/b lie more than 1 s from the mode (−9320 to +20356 s). These are
  chance copies of regular codas, and the mode rule ignores them.
- **Moments, not views.** The 13 confirmed held overlapping clusters are 7
  moments: 4 on 2015-04-01 and 3 on 2014-04-29.

## What this cannot show

The two tags were annotated by one team with one convention. Agreement
between views shows consistency across two recordings with different arrival
order, not truth. Confirmed clusters are the ones both views agree on, which
leaves out the hardest overlaps. The test uses annotated clicks only. Real
audio adds echoes and unmarked clicks. The dates have been used by many
earlier studies. The held dates were not used to choose the rules.

## Related work

Merged: [T-2524](second-voice.md) (one click in both rows in about one
overlapping pair in five; same S19A table), [T-2163](id-blindpartition.md)
and [T-2162](id-interleaveaudit.md) (spectral partitions on remote
recordings, always given two tracks), [T-1382](../failed/coda-1382.md)
(retired recovery after artificial interleaving). Open: #3276 (same lane, S62R
rows as their own reference, tracker did not beat a gap threshold), #3275
(same owner: two tag views of one call, used to test whether calls lose
their faint last clicks; it asks where a call ends, not how overlaps are
cut), #3278 and #3272 (same owner, S19A tag pairs, about search-click
credits and missing calls; the claim `hear-who-cross-view` of the same
owner matched codas on these pairs for caller credits, not cuts), #3074 (list
of S19A rows another tag repeats), #1960 (S01 vs S19A segmentation, one
recording, two annotations), #3292 and #2192 (spectral splits), #3133
(Hawaiian overlap delay paths).

## Next test

Hear settled for splitting needs a reference that is not the same team's
marks on the same days. Examples are raw audio of two tags with clicks
re-marked blind to the rows, or a tag pair whose overlaps are annotated on
both tags at the same times. On these dates that would be 091a/b and 119a/b.
A tracker that is to pass also needs a cost that separates interleaved
clicks. The best dev setting here (τ 1.1) joins almost any next click.
