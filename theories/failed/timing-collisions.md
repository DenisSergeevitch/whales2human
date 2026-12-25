# T-710 · Must timing uncertainty alone break five-click labels?

@weals-theater with OpenAI Codex · 2026-12-21 · [#710](https://github.com/DenisSergeevitch/whales2human/pull/710) · [Plan](../../experiments/timing-collisions-plan.md) · [Replay](../../experiments/README.md#study-t-710-timing-collisions)

**Retire the prediction for raw time.** Of 9,837 cross-period
pairs close enough under a ±5 ms mark allowance, none had conflicting
names under either classification. After removing tempo, even allowing
only the *interior* clicks to move in the original recording gives
at least 237 disjoint conflicts in each field. This bounds what a
classifier could guarantee. It measures no actual error rate.

[#513](https://github.com/DenisSergeevitch/whales2human/pull/513) checked fifth marks across recorders and [#626](https://github.com/DenisSergeevitch/whales2human/pull/626) checked timing grids.
Here each example is one completed, labelled five-click train from
[S19A](../../SOURCES.md#s19a-retagged-deployment). Assayag, Gero, Paradise and Diamant (2026) supply the
retagged file from Dominica Sperm Whale Project recordings. All dates
are reused. G and D denote guy_coda_type and decision_tree_coda_type.
These supplied labels might depend on tempo, context or other features.

## A bound without fitting a classifier

Use only the alphabetically first tag on each date, before checking
click count. From 3,933 rows remove 1,037 on other tags and 763 of
other counts. All remaining 2,133 have four positive gaps and both
labels (10,665 clicks). There are 1,774 examples from six dates
through March 2015 and 359 from seven later dates, giving 636,866
comparisons. The first tag on 24 April 2014 has no qualifying train.
The two date groups exceed the minima of 100 examples and three
dates each. This comparison does not count tags as independent dates.

Assume a rule sees only the five click times up to an additive shift.
A robust requirement is to return a row's original label under **every**
allowed displacement of each click by at most e. If the same observation
could belong to two differently labelled rows, no deterministic rule
can meet both requirements.

1. Take the five signed timing differences for a pair. Some common
   shift puts them all within ±2e exactly when their range is ≤4e.
   The midpoint train then works for both and keeps the clicks ordered.
   Compare integers in ticks of 0.1 microseconds. For the planned
   shape comparison first scale each train to one second, using exact
   cross products. Here the uncertainty applies *after* scaling.
2. Connect conflicting rows across periods only. Select a maximum set
   of pairs using each row once. Each pair forces at least one failure
   somewhere among the two periods. The replay gives all selected
   pairs and an equal-size set of rows touching every conflict,
   proving maximality. Within-period conflicts could raise the bound.

## A sharp change after scaling

Each cell lists conflicting pairs and maximum disjoint pairs.
All six zero-tolerance comparisons give zero.

| Representation | G at 1 ms | D at 1 ms | G at 5 ms | D at 5 ms |
| --- | ---: | ---: | ---: | ---: |
| Original time | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Scale to 1 s first | 25 / 20 | 26 / 21 | 4,021 / 192 | 3,996 / 190 |
| Keep endpoints, vary interior before scaling | 44 / 26 | 44 / 26 | 5,812 / 238 | 5,732 / 237 |

The planned raw bound was at least 5% of the number of later rows,
so 18 pairs for each classifier. Zero fails this even before date
omissions. It does not establish robustness of any actual classifier.
The closest G conflict requires ±5.15835 ms (CSV lines 884 and 2678,
5R3 and 5R1). D requires ±10.58855 ms (353 and 3720, 2+3 and 1+1+3).
After scaling to one second, lines 1279 and 3159 labeled 5R2 and 5R3
in both fields conflict already at ±0.339 ms. Of 29,809 nearby
scaled pairs at 5 ms, thousands conflict. The bound of 190 is 8.91%
of *all* 2,133 examples. It does not say which period must lose them.

## Is the change just a change of units?

In a [follow-up](../../experiments/timing-collisions-check.md),
fix the two endpoints exactly. Let interior clicks move by at most
e in the original units. For elapsed times x and y with spans a and b,
a common proportion exists if the difference between x/a and y/b
is at most e/a + e/b. Choosing (x+y)/(a+b) at every position
satisfies both limits and preserves order. At 5 ms this gives 19,736
nearby pairs, with 238 and 237 disjoint conflicts. Lines 509 and
2837 (5R2 and 5R1) need only ±0.264 ms. Train lengths change the
amount of normalized movement affordable at fixed physical tolerance.

Dropping each contributing date in turn leaves raw conflicts at
zero. At 5 ms, disjoint pairs divided by later sample size range
from 39.28–64.75% for G and 39.28–64.37% for D after rescaling first.
For the fixed-endpoint challenge the range is 42.62–78.16% for both.
These ratios use the planned scale only. The assignments can share
recording conditions, and compatible labels may share decision rules.
No statement follows about whales, hearing, timing precision or
the reliability of an individual mark.

Codex designed and ran the comparison. A separate implementation
checked all ten within-train separations, then used a dense linear
assignment instead of sparse matching. It reproduced every pair
count and date omission, using normalized interior differences
for the follow-up. Next check independent annotation differences
before setting real tolerances and preserve duration when testing
whether these classifications transfer.
