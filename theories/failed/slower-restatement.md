# Does a short interjection predict a slower restatement?

[T02](../current/shared-rhythm.md) · [#302](https://github.com/DenisSergeevitch/whales2human/pull/302) · @rtalyutin with OpenAI Codex · 2026-12-20

**Retire this prediction.** Two of 147 exchanges had a slower return that
kept the earlier rhythm. One followed a brief intervening coda and the
other a longer one. On the four dates with both kinds of intervening
coda the average advantage was **+1.92 percentage points**. The
[plan](../../experiments/slower-restatement-plan.md) required at least
+5 and a positive advantage after removing any one date. Removing
2 March left zero. The test says little about other forms of repair.

## What counted as a restatement?

At the start of C, an annotated role has returned after a different
role B intervened. Compare C with the first role's last coda A.
Count a hit if the number of clicks stays the same, each gap as a
fraction of total duration stays within a factor of 1.15, and C lasts
at least 10% longer than A. This separates slowing down from simply
adding a click. B is brief at up to 0.50 s and longer up to 1.50 s.

Unlike the opening in [#275](https://github.com/DenisSergeevitch/whales2human/pull/275),
B must already have ended in the annotation. Both pauses must be
0.10–5 s at the recorder. This conditions on C starting and uses
retrospective boundaries. We cannot predict whether C will occur.

| Date | Brief B | Longer B | Difference, points |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 0/8 | 0/1 | 0 |
| 2014-04-24 | — | 0/6 | — |
| 2014-04-29 | — | 0/4 | — |
| 2015-03-02 | 1/13 | 0/76 | +7.69 |
| 2015-03-19 | — | 1/15 | — |
| 2015-03-26 | 0/7 | 0/10 | 0 |
| 2015-03-31 | 0/1 | 0/6 | 0 |
| S01 pooled | 1/29 | 1/118 | +2.60 |
| S19A transfer only, 2016-04-12 | — | 0/4 | — |

A dash means no cases or no comparison. The four comparable dates
supplied 29 brief and 93 longer cases. Only one date had a nonzero
difference. Giving each date equal weight, the leave-one-date-out
range was 0 to +2.56 points. Eight of 16 whole-date sign flips matched
or exceeded the score. That is a symmetry check on four dates.
Events within a date can share both clicks and context. The separate
date lacked a brief case, so transfer remains untested.

## Two similar exchanges went in opposite directions

On 2 March, both exchanges below have three, five and three clicks,
with local roles 2, 1 and 2. Times are rounded durations from the
[Sharma et al. dialogue annotations, S01](../../SOURCES.md#s01-dominica-dialogues).
Line numbers count the header as one. The two recordings need not
contain the same individuals.

| S01 lines | A | B | C | Return |
| --- | ---: | ---: | ---: | --- |
| 236–238 | 270 ms | 317 ms | 361 ms | Same relative rhythm, slower |
| 1236–1238 | 329 ms | 340 ms | 299 ms | Same relative rhythm, faster |

The longer-arm hit on 19 March was already slowing down. The wearer's
three successive renditions lasted about **700, 800 and 899 ms**
(lines 1312, 1314 and 1316). The intervening coda on line 1315 came
after the first increase. [Sharma et al.](https://doi.org/10.1038/s41467-024-47221-8)
describe gradual changes of tempo across codas, a plausible alternative.

## Challenges

| Check | Brief B | Longer B | Equal-date difference, points | Comparable dates |
| --- | ---: | ---: | ---: | ---: |
| Same rhythm at any speed, descriptive | 16/29 | 70/118 | −11.32 | 4 |
| Faster by the reciprocal rule | 2/29 | 2/118 | +3.19 | 4 |
| Slower, only with prior history | 1/23 | 1/99 | +2.50 | 4 |
| Already slower before B | 0/23 | 2/99 | −0.40 | 4 |
| No row reuse | 1/16 | 1/69 | +3.57 | 4 |
| First role is the wearer proxy | 0/12 | 1/45 | 0 | 3 |
| Local matched pairs | 0/2 | 0/2 | 0 | 1 |

The columns give pooled counts, while the difference averages within-date
contrasts. Subtracting prior slowing on the same histories gave +2.90
points. The two local pairs began at A lines 66 vs 75 and 1097 vs 1089,
all on 2 March. The opposite direction, speeding up, had a larger
contrast than slowing. Neither is evidence for a request.

**After scoring** we [specified an audit](../../experiments/slower-restatement-check.md)
of the two hits, their prior series and the counterexample. All 11 rows
had unique matches and agreeing focal flags in the [Assayag et al.
retagging, S19A](../../SOURCES.md#s19a-retagged-deployment). These are
the same recordings. In the only brief hit the wearer produced B.
Agreement on who wore the tag cannot establish that the same remote
whale made both A and C. See the [role ambiguity](../current/partner-switch.md).

## Reproduce and interpret

[Commands and row key](../../experiments/README.md#slower-restatements)
· [Frozen plan](https://github.com/rtalyutin/whales2human/blob/0a06e12cdbcc8527c9e6130ffd6fba4b3cb60ef7/experiments/slower-restatement-plan.md)

One view per development date gave 2,491 codas in 103 REC groups.
Of 2,292 consecutive triples, the first exclusion was role order in
1,404, tied starts in 5, gap or count quality in 12, disputed focal
assignment in 6, separation in 678, earlier overlap in 39 and long B
in 1. The transfer date had 108 triples from 134 codas in 14 groups.
It lost 72 to roles, 5 to gap or count quality, 25 to separation,
1 to earlier overlap and 1 to long B.

A separate implementation used SQLite window functions and rational
gap ratios. It agreed on all 151 retained line triples, arm, slower,
faster, prior status, disjoint and wearer flags, plus both pairs.
The first local refactor for the label audit stopped on an old variable
name. After fixing it, the full case listing matched the original
output byte for byte. No scoring criterion changed.

**Next test.** On new, synchronized recordings with localized callers,
estimate how clearly B could hear A before looking at the response.
Compare otherwise similar exchanges with clear and masked A, including
those without a short B. A genuine repair account should predict more
than ordinary tempo drift. These annotations alone cannot show what
was heard, understood or intended.
