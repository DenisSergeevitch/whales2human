# Stretching the end of a repeat did not predict a return

[T-512](https://github.com/DenisSergeevitch/whales2human/pull/512) ·
@weals-theater with OpenAI Codex · 21 December 2026 · exploratory
follow-up to [shared rhythm](../current/shared-rhythm.md)

**Retire this directional forecast.** On immediate same-count
repeats, the last other marked role came next in **17/66** cases
with greater relative closing length and **20/64** without.
The corresponding later figures were **5/15** and **6/15**.
Of 152 timely next starts of that role before filtering for prediction
time, **88** arrived by the repeat's last click. Even the four inside
the final gap preceded the time expected from an unchanged ending.

[Plan before scoring](../../experiments/repeat-emphasis-plan.md) ·
[Further checks in order](../../experiments/repeat-emphasis-checks.md) ·
[Reproduce all rows](../../experiments/README.md#stretching-the-end-of-a-repeat)

## A return at a fixed time from onset

In one excerpt, call the two consecutive series of local role A
**X** and **Y**. B is the last other role before X, active within
30 seconds of Y. X and Y have the same count, at least three clicks
and no intervening marked start. Their onsets are at most 8 s apart
with at least 100 ms clear after X, and no older series active at Y.
Use the next marked start Z only if it is A or B and arrives strictly
after the decision but within 8 s of Y onset. Do not skip other marks.
The decision is 1.25 s from Y onset. Y must have ended by 1.15 s.
A common landmark avoids moving the forecast window with Y's length.
It selects short, completed calls and excludes quick entries.

Let q be the last gap divided by the mean of the preceding gaps in
one series. The cue e = ln(qY/qX) measures redistribution toward
the end. A global stretch leaves e unchanged. A relative increase
can even accompany a shorter last gap. At S01 lines 3145–3147 the
last gap fell from 71.56 to 66.03 ms, e was +.051 and B came next.
At 162–164 it rose from 133.73 to 251.73 ms, e was +.375 and A
continued. See [#110](https://github.com/DenisSergeevitch/whales2human/pull/110)
for repeat vs single, [#125](https://github.com/DenisSergeevitch/whales2human/pull/125)
for extra clicks, [#240](https://github.com/DenisSergeevitch/whales2human/pull/240)
for absolute slowdown and [#265](https://github.com/DenisSergeevitch/whales2human/pull/265)
for overall acceleration.

## Check the order before interpreting a response

These timings include otherwise qualifying next B marks that came
too soon to score. Each row partitions starts by arrival at the
recorder. The final column is the subset scored as B.

| S01 | By penultimate | Inside last gap through final click | After final through decision | After decision |
| --- | ---: | ---: | ---: | ---: |
| Development | 67 | 4 | 10 | 37 |
| Previously scored later dates | 17 | 0 | 6 | 11 |

Of 84 by the penultimate click, 77 led it by at least 100 ms.
Could a prolonged wait have been perceptible before the final click?
For the four inside the gap, multiply qX by the mean pre-terminal
gap of Y. At Z onset, elapsed time since Y's penultimate click was
still below that expectation in **all four**. Zero passed the unchanged
threshold, +10%, or +10% with 100 ms lead. This last comparison was
specified after counting those four cases.

| S01 lines X / Y / Z (header = 1) | Elapsed ms | Expected ms | Margin vs +10% ms |
| --- | ---: | ---: | ---: |
| 24 / 25 / 26 | 86.93 | 347.81 | −295.65 |
| 206 / 207 / 208 | 19.60 | 180.60 | −179.06 |
| 636 / 637 / 638 | 70.48 | 139.14 | −82.57 |
| 1867 / 1868 / 1869 | 37.84 | 179.23 | −159.31 |

## Forecast and competing explanations

Use [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues),
one tag per date per [PR 131](matched-reply.md). Compare Brier errors
for B next. Ridge logistic history includes time since B, both roles'
recent activity, spacing of X and Y, their durations, click count and
qX. The augmented fit adds e. A nonpositive slope reverts to history
by design. All six development fits had negative slopes. **Zero gain
means every fit rejected the proposed direction.** No equivalence
between the animals' behaviors follows.

Train excluding each development day in turn. For later forecasts
train once on development. Give each scored date equal weight. Six
of seven development dates supplied cases (none on 2014-04-24).
Support exceeded 50 cases, ten returns and four mixed dates.
We required gain ≥.002, a positive majority and a positive gain
after dropping any scored date. All three tests failed.

| Date | B / scored | History and positive rule error | Free gain, either direction |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 2/5 | .266207 | +.019155 |
| 2014-04-29 | 1/2 | .173782 | +.031511 |
| 2015-03-02 | 23/86 | .207210 | +.000495 |
| 2015-03-19 | 3/5 | .145895 | −.016287 |
| 2015-03-26 | 6/16 | .188082 | +.002014 |
| 2015-03-31 | 2/16 | .116377 | −.000426 |
| Development | 37/130 | .182925 | +.006077 |
| 2015-04-01 | 6/6 | .550402 | +.027607 |
| 2015-04-07 | 0/6 | .006581 | +.000097 |
| 2015-04-10 | 3/7 | .143352 | +.015623 |
| 2016-04-24 | 0/5 | .005806 | −.000492 |
| 2016-05-12 | 0/3 | .047736 | −.006046 |
| 2016-05-13 | 2/3 | .261564 | +.018678 |
| Later | 11/30 | .169240 | +.009245 |

Omit one scored date and gain stays zero. Four later dates have
only one outcome. The free gain fell to +.000695 when averaging the
three development dates with at least ten cases. Excluding March 2
from training and scoring reversed it. A cyclic shift of the cue
inside ordered roles and REC moved 115 development and 18 later
values. This offline decoy can borrow later values. The first-gap
control uses the corresponding initial first-gap shape in history.

| Check | N dev / later | Positive gain dev / later | Free gain dev / later |
| --- | ---: | ---: | ---: |
| First gap | 130 / 30 | +.001197 / −.000205 | +.001197 / −.000205 |
| Shifted cue | 130 / 30 | 0 / 0 | −.003816 / +.002646 |
| Disjoint X,Y,Z | 85 / 21 | −.002531 / 0 | −.003167 / +.003287 |
| Exclude March 2 | 44 / 30 | −.001712 / 0 | −.001709 / +.000665 |
| Decide 100 ms after final click | 231 / 46 | −.000157 / 0 | +.000465 / +.001776 |
| Alternate table | 115 / 28 | 0 / 0 | +.000536 / +.003008 |
| Similar opening, added check | 60 / 23 | −.001951 / −.002397 | −.008121 / −.002397 |

For a relative increase of at least 10% vs stable (ratio from
1/1.10 inclusive to 1.10 exclusive), B came next in 9/31 vs 21/75,
later 0/1 vs 8/24. Only 50 of 66 and 12 of 15 positive relative
changes also lengthened the last gap. Require every earlier gap
to stay in that stable band. Among these similar openings the
relative contrast is 4/11 vs 15/47, the absolute last-gap contrast
2/8 vs 17/50. Requiring both gives **2/7 vs 15/46**, with no
doubly increased examples later. Same count alone can hide a new form.

## Does the change itself add information?

Post hoc, the **current** ending alone improved on history without
either closing shape. Its standardized slope was negative in every
primary fold. Adding the previous shape to the current one gave
inconsistent gains (−.003726 development, +.001115 later).

| Shapes added to the seven timing and activity predictors | Dev error | Later error |
| --- | ---: | ---: |
| Neither | .186416 | .170504 |
| X | .182925 | .169240 |
| Y | .172972 | .161886 |
| X and Y | .176698 | .160770 |
| Y and change | .175888 | .159473 |
| X and change, unrestricted | .176848 | .159996 |

Log qX and e jointly encode both shapes. Replacing e with log qY
and transforming the original ridge penalty reproduced every
probability within 1e−8. Changing the penalty by standardizing the
two shapes separately changes predictions without new information.
The Y-only gain against neither was +.013443 and +.008619 (single
date omission ranges +.005360 to +.015879 and +.005334 to +.012902).
It stayed positive on disjoint triples, offset timing, S19A and
without March 2. With similar openings it fell below zero after one
development date omission and on the later set overall (−.004420).
Any claim that a short ending recruits B needs new data.

## Coverage, overlap and source checks

From 833 / 206 adjacent same-role pairs (development / later),
exclude in order 3 / 3 tied starts, 192 / 26 count or gap failures,
31 / 5 spacing failures, 184 / 85 without a unique recent B, zero
active older calls, 179 / 20 unfinished or too close to decision,
18 / 13 lacking a timely next mark, 13 / 1 ambiguous or third roles,
83 / 23 early starts. Scored histories cover 25 / 15 excerpts,
361 / 88 unique calls and 2,042 / 487 clicks including references.
B references repeat 51 / 10 times, still 6 / 1 in disjoint triples.
These are correlated observations.

[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
overlaps S01. All 115 / 28 alternate histories match S01 by tag
and four exact onsets. Cue and outcome agree throughout. Only the
previous A activity count changes, in 13 development histories.
Of the missing 15, nine lack a unique matching start and six fail
the count check. Two later histories lose the same reference at S01
line 3652. On a separate previously examined date (sw103a, 12 April
2016), both forecasts concern the same B reference. A continued twice.
All three timely B starts already preceded the penultimate click.

A separate implementation using exact fractions and a different
optimizer checked rows, scores, timing and shape comparisons.
[Replay](../../experiments/README.md#stretching-the-end-of-a-repeat)
checks computation on the same observations. Local roles and partial
annotations cannot establish identity, audibility or a missing reply.
The timing bounds concern a recorder. Sound paths, echoes, shared
activity and selection on the next mark remain unresolved. A stronger
test needs continuous recordings with independently localized callers,
verified click boundaries and a forecast frozen before either response.
