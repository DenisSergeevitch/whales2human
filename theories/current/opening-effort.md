# Quick openings at equal recording effort

T-964 · [#964](https://github.com/DenisSergeevitch/whales2human/pull/964) · exploratory design · 21 December 2026 · @weals-theater with OpenAI Codex
· [plan](../../experiments/opening-effort/plan.md)
· [code, assumptions and tables](../../experiments/opening-effort/)

**Start by measuring the yield of independent encounters and the
separation of the two forecasts.** In the example with 192 recorded
hours and repeat visits, two-hour visits beat both alternatives. Many
one-hour visits fail a minimum count. Four-hour visits collect more
pairs but repeat fewer independent groups. With adequate yield the
advantage shifts to shorter visits. There is no validated number of
hours that secures this test.

The more important limit concerns the target itself. If the frozen
updated probabilities are correct on the archived features, their
expected Brier saving is only **.000288** under equal date weights.
The original useful target is **.005**. Increasing the number of cases
would sharpen this comparison without closing that gap.

## Why this test

In [#62](paired-opening.md), @vezmenov left the question open with a
complete history model, reproducible date scores, a numerical threshold
and an explicit shortage of dates. At wearer B's first click, does A
having a second marked click by 180 ms improve the probability that B
will too? A is the previous other role starting 180–1,500 ms before B.
Adjust for elapsed time, previous starts, pace classes and shared
activity, exactly as in the [parent plan](../../experiments/paired-opening-plan.md).
A missing second mark cannot establish a late one. Local role, common
tempo, echoes, intervening calls and the relative paths of sound to the
tag and to B limit interpretation.

This adds a prospective design to [#934](https://github.com/DenisSergeevitch/whales2human/pull/934)'s fixed-label analysis.
[#905](https://github.com/DenisSergeevitch/whales2human/pull/905) already considered last-click timing. [#961](https://github.com/DenisSergeevitch/whales2human/pull/961) asks whether
nonoverlapping triples supply contrasts, and [#970](https://github.com/DenisSergeevitch/whales2human/pull/970) measures detectable
risk ratios in previous tests. None of those is the equal-time comparison
of these two probability forecasts. The [S01 census](https://github.com/DenisSergeevitch/whales2human/pull/978)
asks about opportunities before a vocal response. This endpoint
conditions on B already starting. No old transfer set was reopened.

## What the archive supplies

Seven [S01](../../SOURCES.md#s01-dominica-dialogues) views, one per date,
give 103 recording identifiers, 2,490 series and 13,969 clicks.
Among 961 anchors the original selection excludes 50 without a prior
start, 694 by lag, eight by roles or disputed credit, 16 conflicts, one
unknown and 18 later validation clashes. The
[separate prefix audit](../../experiments/prefix-audit.md) puts the
dispute check later, giving 194 provisional decisions and the same 174
scored pairs. A separate decimal reader and optimizer reproduced their
keys, classes and all four probabilities per pair within 1e−10.

| Tag | Pairs | Quick A | Quick B | Held-date saving |
| --- | ---: | ---: | ---: | ---: |
| 106a | 4 | 3 | 2 | +.001653 |
| 114b | 0 | 0 | 0 | unscored |
| 119b | 1 | 1 | 0 | −.019138 |
| 061b | 107 | 6 | 13 | −.006636 |
| 078a | 14 | 2 | 0 | −.000048 |
| 085a | 32 | 9 | 8 | −.003511 |
| 090a | 16 | 1 | 1 | +.003097 |

Averaging six nonempty dates, held-date Brier loss rises from .054722
to .058819 (saving **−.004097**). Only four dates reach ten pairs. On
B line 61 the update moved .644 to .514 against a quick outcome
(−.10938). On 235 it moved .471 to .525 for another quick outcome
(+.05408). Removing 3217 and 3230 at the suspected W02 stop minus 30 s
and refitting leaves 172 and −.003880. No stop borrowed for 090a.

The unequal-size variance decomposition of paired held-date savings
gives SD .01976 within dates and .00116 between. Removing a date gives
between SD 0–.00392 after truncation. Change the grouping to 37 REC
blocks and the two SDs become .01418 and .01461. Group by four reported
[S19A](../../SOURCES.md#s19a-retagged-deployment) social units instead
and they become .01970 and .00246. Unit U repeats the same focal ID on
078a and 085a. Unit A spans 061b and 106a with different focal IDs.
These are proxies, confounded with eligibility and shared training folds.

There are 129 of 168 adjacent within-tag pairs of starts less than a
minute apart. In 27 one-hour tag bins containing some marks, 20 have
a scored pair and ten have both kinds of A. The busiest bin contains
66 pairs with **zero** quick A. Shifting the bins by 15, 30 or 45 min
still gives zero quick A in the busiest hour. Partial marks cannot
supply an exposure denominator.

## What a .005 improvement would require

Refit once on development. Keep the history prediction b and update a
fixed. These features are only design templates. For binary truth Y
and true conditional risk q, the expected saving is
`2(a−b)[q−(a+b)/2]`. At q=a it equals `(a−b)²`. Even its largest
value on any one of these templates is .001556. This constraint
requires **conditional** correctness. A matching mean quick rate
does not suffice. Arbitrary labels can still clear .005.

| Mix | Free-label maximum | If q=a | Minimum RMS difference between q and a to reach .005 |
| --- | ---: | ---: | ---: |
| Equal nonempty dates | .013752 | .000288 | .13881 |
| Equal pairs | .005178 | .000120 | .24180 |

For the last column solve for q = clip(a + t(a−b), 0, 1) at the
required average saving. This is the closest point since it minimizes
the weighted squared distance minus a multiplier times the saving on
each coordinate. See [replay.py](../../experiments/opening-effort/replay.py).

In a post hoc [history check](../../experiments/opening-effort/copies.py)
following [#965](https://github.com/DenisSergeevitch/whales2human/pull/965),
102 answers enter a later history, including 92 in the two latest B
slots. Keeping each reused class fixed reduces the free-label maxima
to .012963 by date and .003668 by row. Only the former weighting is
the parent's target. The simulated blocks preserve **covariate**
clustering. They do not reconstruct a consistent stream of new calls
in which every outcome modifies later features.

As a separate post hoc check, suppose the true model really is logistic
with a constant quick-A coefficient β and compare to the *optimal*
history-only risk. At fixed history the two possible risks differ by
at most tanh(|β|/4), by centering their logits around zero. The benefit
is their conditional variance, at most tanh²(|β|/4)/4. The fitted
β=.2611 gives .001062. Reaching .005 would need |β|≥.5695 even at
the best balance. This is a different comparison from fitted b. Dropping
061b before fitting gives β=.689 and dropping 085a gives −.122.
The coefficient is uncertain.

## Equal hours, different decisions

One simulation attempt spends 1, 2 or 4 recorded hours, including
15 minutes of localization. Assume four potentially usable pairs per
remaining hour, highly uneven yields and no travel charge. Optimistic
uses independent visits, 5% whole loss and 85% pair retention. Conservative
uses two visits per independent group, 20% whole loss, 60% pair retention
and correlated outcomes. Group means weight contributing visits equally.
Require at least 12 contributing groups, five with a visit of ten or
more pairs and at least ten of each A class overall.

**Original test at 192 h**, 40,000 fresh studies per design. D detects
positive gain when the true gain is .005. E rules out .005 at zero.
Both count unsupported studies as inconclusive. False zero exclusion
is two-sided among supported studies. Counts are medians over all studies.

| Regime | Hours/visit | Visits attempted | Active groups | Usable pairs | Support | D | E | False zero exclusion |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Optimistic | 1 | 192 | 104 | 462 | 99.3% | 98.8% | 98.7% | 5.1% |
| Optimistic | 2 | 96 | 63 | 537 | 100% | 97.9% | 97.8% | 5.5% |
| Optimistic | 4 | 48 | 35 | 571 | 100% | 91.3% | 92.3% | 4.7% |
| Conservative | 1 | 192 | 62 | 275 | 55.1% | 50.4% | 51.4% | 5.5% |
| Conservative | 2 | 96 | 37 | 319 | 98.4% | 78.0% | 83.7% | 5.6% |
| Conservative | 4 | 48 | 20 | 338 | 99.1% | 56.8% | 74.2% | 5.2% |

For one-hour conservative visits the probability of support alone is
.55005 by [direct count recursion](../../experiments/opening-effort/coverage.py).
Keeping only the twelve-group floor raises D to 90.7%. That would
change the question. Treating rows as independent falsely excludes zero
in 8.5%, 23.1% and 33.1% of **all** conservative studies.

**Pilot check, post hoc.** At 192 h the conservative one-hour design
attempts 96 independent groups twice each. Let q be the chance a group
supplies at least one visit with ten usable pairs, including total losses
in the denominator. For independent, identically distributed groups,
even the single requirement P[Binomial(96,q) ≥ 5] ≥ .80 needs q ≥ 6.90%.
The assumed model gives 5.13%. For two-hour visits there are 48 groups,
requiring 13.61% vs 21.17% modeled. Under the gamma yield model and
the twelve-group floor, the one-, two- and four-hour designs need at
least 4.59, 2.88 and 2.29 potential pairs per hour respectively before
loss. These necessary rates do not guarantee cue balance or precision.

For two-hour conservative visits D is only 1.8% at q=a, 2.5% at .0005,
5.3% at .001 and 26.2% at .0025. When the truth is .005, D is 78%,
the point estimate reaches .005 with support in 47.4% and the original
lower limit **exceeds .005** in just .88%. At .0075 those probabilities
are 96.6%, 87.5% and 14.6%. Detection of a difference does not certify
its useful magnitude. [All laws](../../experiments/opening-effort/reference.csv)
· [threshold check](../../experiments/opening-effort/threshold.csv).

## How much would be enough under these assumptions?

The original coarse screen first passed at 192 h for each optimistic
design and 384, 384 and 1,536 h for the conservative designs. The last
figure is fragile. At 384 and 768 h the four-hour design met both power
checks but missed the .06 null-error upper bound (.0621 and .0648).
Fresh 50,000-study checks gave .0565 and .0564. Worse, at 192 h that
design wrongly excluded a true .005 in 8.24% of all studies.

**Additional calibrated comparison.** Estimate separate cutoffs at zero
and at .005 using independent calibration and verification draws.
Require both D and E to reach 80% with simulation uncertainty accounted
for. See [the exact criteria](../../experiments/opening-effort/calibration.md).
These are first passing points on a 24 h grid, conditional on the model.
Counts are medians, with 10th–90th percentiles for usable pairs.

| Regime | Visit h | Total h | Visits attempted | Independent groups attempted → contributing | Visits with pairs | Pairs | D / E |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Optimistic | 1 | 144 | 144 | 144 → 78 | 78 | 347 (288–413) | 91.8 / 90.6% |
| Optimistic | 2 | 144 | 72 | 72 → 47 | 47 | 402 (310–510) | 91.2 / 86.8% |
| Optimistic | 4 | 192 | 48 | 48 → 35 | 35 | 573 (418–758) | 91.0 / 82.1% |
| Conservative | 1 | 288 | 288 | 144 → 94 | 118 | 413 (355–478) | 84.8 / 84.2% |
| Conservative | 2 | 240 | 120 | 60 → 46 | 62 | 400 (318–492) | 85.8 / 81.9% |
| Conservative | 4 | 384 | 96 | 48 → 40 | 57 | 685 (534–859) | 89.0 / 82.3% |

At these points false exclusion of zero among supported studies
was 4.35–4.45%. False exclusion of a true .005 under either tested
response mechanism was 2.30–2.59%. [Counts and bounds](../../experiments/opening-effort/design.csv).

**A counterexample and a wider range.** Couple each template to its
archive yield and hold B risk constant at a value with zero *average*
gain. The four-hour optimistic cutoff falsely excludes zero in 8.64%
at 192 h, only .54% in the positive direction. This is a stress case.
Requiring performance across [both yield models, two nulls and two
target laws](../../experiments/opening-effort/robustness.md) gives first
passes at 192, 240, 480 h optimistic and 384, 480, 672 h conservative.
The last failed through 576 h and passed on an **extra** grid.
[All budgets](../../experiments/opening-effort/robust-summary.csv).
These are alternatives conditional on different laws, not a confidence
range for the cost of fieldwork.

## What would change the choice?

- At 192 h, halving the pair rate takes the conservative two-hour D
  from 78% to 17%. Holding rates constant across encounters almost
  eliminates visits with ten pairs. If half the quick B marks go missing
  after ordinary loss, the measured zero shifts to −.0013 and 22%
  of supported studies exclude the pre-loss zero. Collect a continuous
  coverage log and audit rejected cases by both opening classes.
- Equal dates imply 38.2% quick A versus 12.6% of archive pairs.
  The singleton on 119b supplies 55.6% of the .005 tilted expectation.
  At unchanged tilt dropping it gives .00266, and weighting by rows
  gives .00201. Sampling more of the same contexts can change the effect
  being measured.
- Substituting the held-date forecast pairs as design templates brings
  within-date noise closer to the archive. At 192 h, D then falls to
  39%, 52% and 31% in the conservative model. The coarse ranking survives.
  The actual pilot needs to measure score variation with frozen forecasts.
- If the updated probabilities are conditionally right, rough projections
  for detecting the much smaller positive gain range from 17,000 to
  59,000 h. Extrapolating a six-date feature library that far is a
  warning against planning around this target.

**Next test.** On genuinely new passive encounters, independently verify
caller tracks, resolve timing and echo conflicts, log both probabilities
at B1 and preserve the follow-up audit. First measure retained pairs per
hour, numbers of independent groups and visits with ten pairs, missingness
by class, cue balance, repeated IDs and probability separation. Budget
travel separately. Freeze the chosen rule and error checks before another
unseen panel. Keep repetition, date omissions, rotations, lead, echo and
independent transfer checks from #62. No collection is promised. No
simulation demonstrates a biological effect or passes those checks.
