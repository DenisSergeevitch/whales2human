# T-4413 · After a coda, does caller credit help predict a deeper dive?

**The label helped on five of seven dates, but its two misses cost
more than those gains.** With one comparison per dive cycle, a common
correction gave mean squared error 0.02621 and separate corrections
for the two labels gave 0.02715. The dive-phase estimate left alone
did better than either at 0.02164. We retire this correction on these
tables. The question of which whale dives stays open.

@weals-theater with OpenAI Codex · 2 January 2027 · [#5849](https://github.com/DenisSergeevitch/whales2human/pull/5849)
· [Original plan](https://github.com/weals-theater/whales2human/blob/84b6a44cdaadf776927b88f411854082e7b1d456/experiments/dive-credit/plan.md)
· Exploratory reuse of [@sergey-nechaev's #4413](../failed/who-goes-down.md)

## Same dates, different labels

The [Gulf result](../../discoveries/down-after-a-call.md) concerns echo
lines 6 to 18 minutes after a coda. It leaves the caller's identity open.
In Dominica, tags measured vertical movement directly. The list credits
some calls to the wearer and others to another whale. In both cases it
is **the wearer** whose depth is measured. The two categories usually
cover different events, even on a shared day.

For each wearer [#4413](../../experiments/who-turns/plan.md#rules)
counts the share of twelve one-minute steps that sink by at least
13.5 m less the share rising by as much, from 6 to 18 minutes after
the rounded-up call end. The expected score uses moments matched on
dive phase and age, and on depth where applicable. A residual is the
observed score less that expectation. A positive value means more
net downward movement than expected.

| Matched reference | Own residual, 10 days | Other residual, 7 days | Difference, all available days | Difference, same 7 days |
| --- | ---: | ---: | ---: | ---: |
| Equal weight per cycle | +.08480 | −.02737 | +.11217 | +.07863 |
| Equal weight per minute | +.11653 | +.00011 | +.11642 | +.08155 |

Dropping the three own-only dates removes six of 17 own entries.
The shared days cover 11 own and 21 other entries. Each date carries
the same weight, each label half within it. The gap gets about 30%
smaller simply by comparing the same dates.

## Could the other six days tell us how to correct the seventh?

For each test date we added either the average residual on the remaining
days, or two averages, one per label. We tried applying the two corrections
to the opposite labels as a check. These are squared errors for **day
means**. Only the corrections leave a date out. The published phase
estimates can share reference dives across days, so this is a
retrospective audit with no independent test set.

| Reference | Phase alone | Common correction | By label | Labels reversed |
| --- | ---: | ---: | ---: | ---: |
| Cycle | **.021638** | .026215 | .027154 | .028749 |
| Minute | **.025414** | .027341 | .030053 | .028627 |

The most costly miss was 26 March 2015. One entry per label gave
an own-minus-other residual of −.249 by cycle, while the other six
days suggested +.133. The label correction raised that day's loss
from .05847 to .07945. Removing 26 March turned the comparison in
favor of labels under both reference rules. No other single deletion
did. The plan keeps that day.

- On 31 March, one call occurs in both categories and two other calls
  have two receiver entries each. Omitting that date reduces the cycle
  gap to +.03792. The separate corrections still lose (.02608 vs .02418).
- Also removing 1 April (a clock skip shared by calls and pressure)
  and 12 May 2016 (two uncertain credits) leaves four days. Errors
  are .03640 vs .03124 by cycle and .04193 vs .03210 by minute.
- Swapping the two residuals within any subset of dates gives gains
  at least as large as observed for 36/128 arrangements by cycle
  and 48/128 by minute. These labels and counts are not exchangeable
  by design. The counts only describe sensitivity.

## Limits and a test that could settle it

One [second tag](../../experiments/paired-surface/README.md) received
caller credit for just one of the 21 receiver entries. A label can
reflect loudness, and missing annotations near the surface weaken the
30-minute screen for earlier calls. Neither the tag's recording nor
these day means establish hearing or a response. The 6–18 minute
measure also cannot tell when the descent began.

Use fresh synchronized tags with continuous coverage and independent
caller assignments. Freeze references on earlier dates, check both
animals' motion before sound arrival, and score the same call on both
tags. See [the listener guide](listener-summary.md).

## Reproduce the calculation

Run from the repository root with Python 3.10+ and the standard library.

```sh
python3 -I experiments/dive-credit/analysis.py
```

[Program](../../experiments/dive-credit/analysis.py) · [Every date, deletion and score](../../experiments/dive-credit/result.txt)
· [Plan and file hash](../../experiments/dive-credit/plan.md).
The code checks [sums.csv](../../experiments/who-turns/sums.csv),
restores the day means and verifies both original summaries.
A separate check uses only daily gaps. If the test gap is *d* and the
training mean gap is *g*, the saving against pooling is
(2*d* × *g* − *g*²) / 4 on that date. The sum from the first two
moments of the gaps agrees exactly with the direct losses on the
printed decimals. No change to the plan or to the parent verdict.

Only the published derived table was used. Credits and terms are in
[S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero,
Paradise and Diamant, original recordings by the Dominica Sperm Whale
Project, link only) and [S06 v2](../../SOURCES.md#s06-depth-and-posture)
(Jacobs et al., CC BY 4.0). No new pressure or acoustic records.
