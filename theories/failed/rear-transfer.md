# Predicting no change beat a shift in last-quarter timing

T-954 · [#954](https://github.com/DenisSergeevitch/whales2human/pull/954)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/32e2108476f2195bd9d99ad46cd189a406c94827)
· [Replay](../../experiments/README.md#last-quarter-timing)
· [Independent check](../../experiments/rear_transfer_check.py)

**Retire the forecast.** In the earlier recordings the change cue
improved on a fitted history by .000153. Predicting no change beat
that cue on ten of twelve dates. On both May 2018 test dates the
cue raised error against history too. On 67 of 81 earlier trials,
the part of the intervening call used in the forecast is contained
within just one gap.

## What could be predicted at the end of A?

Use three consecutive calls in a recording. P and B have the same
tag wearer's local credit. A has a local other credit. At the
annotated end of A, given an eligible B, predict a change from P
to B in how much of total duration is spent in the last quarter
by gap index. Expect a shift from P to A to predict one in the
same direction from P to B. We do not establish caller identity
at A, hearing, live detection of its end or a behavioral response.

Divide the gap index into n steps, one per gap. Give each step a
share of total duration equal to its gap divided by call duration.
Split a step across quarter boundaries in proportion to its width
on that grid. Write Q for the last quarter's total share. The cue
is Q(A)−Q(P), target Q(B)−Q(P). Shared P can itself induce a
positive relation. Ridge predictions may also shrink toward
typical changes despite many similar consecutive calls.

If the last gap accounts for fraction f of the duration, its
contribution to Q is f × min(1,n/4). At four or fewer gaps
**that is all of Q**. We check whether a larger shape comparison
is needed after supplying these two quantities for each of P and A.

## Selection

Reuse [the earlier screen](https://github.com/weals-theater/whales2human/tree/a7a686fd6c79a869d4f9ae26c8a424b024787d49/experiments/rhythm-tests/turngap)
and extend its selection to [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings)
using May roles and exclusions from [T-887](https://github.com/DenisSergeevitch/whales2human/pull/887).
Unlike [T-947](https://github.com/DenisSergeevitch/whales2human/pull/947),
the forecast precedes B and requires three or more marks per call
and completed, nonoverlapping calls.

On each [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
date select the tag with most valid known wearer calls of at least
three marks with a suffix in REC, lexical ties. Use such recordings,
sorting all rows before checking eligibility. At P and B require
Whale 1, Focal 1, same positive IDN excluding 9999. At A require
Whale 2, Focal 0 and IDN 0. In May use the local flags 1,0,1.
Exclude disputed sw140b_Coda_27 and sw143a_Coda_8. Require unique
starts, positive gaps with the first two ≥10 ms, P over before
A and A over ≥50 ms before B, both start separations ≤30 s.
Veto an equal-length copy on another tag on that date within
2 ms at every gap, for competing wearer credits in S19A and any
role in May. Require two cases per scored date.

| Source | Candidate triples | Disputed | Quality | Roles | Timing | Retained | Recordings | Distinct rows |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S19A | 1,942 | 0 | 107 | 1,526 | 228 | 81 | 39 | 214 |
| May | 704 | 112 | 11 | 501 | 46 | 34 | 11 | 89 |

## Held-date comparison

History uses four quarter shares for P, log number of gaps,
duration, first and last gaps for P and A, log wait from P
ending to A starting and log start separation. As in the screen,
include both cue and target transforms of P relative to uniform.
They coincide for this question, so Q(P)−.25 appears twice.
The stronger base adds f and its exact contribution to Q for P
and A separately. Adding the cue provides the last-quarter change.
The donor control uses each other same-date Q(A) in the cue only,
holding Q(P) fixed and averaging the resulting losses. The screen
had shifted the whole cue and gave .020977 earlier. Keeping P
fixed changes this to .020842.

Use ridge 10 with population scaling from training, free intercept
and unclipped mean absolute error. Withhold entire earlier dates.
For each May day train on all earlier dates and no May outcomes.
Dates receive equal weight. Every May trial is on reused recordings
but the scores for this question were withheld until the plan.
The disjoint repeat keeps earliest eligible returns, by time on
earlier dates, by sheet then time in May, forbidding row reuse and
applying the date minimum again.

| Sample | n | History | Cue | Donor | Training median | No change | Strong | Strong + cue | Strong donor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Earlier | 81 | .020446 | .020293 | .020842 | .016540 | .016377 | .020409 | .020430 | .020687 |
| May 20 | 18 | .039637 | .039886 | .039756 | .014870 | .014870 | .038863 | .038766 | .038685 |
| May 23 | 16 | .053192 | .053680 | .053838 | .040962 | .041036 | .055536 | .055523 | .055000 |
| Disjoint earlier | 61 | .024571 | .024554 | .025140 | .019597 | .018931 | .024440 | .024409 | .024866 |
| Disjoint May 20 | 13 | .047247 | .047190 | .047042 | .014121 | .014032 | .045358 | .045110 | .044994 |
| Disjoint May 23 | 11 | .062579 | .062822 | .063401 | .042896 | .042790 | .064010 | .063926 | .063643 |

All three primary samples cleared the count and cue variation floors.
The mean standardized cue slope was +.003586 earlier and +.002475
with last-gap controls. For the primary cue, gain against history
was positive on eight dates and after any single omission, but
both training median and no change were better. For the strong
comparison, adding Q(A)−Q(P) raised earlier error. On both May
dates its donor was better. This defeats a specific shape benefit
under these controls.

| Earlier comparison | Mean gain | Central 95% | Omission range |
|---|---:|---:|---:|
| Cue over history | .000153 | −.000183 to .000452 | .000074 to .000273 |
| Cue over no change | −.003916 | −.006119 to −.001541 | −.004653 to −.003395 |
| Strong cue over strong | −.000021 | −.000199 to .000128 | −.000050 to .000005 |

These are 9,999 resamples of fixed earlier date scores, seed 43947.
The intervals ignore selection among questions, dependence across
days and uncertainty in fitting.

## How much is visible outside short calls?

Keep the same earlier fits and average within each nonempty date
in each subgroup. Short means at most four gaps, i.e. at most
five clicks. B length is used only after scoring.

| Group | Dates | n | History | Cue | No change | Strong | Strong + cue |
|---|---:|---:|---:|---:|---:|---:|---:|
| Short A | 12 | 67 | .015594 | .015463 | .013277 | .015691 | .015653 |
| Longer A | 6 | 14 | .051382 | .054028 | .039236 | .054373 | .056435 |
| Short P and A | 11 | 61 | .013864 | .013709 | .009141 | .014296 | .014277 |
| Either P or A longer | 7 | 20 | .044320 | .046307 | .039693 | .045150 | .046759 |
| Short B | 12 | 69 | .016156 | .015956 | .010171 | .016055 | .016076 |
| Longer B | 6 | 12 | .055831 | .055657 | .062022 | .057873 | .057742 |

On S19A lines 1731–1733, A had 18 gaps. Q increased by .331761 from
P to A but by only .000272 from P to B. Adding the cue increased
error from .039677 to .054382. On May 23 in sw143a_Coda_7 lines
53–55 A had 16 gaps. The cue was +.147421 and change −.009159.
Error was .075764 against .009159 for no change. Each May day
contained only three longer A calls. A future comparison needs
fresh encounters with a broader distribution of lengths.

The replay prints losses by date and every subgroup. Codex separately
checked case selection, integrated masses, QR fits in raw predictor
units and explicit replacements. An initial checker used raw ticks
across the two sampling rates and stopped on May 20. Converting
its timing columns to seconds as in the original calculation
resolved the discrepancy. Predictions and rules were unchanged.
All 200 comparisons across the two reuse policies agreed within
1e−9. This checks computation on the same tables.
