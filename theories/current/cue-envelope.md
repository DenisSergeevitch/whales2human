# Could ideal assignment of a missing cue rescue a forecast?

T-992 · [#992](https://github.com/DenisSergeevitch/whales2human/pull/992)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/60ecae6c9b0ec93c64f9047d10c5aa12ab0a8a81)
· [Replay](../../experiments/README.md#missing-cue-bounds)
· [Code](../../experiments/cue_envelope.py)
· [Additional source check](../../experiments/cue_sources.py)

**Even ideal flag choices lose on all 16 May 23 median-crossing
cases taken together.** For the primary question about hand and
automatic disagreement, the possible gains span zero on both
dates. The hypothetical stress test using Galápagos code frequencies
leaves the sign unresolved for three inputs. No missing measurement has
been recovered.

## Freeze the outcomes

[#981](https://github.com/DenisSergeevitch/whales2human/pull/981)
varied fourth-click answers after retiming. Here keep every
worksheet answer fixed and allow every possible value of one added
predictor per case, even choices incompatible with the actual
timing. This deliberately favours the augmented model. It bounds
how much a particular fixed fit could gain. Positive upper bounds
alone provide no evidence of a usable cue.

Fit [#974](https://github.com/DenisSergeevitch/whales2human/pull/974)
training examples with ≥2 cases per earlier recording date in
[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment).
Use [Beguš et al. S58B](../../SOURCES.md#s58b-spectral-labels)
on five-click wearer calls, joining by coda number, matching
wearer name and focal status and requiring duration agreement
within 1 ms. Of 1,375 shared automatic and hand keys, only six
fall outside the S19A key set. This comparison cannot assign
any such key to a [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings)
May worksheet. All S19A and S04 dates were previously examined.

Within a recording with suffix or first May worksheet sort by
start. Use the T-981 pools, skipping sw140b_Coda_27 and
sw143a_Coda_8. Require ≥3 clicks, unique starts, positive gaps
and A end ≥50 ms before the next marked start B. Use local
wearer and other flags. S19A uses role 1 with known positive
ID except 9999 and focal 1, or role 2 with ID 0 and focal 0.
May uses focal 1 and 0. Flag same-count matches on another
tag with all gaps within 2 ms that date, wearer pairs only in
S19A and all roles in May. Equality at 2 ms vetoes only S19A
wearer A for the four label tests. Recording roles, indirect
paths, echoes and missing marks preclude identifying a listener,
a true next response or silence.

## Seven fixed questions

For the four label tests require a five-click wearer A clear
of the alternate-tag screen and next other B within 10 seconds
of A end. Choose P as the other call ending latest between
50 ms and 60 seconds before A starts. P and B need not be the
same whale. Freeze at A end conditional on a marked B. Use P
gap summaries and shape, prior other activity, P to A wait,
A gaps, duration and relative duration. Drop every hand and
automatic column from history. The five automated labels come
from the alphabet a, i.

- **Delay**, primary. Add binary hand label disagreeing with
  the automatic majority to forecast log seconds to B.
- **Isolate**. Add label 2 = label 4 ≠ label 3 to forecast the
  change from P to B in log second/first gap.
- **Switch**. Add last two minus first two switch counts
  (−2 to 2) to forecast a three-click B.
- **Double**. Given a 3 to 2 split, add adjacency of the two
  minority labels to forecast both opening gaps longer in B.

For the other three tests require consecutive wearer P, other
A and same wearer B with starts ≤30 seconds apart successively,
P ending before A, all three clear of the alternate-tag screen,
first two gaps ≥10 ms. **Pulse** at A end forecasts reversal of
the order of first and last gap from P to B. Add the number
(0–2) of strict crossings of P's median of three pulse intervals
by A's first three values, requiring 1–10 ms in training.
Use P and A gap summaries, opening shape and start difference.
Remove all pulse columns from history.

For **Median** and **Maximum** use ≥4 clicks and third gap
≥10 ms, one tag per earlier date by most valid known wearer
rows with suffix and lexical tie break. At B click three given
four, predict whether gap three beats the median of P's first
three or the larger of B's own first two. Add the corresponding
flag for A using P or A's own first two. Preserve T-981 end-gate
timing history including A's continuous gap and threshold ratio.
The flag is thus a deterministic feature of known timing. Its
free reassignment is an intentionally impossible advantage.

## Bounds

Fit history H, history plus cue C and training median or prevalence
M. Ridge 10, training population scaling, free intercept, natural
logs, seconds. Clip probabilities to [0,1]. Use absolute error for
Delay and Isolate, Brier for all others. Count separate triples,
including shared calls. Each date is a separate test. No claim
of independent trials or sampling intervals.

For each row take H loss minus C loss for every allowed cue.
The largest possible mean gain at coverage k is the mean of
the k largest row maxima. Reverse both choices for the lower
bound. Repeat for M separately. This relaxes cross-row and
cross-question constraints, including classification eligibility.
Report full coverage and at least half the pool, rounded up.
The upper limit cannot increase with k, and the lower cannot
decrease. A strictly positive lower bound supports local robustness.
A nonpositive upper bound on either date rules out improvement
on both at that coverage. The actual eligible fraction is unknown.

| Task | Train | Dates | Slope | May 20 | May 23 |
|---|---:|---:|---:|---:|---:|
| Delay | 181 | 10 | 0.143187 | 17/17 | 19/19 |
| Isolate | 198 | 11 | -0.001840 | 17/17 | 19/19 |
| Switch | 198 | 11 | -0.002835 | 17/0 | 19/0 |
| Double | 13 | 6 | 0.011489 | 17/9 | 19/5 |
| Pulse | 99 | 12 | -0.000835 | 18/0 | 16/2 |
| Median | 72 | 11 | 0.096053 | 17/1 | 16/1 |
| Maximum | 72 | 11 | 0.019973 | 17/0 | 16/0 |

May entries give the pool size followed by distinct continuous
answers or positive binary events. Only 14 hand disagreements,
five isolated centres, 13 eligible minority cases and one
double pulse crossing in training. Slopes are per training
standard deviation. Below, best and worst are full-pool C losses.
Only the final two questions have measured cue values.

| Task | May | H | M | Best | Worst | Measured C |
|---|---:|---:|---:|---:|---:|---:|
| Delay | 20 | 0.735102 | 0.841909 | 0.657128 | 1.092649 | — |
| Delay | 23 | 0.675958 | 0.606938 | 0.486347 | 0.938368 | — |
| Isolate | 20 | 0.196852 | 0.127228 | 0.191305 | 0.202738 | — |
| Isolate | 23 | 0.074540 | 0.108004 | 0.067513 | 0.078332 | — |
| Switch | 20 | 0.000236 | 0.001250 | 0.000076 | 0.000558 | — |
| Switch | 23 | 0.000706 | 0.001250 | 0.000340 | 0.001279 | — |
| Double | 20 | 0.361140 | 0.253742 | 0.352085 | 0.376273 | — |
| Double | 23 | 0.199117 | 0.233261 | 0.189671 | 0.206621 | — |
| Pulse | 20 | 0.034366 | 0.004999 | 0.033578 | 0.034594 | — |
| Pulse | 23 | 0.081074 | 0.112323 | 0.080430 | 0.081677 | — |
| Median | 20 | 0.109733 | 0.058097 | 0.068953 | 0.181319 | 0.111579 |
| Median | 23 | 0.014887 | 0.060957 | 0.016176 | 0.103287 | 0.021743 |
| Maximum | 20 | 0.010812 | 0.001736 | 0.009414 | 0.014416 | 0.009733 |
| Maximum | 23 | 0.046273 | 0.001736 | 0.043479 | 0.053677 | 0.044562 |

Gains over H and M. Half gives the outer limits for every
coverage ≥ half. The final column is the largest k at which an
improvement over M is still possible, allowing arbitrary inputs.

| Task | May | Half H | Full H | Half M | Full M | Max k vs M |
|---|---:|---:|---:|---:|---:|---:|
| Delay | 20 | -0.500462 to 0.152390 | -0.357547 to 0.077974 | -0.416762 to 0.381262 | -0.250740 to 0.184781 | 17 |
| Delay | 23 | -0.465848 to 0.371121 | -0.262410 to 0.189611 | -0.534729 to 0.314096 | -0.331429 to 0.120591 | 19 |
| Isolate | 20 | -0.010770 to 0.010171 | -0.005886 to 0.005547 | -0.210129 to 0.075320 | -0.075511 to -0.064077 | 14 |
| Isolate | 23 | -0.007218 to 0.011708 | -0.003792 to 0.007028 | -0.054663 to 0.120578 | 0.029671 to 0.040491 | 19 |
| Switch | 20 | -0.000593 to 0.000304 | -0.000322 to 0.000161 | 0.000210 to 0.001250 | 0.000692 to 0.001174 | 17 |
| Switch | 23 | -0.001066 to 0.000696 | -0.000573 to 0.000366 | -0.001157 to 0.001250 | -0.000029 to 0.000910 | 19 |
| Double | 20 | -0.025433 to 0.013459 | -0.015133 to 0.009055 | -0.357349 to 0.132400 | -0.122531 to -0.098343 | 14 |
| Double | 23 | -0.012745 to 0.012458 | -0.007504 to 0.009446 | -0.077926 to 0.151229 | 0.026640 to 0.043589 | 19 |
| Pulse | 20 | -0.000444 to 0.001410 | -0.000228 to 0.000788 | -0.062762 to 0.003767 | -0.029595 to -0.028579 | 11 |
| Pulse | 23 | -0.001197 to 0.001158 | -0.000604 to 0.000643 | -0.041953 to 0.103596 | 0.030645 to 0.031892 | 16 |
| Median | 20 | -0.137006 to 0.081034 | -0.071587 to 0.040780 | -0.245210 to 0.056276 | -0.123222 to -0.010856 | 16 |
| Median | 23 | -0.136884 to 0.011384 | -0.088400 to -0.001289 | -0.151847 to 0.109205 | -0.042331 to 0.044781 | 16 |
| Maximum | 20 | -0.006807 to 0.002769 | -0.003604 to 0.001398 | -0.025494 to 0.001736 | -0.012680 to -0.007678 | 16 |
| Maximum | 23 | -0.014523 to 0.005589 | -0.007404 to 0.002795 | -0.104948 to 0.001736 | -0.051941 to -0.041742 | 14 |

At half coverage every interval against H spans zero. At full
coverage on May 23 even ideal Median assignments score .016176
against H .014887 and actual .021743. Dropping just one case
can restore the possibility of a gain. On May 20 five tasks cannot beat M at full coverage, even
with ideal inputs. They are Isolate, Double, Pulse, Median and Maximum. For Double the 3 to 2
split could make the true pool much smaller. There are no
three-click Switch events or positive Maximum events in May.

In sw143a_Coda_3 rows 6–8, Median is false and both assignments
cost more than H, .117662 and .343065 against .083158. In
sw143a_Coda_7 rows 28, 29 and 31, either Delay assignment loses
to H, .683406 and 1.219401 against .657736. In sw140b_Coda_25
rows 70–72 the scores 1.015302 and 1.551297 straddle H
1.027720.

## Post hoc sensitivity and independent inputs

Refit after omitting each training date in turn. The best possible
full-pool Median gain over H on May 23 ranges from −.005671 to
+.003609. The latter omits April 10, 2015. The fixed-fit
impossibility does not generalize across these fits. The best
possible May 20 gains over M stay negative in every refit for
Isolate (−.067982 to −.003668), Double (−.109711 to −.009608)
and Pulse (−.053678 to −.000661).

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
the May 20 range for Isolate is −.0840 to +.0306. Only the refit without
2 March lies above zero. With the joined codas cut apart too it is
−.0837 to +.0293, and for Pulse −.0537 to +.0021. Double stays negative
in every refit.

[Beguš S03](../../SOURCES.md#s03-galapagos-codas) is a separate
collection from Galápagos. Of 687 codas, 178 have five automatic
a/i labels and four positive gaps on 23 dates in 2023. There are
11 isolated centres. Switch counts from −2 to 2 occur 7, 26,
111, 29 and 5 times. Of 42 with a 3 to 2 split, 19 have adjacent
minority labels. The table lacks hand categories, ordered onset
times and role assignments. Never infer dialogue from row order.

As a stress test alone, impose these frequencies on each May
pool. Allocate counts by largest remainders, smaller cue values
first on ties. Include ineligible rows as a separate zero-weight
category for Double. Assign the counts to minimize and maximize
total gain, dividing by assigned eligible cases. Geography,
recording and role selection differ. This is a hypothetical
constraint, with no evidence that May has those frequencies.

| Task | May 20 eligible | Gain over H | May 23 eligible | Gain over H |
|---|---:|---:|---:|---:|
| Isolate | 17 | −.000662 to .000718 | 19 | −.000496 to .000739 |
| Switch | 17 | −.000117 to .000085 | 19 | −.000211 to .000116 |
| Double | 4 | −.025968 to .017368 | 4 | −.017349 to .012474 |

All three ranges still span zero. The seven sheets in
[Mevorach et al. S120](../../SOURCES.md#s120-dominica-pulse-intervals)
each list three estimators for a single arrival time. They
cannot substitute for three consecutive click measurements.
S04 has a single pulse interval field per coda.

Codex reused T-974 selection and T-981 timing checks. Augmented
least squares checks ridge predictions. A separate inclusion
recurrence checks every sorted bound. Count recursion checks
linear assignment in the Galápagos sensitivity. No independent
return outcome was recovered. Keep the seven empirical questions
open for fresh localized encounters with linked per-click pulse
and automatic labels, hand categories and variable responses.
