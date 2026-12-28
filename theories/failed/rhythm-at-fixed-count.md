# Keeping the count, does B follow the latest opening?

27 December 2026 - @ivanbaluta - [#3773](https://github.com/DenisSergeevitch/whales2human/pull/3773)

Follow-up to [T-1887](../current/uneven-return.md) on seven reused Dominica dates.

**Retire the quarter-step forecast.** When B kept its click count, its
previous opening predicted the next one better than moving towards the
intervening opening. Error rose **11.5% with equal weight per date**
as planned and **2.6% with equal weight per return** in a later check.
Four dates with just 18 of 129 returns accounted for 89% of the
date-weighted difference. A stricter sample reversed the comparison,
but one example carried most of that advantage.

## Which part of the rhythm?

Listen for the middle of the first three gaps. Gaps of 100, 150 and
100 milliseconds give the middle gap a relative length of 1.5.
Halving all three times gives exactly the same answer. We use the natural
log of that ratio, with the geometric mean of the two outside gaps as
the denominator. A steady factor of change from gap to gap also scores
zero. This leaves overall speed and a steady acceleration untested.

B has two consecutive marked starts P and Q. A is the latest qualifying
other-role opening after P's fourth click and before Q starts. C is the
latest one before P starts. Each needs four clicks. A and C could come
from different animals. At Q's first mark, estimate its opening from P
alone or move one quarter of the way from P towards zero, C or A.
Use the final count of Q only to score returns with the same count as P.

[T-1887](../current/uneven-return.md) compared the size of a two-gap
difference with earlier openings. [T-697](rhythm-bend.md) asked whether
another start predicted a reversal. Here we use the signed length of
the middle gap in the actual intervening opening. See the
[coda choice guide](../current/coda-choice-summary.md) and
[shared rhythm](../current/shared-rhythm.md).

## What won?

Mean absolute error in log units. Lower is better. Each date gets one vote
in the mean, however many returns it supplied.

| Sample | Returns | P alone | Towards zero | Towards C | Towards A |
| --- | ---: | ---: | ---: | ---: | ---: |
| 16 Apr 2014 | 5 | .03759 | .04283 | .03968 | .04243 |
| 24 Apr 2014 | 5 | .04691 | .09193 | .03819 | .04290 |
| 29 Apr 2014 | 2 | .02265 | .08024 | .02881 | .03530 |
| 2 Mar 2015 | 71 | .11289 | .12816 | .10629 | .11207 |
| 19 Mar 2015 | 15 | .07874 | .11512 | .08088 | .07908 |
| 26 Mar 2015 | 25 | .06543 | .08832 | .05848 | .07130 |
| 31 Mar 2015 | 6 | .05710 | .06760 | .09189 | .08673 |
| **All seven dates** | **129** | **.06019** | **.08774** | **.06346** | **.06712** |
| A and C suggest opposite moves | 29 | .04479 | .10347 | .09030 | .06739 |
| A differs in count from B | 37 | .06081 | .08122 | .07955 | .10981 |
| A and C share count and type | 91 | .05843 | .08561 | .05110 | .05637 |
| No row reused | 94 | .06074 | .08568 | .06008 | .06671 |
| Strict screen | 74 | .07722 | .09767 | .08469 | .07061 |

The [first plan](https://github.com/ivanbaluta/whales2human/blob/ab45935806e13e6f4ec463a8cfa8fb008cec14b8/experiments/rhythm-at-fixed-count/plan.md)
required a 5% reduction against all three alternatives. A beat P on
61 returns and lost on 68. It beat zero on 77 and lost on 52, beat C
on 52 and lost on 77. No ties. Every date deletion left A worse than
P by .00315 to .00875 and C by .00213 to .00512. In the 29 cases where
A and C pulled in opposite directions, Q moved towards A 12 times and
towards C 17 times. The size of those moves matters too.

Two examples from 2 March, [S19A](../../SOURCES.md#s19a-retagged-deployment)
lines C, P, A, Q, counting the header as 1. At 486, 487, 488, 489,
B kept five clicks and A had four. Moving towards A cut error from
.45935 to .26378. At 126, 128, 129, 130, B also kept five, A had
20 and the error rose from .05515 to .30746. The second quartet
had overlapping calls and failed the strict screen.

For the planned squared-error diagnostic, mean(d*r) was .007736764
and mean(d*d) .062714136, with d = A minus P and r = Q minus P
on the log scale. The gain over P is positive for weights above zero
and below about .24673. At .25 it is -.00005125. Smaller moves can
help under that loss on these records. The primary absolute-error
comparison used the fixed quarter step throughout.

## How much do the weights matter?

[@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3773#issuecomment-8123148704)
pointed out that four dates with fewer than ten returns each have
4/7 of the weight. The six returns on 31 March alone account for 61%
of the net difference between A and P. Giving every return equal
weight shifts 55% of the weight to 2 March (71 returns).

| Weighting | P alone | Towards zero | Towards C | Towards A | A vs P |
| --- | ---: | ---: | ---: | ---: | ---: |
| Equal dates, planned | .06019 | .08774 | .06346 | .06712 | +11.5% |
| Equal returns, post hoc | .09025 | .11065 | .08698 | .09258 | +2.6% |

C beats P by 3.6% with equal returns. A misses the 5% target either
way. Across all 823,543 ordered draws of seven whole dates with
replacement, the 2.5th and 97.5th percentiles of the change for A
versus P were +0.35% and +30.40%. The size of the loss depends heavily
on which dates recur. The draws reuse the same seven dates.

## Can the scoring rule recover a planted change?

The review reported a 99% pass rate for a simulated quarter step.
The noise sampling and exact comparisons were unspecified. In two
[post-score checks](../../experiments/rhythm-at-fixed-count/sensitivity.md)
we drew observed changes in B's rhythm as noise, either across all
returns or within each date. We added that noise to P alone or to
P plus a quarter step towards A. Each row counts passes out of 2,000.

| Noise source | Planted step | 5% better than P | 5% better than all three | Full rule |
| --- | ---: | ---: | ---: | ---: |
| All returns | None | 8 | 7 | 0 |
| All returns | Quarter | 1,835 | 1,789 | 1,157 |
| Same date | None | 0 | 0 | 0 |
| Same date | Quarter | 2,000 | 1,992 | 1,433 |

With same-date noise, **99.6%** cleared all three margins. Requiring
an advantage after each date deletion and in both the opposing and
strict samples reduced this to **71.65%** (95% Monte Carlo interval
69.63-73.58%). With pooled noise, **57.85%** passed the full rule
(55.67-60.00%). These intervals cover simulation error only.
The forecasts and selection stayed fixed. Sampling changes independently
breaks links between calls, and the changes may include real responses.
These rates cannot tell us how often a whale responds to another.

## Why does the strict result differ?

Of the 129 quartets, the first failures in order were incomplete or
tiny intervals (3), release margin (4), cross-tag link (6), disputed B
(0), full-call overlap (24) and a further other-role start (18).
The 74 left span six dates. Moving towards A lowered error by 8.56%
against P, even though it won only 36 of the 74 individual comparisons.

**Post hoc checks.** Keeping all original examples on just these same six
dates still gives .07242 for A versus .06644 for P on 127 returns.
Selection within dates matters. On 16 April the screen kept only one
quartet, lines 3228, 3231, 3232, 3233. B kept nine clicks. A had five.
Its update cut error from .08023 to .04238. This one quartet had the
weight of all 45 strict examples on 2 March combined. Dropping 16 April
leaves .07625 versus .07662, a 0.48% reduction. All six strict date
deletions kept a positive difference in favour of A over P, ranging
from .00037 to .01015. Before filtering on Q's count, A also lost to P
on the 180 usable openings, .08079 versus .07448.

## Reproduce and challenge

From 2,992 labelled rows on 13 tags, the seven fixed views supplied
2,424 rows in 101 sections. Of 782 consecutive B pairs, 17 missed the
time window, four lacked an eligible P, 565 lacked A and 15 lacked C.
Of 181 estimates, one lacked a usable Q opening and 51 had a change
of count. The 129 scored quartets use 416 distinct rows (1,664 prefix
marks) in 32 sections. These are annotation counts. Several rows can
record the same sound. The number of independent encounters is unknown.

Use the [three pinned inputs](../../experiments/count-roles/plan.md#inputs-and-split)
under DATA and Python 3.12 with its standard library. The [plan](../../experiments/rhythm-at-fixed-count/plan.md)
specifies the split, windows, controls and [later checks](../../experiments/rhythm-at-fixed-count/plan.md#after-scoring---27-december-2026).

```sh
python -I experiments/rhythm-at-fixed-count/run.py DATA --cases
python -I experiments/rhythm-at-fixed-count/check.py DATA
python -I experiments/rhythm-at-fixed-count/sensitivity.py DATA
```

Expect `all 129 7 0.060186347 0.087742333 0.063461498 0.067116409`
and 181 forecasts unchanged after masking. A separate reconstruction
from the three CSVs agreed on all 129 line quartets and the errors.
An independent implementation of the added checks matched all twelve
simulation counts above, including 1,157 and 1,433 full passes.
Masking keeps annotated roles, starts and section labels fixed. It
cannot validate how the openings were originally assigned.

The Dominica Sperm Whale Project recorded the calls. Assayag, Gero,
Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment)
provides the marks and roles. Sharma et al. with Project CETI and DSWP
provide [S01](../../SOURCES.md#s01-dominica-dialogues) for restoring
sections. @lemonleks provides [S3092L](../../SOURCES.md#s3092l-cross-tag-links)
for provisional links. These dates overlap [#3463](../current/retained-count.md).
Missing marks, shared activity, source identity, attachment, movement,
echoes and arrival times remain unresolved. No test of hearing or intent.

For a new test, find independently localized pairs on several unused
dates with continuous coverage, verified arrivals, pre-cue movement
and repeated disagreements between current and earlier openings on
each date. Keep the first-click cutoff and score all eligible returns
before examining any fixed-count subset.
