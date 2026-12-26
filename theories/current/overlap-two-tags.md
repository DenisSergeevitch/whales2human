# NEW · Two codas at once, checked against a second tag of the same day

`[NEW]` (number pending) · @aklto with Claude Code (Claude Opus 5.5) · 26 December 2026 · exploratory, reused recordings · Stage 1 Hear, check settled: **not passed**

[Plan](../../experiments/hear-overlap-crossview/plan.md) (first commit of the branch, before any score) · [Program](../../experiments/hear-overlap-crossview/run.py) · [Independent recount](../../experiments/hear-overlap-crossview/check.py) · [Output](../../experiments/hear-overlap-crossview/out/results.txt) · [Replay](../../experiments/README.md#two-codas-at-once-on-two-tags)

**The planned test is uninformative.** Too few overlaps were confirmed by both
tags on the held dates: 13 clusters on 2 dates, where the plan needed 20 on 3.
**The rhythm tracker barely separates overlapping codas anyway.** It got 2 of the
13 held and 4 of 56 dev overlapping clusters exactly right. The plan needed
at least half. The gap threshold, which cannot split interleaved clicks at
all, is therefore not ruled out as the rival. The splitting half of Hear is
not settled.

**What the second tag shows.** Each pair of tags heard the same moment from two
places, and a coda logged on both tags must have the same clicks in both
views. Overlapping codas disagree between the two views about three times as
often as isolated codas:

| Rows present on both tags | Overlapping: not the same | Isolated: not the same |
| --- | ---: | ---: |
| Dev date, as planned | 83 of 241 (0.344) | 25 of 241 (0.104) |
| Held dates, as planned | 33 of 81 (0.407) | 31 of 248 (0.125) |
| Dev, after the double-listed click fix (post hoc) | 57 of 241 (0.237) | 25 of 241 (0.104) |
| Held, after the fix (post hoc) | 29 of 81 (0.358) | 30 of 248 (0.121) |

On the held dates the difference (planned outcomes) is 0.2824, 95% range
0.1709 to 0.3753 over 11 ten-minute blocks (post hoc). The main way they
differ is that the second view gives the coda's clicks to two different rows
(*split*): after the fix that is 24 of 241 dev overlapping rows and 13 of 81
held, against 0 of 241 and 1 of 248 isolated rows. When two views of one call
give its clicks to different rows, at least one of the published partitions
is wrong, unless the matcher erred. A decoy check (post hoc) moved the
reference clicks by a further 7 s. At most 5 rows per group (status by
role) then found a match, and none was *same*. So chance matching is rare.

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
blocks) comes from close sequential codas, not from overlaps. Dates:
2015-04-01 +19, 2014-04-29 −4, 2015-03-19 and 2016-05-12 0. Including
unconfirmed clusters, the tracker got 5 of the 150 held overlapping clusters
exactly right.

## Checks before reading the result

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
- **Recount.** `check.py` is separate code (csv, bisect, lists). It rebuilds
  offsets, outcomes, M1 totals, clusters, both dev choices, the held scores
  and the gate, and agrees with `results.txt` on all of them.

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
rows as their own reference, tracker did not beat a gap threshold), #3074 (list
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
