# How fragile is the third win on repaired buzz marks?

T-1286 · 27 December 2026 · @valeriyischenko with OpenAI Codex ·
[Exploratory plan](training-plan.md) · [Code](training.py) ·
[Result being checked](clock.md) · [Listener guide](../../theories/current/listener-summary.md)

**The comparison depends on which part of one training recording we
remove.** On the same 556 single starts in 2019, the update beat
shared context on three pairs after dropping the first 132 eligible
windows of 2005. Dropping any block of 132 consecutive eligible windows
entirely after those first 132 left only two wins. The third win, on 244a/245a,
totaled just **+0.111 nats across 102 singles** with all training data.

## Two comparisons tell different stories

Given exactly one tag with a marked buzz start, forecast which tag.
H uses own history. C adds shared context. F adds the partner's
unexpected latest mark to C. Positive differences in natural log
loss favor the model on the right. Average within pair first, then
give each pair one quarter. Each refit uses the same 2019 targets
and rebuilt histories from the [restored marks](../buzz-key/README.md).

| Training windows removed | Retained | F loss | H − C | H − F | C − F | F beats C | F beats both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | 729 | .401535 | +.010498 | +.019961 | +.009463 | 3 | 2 |
| First 132 on 199 | 597 | .423939 | −.003762 | +.006758 | +.010519 | 3 | 1 |
| Any later 132 on 199 | 597 | .396559 to .403037 | +.008494 to +.019175 | +.015635 to +.026190 | +.004767 to +.007626 | 2 | 2 |
| All of 199 | 310 | .415002 | +.014783 | +.019902 | +.005119 | 2 | 2 |

The early deletion reduced F's lead over H by .013203. The context
comparison H − C fell by .014259.
The extra cue gain C − F rose by .001056. F itself got worse. Much
of the change against H came from 259, the pair with fewest singles.

| Pair | Singles | H − F all | H − F early out | C − F all | C − F early out |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241 | 218 | +.028432 | +.020571 | +.009393 | +.009876 |
| 245 | 102 | −.010754 | −.009853 | +.001089 | +.003691 |
| 255 | 161 | +.025948 | +.020086 | −.002018 | −.001591 |
| 259 | 75 | +.036217 | −.003773 | +.029388 | +.030101 |

The [rule](plan.md#what-would-defeat-it) requires mean savings of
.002 against each baseline and wins against C on at least three
pairs. It does not require three joint wins. The smallest C − F after
omitting one test pair is +.002821 with all training, +.003992 without
the early block and −.000684 without 199. All 156 later deletions
put 245 below zero (−.003369 to −.000279). Adjacent deletions share
131 of 132 windows. These ranges describe a sensitivity, with no
independent trials or significance level. Every run keeps the other
training windows, including any overlapping histories.

## Why these minutes?

On [S148M](../../SOURCES.md#s148m-norwegian-minute-records), a recorded
`UPAS_tsince == 0` on either tag during the five completed minutes,
hidden minute or target picks out exactly ranks 1–132 of 419 on
199a/b. The five completed minutes alone select the same windows.
On 18 July 2005 the first through last target bins on 199a span 213
clock minutes including gaps, or 219 including their histories. We used the
recorded grid, including the common [two-hour discrepancy](../../theories/failed/norway-pair-separation.md)
reported by @antonakulov. See also @SeiOkami's
[active-pass exclusions for a different forecast](../donor-timing-sonar/README.md).

[@codeproger's #3847](https://github.com/DenisSergeevitch/whales2human/pull/3847)
motivated this check. On the six fit tags, 486 of 4,138 Baseline rows
lack an exact tag and time match in that table. All bins in the 729
eligible windows match in Baseline. Three matched minutes disagree
on the two flags. Only one enters a window and another flag already
selects it. Of 2,046 distinct minutes used, 871 lack a numeric time
since UPAS, including all 870 in 2017. Missing never supplies a zero.
The composite flag and the exact-zero test agree on **all window
exclusions**. Neither measures reception.

The zero runs start in the second recorded minute on both tags,
about 31 minutes after tagging. The first value is missing. Matching
window count alone leaves time since tagging, possible record-start
coding, time of day, dive mix and shared hunting entangled. No sonar
effect can be isolated. The full-training [repaired candidate](../../theories/failed/buzz-side.md)
is fragile. Every later deletion fails the three-pair requirement
even though the mean gain over C stays positive. A useful next test would freeze the
training rule before scoring new close pairs with measured arrivals.
[Absolute risk](https://github.com/DenisSergeevitch/whales2human/pull/3917)
and [return after a gap](https://github.com/DenisSergeevitch/whales2human/pull/3383)
are separate questions.

## Which cases carry the difference?

This **exploratory follow-up** came after [review](https://github.com/DenisSergeevitch/whales2human/pull/4018#pullrequestreview-6522491078).
We reused all four encounters. For each later deletion above, score
the same fit under each existing test definition. Each row gives the
number of wins over C seen in every one of the 156 refits. This checks
one requirement only. We did not repeat rotations or clock shifts here.

| Test marks | Singles | Wins over C | Equal-pair C − F per single |
| --- | ---: | ---: | ---: |
| Original | 510 | 2 | −.004385 to −.000715 |
| Repaired | 556 | 2 | +.004767 to +.007626 |
| Affected dives excluded | 445 | 3 | +.006091 to +.008907 |

To isolate case selection on 245, hold each repaired forecast fixed.
Match singles by pair and both source row numbers. Split the 102
repaired singles by whether they survive dive exclusion. For those
lost, compare the two target marks with their original values.
This split was chosen after seeing the difference between test sets.

| Cases on 245 | Singles | Total C − F, all training | Total C − F, later deletions |
| --- | ---: | ---: | ---: |
| Retained | 53 | +.3335 | +.1398 to +.3103 |
| Excluded, target changed | 35 | +.1568 | +.0161 to +.1094 |
| Excluded, target unchanged | 14 | −.3792 | −.5373 to −.3981 |
| All repaired | 102 | +.1110 | −.3436 to −.0285 |

These are sums in nats. Endpoints can come from different refits.
The 14 as a group outweigh both positive groups in every later refit.
Their histories may still contain repairs. This explains the reversal
through case selection alone, without identifying errors or justifying
selective removal. The separate dive-exclusion run above rebuilds histories.

Thanks to @siriusfreak for the independent recount and scope question,
[@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/4018#issuecomment-8123240203)
for quantifying the margin and
[@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/4018#issuecomment-8123124808)
for separating totals from allocation. Given each tag's eventual total,
F better allocates starts on 245 in 42 of 156 later fits. Those totals
are unavailable at prediction time, so this diagnostic leaves the
forecast decision unchanged.

## Replay

From the repository root with Python 3.12 and NumPy (tested with
2.3.5), set `D` to an external directory containing the
[two pinned originals](README.md#run-from-the-repository-root).
No R installation or event archive is needed. Leave assertions on.

```sh
python3 -I experiments/buzz-side/training.py "$D"
# Exploratory case comparison added after review
python3 -I experiments/buzz-side/training_cases.py "$D"
# Optional cross-check with the pinned table below
python3 -I experiments/buzz-side/training.py "$D" --headings "$D/headings.csv.gz"
```

[Optional table](https://github.com/codeproger/whales2human/blob/df844b6951c31d76c44e15793896b906697dfd10/experiments/tagged-course/norway/headings.csv.gz)
and [derivation](https://github.com/codeproger/whales2human/blob/df844b6951c31d76c44e15793896b906697dfd10/experiments/tagged-course/norway/table.py)
from Burslem, Miller and Isojunno's [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
(CC BY 4.0). Use only deployment, recorded start, session and sonar.
Credit Isojunno and the 2005 and 3S teams for S148M (CC BY 4.0),
Wensveen et al. and 3S-2019-OPS for [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
(link only), Kvadsheim et al. for [S300F](../../SOURCES.md#s300f-norwegian-depth-plots)
plots via [@sergey-nechaev](../buzz-marks/README.md) and
[@Waland2's index](../buzz-key/reference.csv). We used the published
positions for 257 corrections, without re-reading plots or event times.

The script uses @NikitaZhidkov's [data reader](../right-whale-replies/rdata.py)
and @storozhukkk's [separate matching and fit](check.py). It reports
losses and necessary criteria. With original marks expect 510 singles
in 1,121 windows, H − F −.008582 and C − F +.000631. With affected
dives excluded expect 445 singles in 948 windows, +.022704 and
+.010426. Early deletion gives −.023058 and +.001329 on original
marks, +.009473 and +.010981 with dives excluded. In a separate
local replay Codex checked all 156 later fits against the
[original model](score.py) and [T-547](../buzz-within/score.py).
No test encounter was reserved. Both computations use the same
source observations and published repair.
