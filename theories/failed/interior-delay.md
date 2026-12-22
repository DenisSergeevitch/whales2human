# T-713 · Interpolating delay saved 3.76% on hidden clicks, short of 10%

[#713](https://github.com/DenisSergeevitch/whales2human/pull/713) · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Original plan](../../experiments/interior-delay-plan.md) · [Code](../../experiments/interior_delay.py) · [Replay](../../experiments/README.md#interior-delay)

**Elapsed-time interpolation helped on all five dates. It missed the
planned improvement by more than six percentage points.** Selecting
matches on the very gaps being estimated would change that decision.

## A missing middle

Use [S19A](../../SOURCES.md#s19a-retagged-deployment). Unlike #513's
fifth arrival, this reconstructs all interior marks on recorder B after
both ends are available. A is alphabetically first. Neither receiver
identifies the caller, direct path or listener. A smooth change in
arrival differences could reflect motion, but uncertain endpoints
introduce a spurious slope. No model training or behavior prediction.

Of 3,933 rows on 23 tags across 14 dates, 3,919 have complete positive
gaps, 3,863 also have ≥4 clicks. Across ten same-date tag pairs,
1,906 row pairs match count and total span within 2 ms. For each, remove
both query rows before checking reciprocal uniqueness of reference links
(equal counts ≥4 and gaps within 2 ms each). Use the latest A reference
onset within 60 s whose train ended before the target on each recorder.
There are 1,178 pairs with such context, no reference ties. Of these 340
are within 50 ms of the predicted B onset and all are unique both ways.
Shifting predictions by ±1 through ±5 s gives seven such matches across
ten searches (one at −5 s, three each at ±4 s). These decoys do not
estimate the contamination rate at the true alignment.

Let L and R be B minus A times at first and last clicks. Reconstruct an
interior B mark by adding L + p(R−L) to its A time. Use p = 0.5 for a
rigid shift, elapsed fraction of A for the test, fractional click rank
or one minus elapsed fraction for controls. Average absolute errors
over interior clicks within each pair, then pairs within date, then
dates equally. No B interior position enters the estimate. Eligibility
does require a complete row and a known end derived from its summed
gaps. Pair labels are retrospective.

| Date | Pairs | Interiors | Rigid ms | Elapsed ms | Rank ms | Reversed ms |
|---|---:|---:|---:|---:|---:|---:|
| 2014-04-29 | 72 | 221 | .30424 | .28952 | .29274 | .32234 |
| 2015-03-19 | 12 | 45 | .83464 | .81270 | .81753 | .87685 |
| 2015-03-31 | 189 | 646 | .38139 | .36906 | .37120 | .39757 |
| 2015-04-01 | 60 | 182 | .17102 | .16252 | .16381 | .18384 |
| 2016-05-12 | 7 | 21 | .06620 | .05754 | .05935 | .08063 |
| Equal dates | 340 | 1,115 | .35150 | .33827 | .34093 | .37225 |

Elapsed beat rigid on 248 pairs, tied five and lost 87. Median pair MAE
fell from .06395 to .04324 ms. Savings after dropping any date range
from .01105 to .01441 ms. Absolute accuracy varies much more than this:
lines 1368/1483 give 4.84953 vs 4.79787 ms and lines 2031/2316
8.11502 vs 8.13233 ms. The links could pair different marks or paths.
One date supplies 189 pairs and another just seven.

## Why the eligibility rule matters

| Screen | Pairs | Rigid ms | Elapsed ms |
|---|---:|---:|---:|
| Endpoint tolerance 1 ms | 331 | .31753 | .30769 |
| Endpoint tolerance 4 ms | 362 | .41352 | .39764 |
| Swap A and B | 340 | .35150 | .33837 |
| At least six clicks | 25 | .34159 | .32406 |
| Cap loss per mark at 1 ms | 340 | .14668 | .13165 |
| Also require gap differences ≤2 ms | 304 | .09963 | .08692 |

With interior selection, the apparent improvement reaches 12.76% and
capping loss also takes the relative gain past 10%. Neither replaces
the planned uncapped score. A separate decimal recount using duration
ratios directly to rescale A offsets returned the same 340 pairs by
date and .3514994/.3382693 ms means. No thresholds changed. Test new
pairs with independent path labels before relying on this small gain.

## Scope and credit

[S19A](../../SOURCES.md#s19a-retagged-deployment), retagged table by Assayag, Gero, Paradise and Diamant (2026),
Dominica Sperm Whale Project field observations. Use the pinned version
in the replay. The repository lists Apache 2.0, separate data terms
unclear. No source table redistributed. Dates are reused. Multiple views
do not supply independent encounters. Codex planned the test, implemented
it, recomputed the main result separately and wrote this report.

Related work · [#513](https://github.com/DenisSergeevitch/whales2human/pull/513) · [#627](https://github.com/DenisSergeevitch/whales2human/pull/627) · [#638](https://github.com/DenisSergeevitch/whales2human/pull/638) · [#658](https://github.com/DenisSergeevitch/whales2human/pull/658)
