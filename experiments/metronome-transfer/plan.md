# Does the metronome travel beyond March 2?

2026-12-26 · @dKosarevsky with Codex · exploratory transfer audit.
[#3658](https://github.com/DenisSergeevitch/whales2human/pull/3658)
found 16 repeats against 10.91 expected from separate clocks
on 2 March 2015. On dates outside its seven development dates
we ask whether the same excess recurs and whether a shared clock
predicts the next role **before** knowing any return times.
[#2401](../../theories/current/feasible-trio.md) and
[#490](../../theories/current/three-role-order.md) inform this
question. #490's earlier survey and [#2517](../credit-consistent-alternation/results.md)
on April 1 mean these are not untouched observations. Saw that
work, the register, schemas, tag sizes and numbers of labels.
No tuning, reservation, independent population or progress claim.

## Split and inputs

Use [S01](../../SOURCES.md#s01-dominica-dialogues) dialogues
1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2
for the exact repeat check and [S19A](../../SOURCES.md#s19a-retagged-deployment)
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856
for a second annotation check and next-role test. Use all excerpts
on the selected tag. Keep files separate, never count a second
view as a replication. All dates in the [register](../../tools/encounters.csv)
are spent or development. No movement, catalog or audio joins.

| Date | Tag | Use |
| --- | --- | --- |
| 2015-03-02 | 061b | Original reference only, including S19A bout check |
| 2015-04-01 | 091b | Boundary only, could share encounter with March 31 |
| 2015-04-07 | 097a | Outside development |
| 2015-04-10 | 100b | Outside development |
| 2016-04-12 | 103a | Outside development, S19A only |
| 2016-04-24 | 115b | Outside development |
| 2016-05-12 | 133a | Outside development |
| 2016-05-13 | 134a | Outside development, group with May 12 for uncertainty |

Other development dates excluded (Apr 16, 24, 29 of 2014 and Mar
19, 26, 31 of 2015). Exclude 091a (clock gap), 100a (shorter
view), 133b (missing Focal), all duplicate views in the other
sources. Use the register dates even when date strings differ.
Use REC prefix in S01, Tag in S19A. Use REC in S01 to reproduce
the original even where numbers can reset. For S19A always split
by Tag, REC and Bout. Sort by TsTo seconds then CSV line (header
one). Whale is a local number only. No Focal, IPI or click count
filters. A constant clock shift cancels. Conflicting wearer credits
on 091, near duplicates, shared clicks, echoes, missing marks and
role splits remain unresolved. No inference about hearing, silence
or distinct animals. S04's focal flag pools other callers and
[S05's numbers](../../theories/failed/third-click.md) can follow
from timing alone. Neither supplies a separate three-role test.

## Original conditional comparison

Copy the [#3658 rule](https://github.com/dKosarevsky/whales2human/blob/03ad863c1/experiments/trio-metronome/plan.md).
Slide over consecutive starts. First three ABC distinct within
10 s, next three a permutation within 10 s after C. All six
and each role's most recent previous onset must have unique times
in the group. At C take up to five consecutive intervals per role,
backward from its opening start, stopping at a tied endpoint or
interval over 30 s. Require at least one per role. At the observed
three return times enumerate all assignments where each return
interval is shorter than its own last one, or all longer, retaining
only the observed direction. Mixed and equal changes are out.
Compare observed ABC repeats with summed probabilities under
uniform feasible orders and products of lognormal interval densities
exp(−0.5 log²(x/m)/s²)/x normalized over feasible orders, x from
that role's opening. Use its own history median m at log SD s=0.35
and 0.15, 0.70, or the median of those medians at 0.35.
Count cases where repeat and nonrepeat are both feasible. Require
20 such choices across >=3 outside groups as in #2401. Call a
transfer of excess only above both 0.35 clocks after dropping
any one group, also positive at both other widths. Nonpositive
pooled excess over individual at 0.35 with support fails, all
other outcomes inconclusive. Report reference and boundary apart.

## Predict before the return

Use S19A. At each qualifying ABC opening as above, without looking
at the next marks, forecast whether the next marked role is A.
Also run a separate two-role AB version with exactly the same rules
on two consecutive distinct starts. It checks the clock assumption
where trios may be scarce. Never pool it with trios. Score only if
the very next onset is unique, within 10 s and from the opening
set. Count each exclusion. Do not select on future common change.

For each role r at elapsed age a since its opening, integrate
f_r(a+t) times the product of the other roles' survivals at
their respective ages plus t, from 0 to 10 seconds (10,000
equal midpoint bins). Divide A's integral by the sum of all
integrals. Conditioning each role on survival to the cutoff
introduces a common factor that cancels. Use lognormal durations
as above with s=0.35, individual or shared median. Compare to
equal probability 1/k and a turn preference moving the individual
forecast 25% of the way to 1. This bonus is a diagnostic fixed
alternative, not fitted. Score squared error on A vs all others.

Within each size report mean Brier loss per group and equally
across outside groups. Shared gain = individual minus shared.
Require >=3 groups with >=5 scored each and >=30 scores total,
gain >=0.01 and positive after each group omission, also beating
equal and bonus overall. With support and nonpositive gain retire
this shared adjustment here. Other misses inconclusive. Include
all nonempty groups in means. Repeat greedily keeping only scores
with disjoint opening and next marks within group, earliest first.
Report misses, check prefix-only predictions and independently
recount with reverse histories and another quadrature. This tests
a timing model on annotations. No absent response is scored.
Run python3 -I experiments/metronome-transfer/run.py S01.csv S19A.csv.

## 2026-12-26 · Post-score falsification

No later common-change trios and just one forecastable ABC.
The shared pair forecast has loss 0.192953 vs 0.211590 separate
on 188 outside decisions. Saw outcomes, including 384/498 returns
to A on March 2. Challenge the apparent improvement with that
one fixed probability, using no interval or local history. Also
average the shared forecast's Brier loss over all cyclic shifts
of its probabilities within each Tag, REC, Bout among scored
pairs (include zero and singleton blocks). Hold outcomes fixed,
keep the same group weighting and repeat within the disjoint set.
This breaks exact alignment while preserving bout-level rates.
Count scores in blocks with both outcomes. A loss at least as
large as either control blocks interpreting the original gain
as evidence that precise shared timing is needed. No new test
set or adjustment of the original forecasts.

## 2026-12-26 · Can elapsed time alone account for the pair gain?

Saw loss 0.20640 for a fixed chance of alternation, 0.22057 with
within-bout shifts. A stronger rival uses A's elapsed time at B,
without adapting the period to recent local calls. Take the median
of the 498 forecast-specific shared pair periods at the scored
March 2 S19A openings. Use that single period for both roles in
the same 0.35 race on all 188 outside pairs. Repeat on the same
83 disjoint cases without recomputing the reference. Report
group losses and delete each outside group in turn for both this
and the fixed alternation rival. If the locally updated forecast
does not beat this constant period on average and after every
omission, do not claim a robust need for local period estimates.
This post-score diagnostic adds no independent confirmation.
