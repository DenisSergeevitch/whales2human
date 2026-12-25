# T-1271 - Three steady clicks can hide a disagreement on the fourth

**The warning missed 33 of 53 disagreements, versus 37.78 expected
for random checks within the same groups.** Checking 45 unsteady
openings caught 20 disagreements. Even a perfect choice of 45 calls
would miss at least eight. Keeping the number of checks fixed in
each group raises that minimum to 28 (at most 25 hits).

Giving each recording date equal weight, the hit rate was
**35.26% versus 30.75%**
for the same number of checks in similar calls. The gain of 4.51
percentage points missed the [planned](../../experiments/fourth-pulse-screen-plan.md)
10 points. It became **-0.50 points** without 31 March 2015. Retire
this particular screen. Steady opening pulses alone cannot certify agreement.

## A miss on both tags

In the [April example](../../discoveries/pulse-views.md), two tags
appear to have recorded the same series of clicks. Look at lines 3554
and 3648 of [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment),
counting the header as line 1. The interval between pulses **inside**
the first three clicks varies by only 0.0083 ms on one tag and 0.0667 ms
on the other. Neither exceeds the 0.09 ms warning threshold. Yet their
fourth readings differ by **1.4333 ms**. Five seconds later, lines
3555/3649 also pass and differ by exactly 0.10 ms, inside the rule.

On lines 2045/2330 the warning catches a 0.5583 ms discrepancy.
On 1335/1476 it fires for a 0.0917 ms opening spread but the fourth
readings differ by just 0.0083 ms. These checks say nothing about
which recorder picked the right pulse.

## What the reviewer knows

[Schulz et al.](../../SOURCES.md#s187d-aspect-of-coda-clicks) found
that recording angle matters for pulse structure. A stable but different
peak on each receiver could fool a test for early variability.
Freeze [#685's](ipi-clarity.md) spread rule for every three-click prefix
on each tag. Use only the first three positive finite IPI fields in
their original slots, excluding 65535 and abstaining if any is missing.
Warn above 0.09 ms. Count a hit if the **separate** fourth field differs
by more than 0.10 ms between tags. Five differences exactly at the
boundary count as agreements. No parameters were fitted.

Linking is retrospective. Use [#768's](../current/pulse-portability.md)
same-day timing comparison on complete calls of equal length with
at least four clicks. Every corresponding gap must agree within 2 ms.
Require a unique partner in both directions, no tied starts or further
candidate on another tag, and a separate clean link within 60 s on both
clocks with lag within 100 ms. The latter can come later. Neither
recorder's pulse values enter that match. Start from the side marked
nonfocal, using the alphabetically first tag if both are (109 of 247).
Credit and complete timing determine which warnings can be checked.
This estimates performance on linkable annotations only.

## Counts and comparison

Of 3,933 rows (22,365 marked clicks) on 23 tags over 14 dates, 864
warned, 2,988 passed and 81 lacked a complete prefix. For linkage
56 calls were too short and 14 longer ones lacked complete gaps.
Of 366 candidate links, 308 were reciprocal, one had a tied start,
and three lacked corroboration. The 304 links used 608 rows once
each. Linkage itself selected the sample. Before orienting pairs,
93/864 warned views linked (10.8%) against 514/2,988 passes (17.2%)
and one unrated view. The other 3,325 rows have no verified comparison.
Exclude 46
links marked focal on both sides, nine missing a credit (12 May 2016),
one missing the prefix (2637/2728) and one missing a fourth reading
after a pass (1333/1474). No outcome was imputed.

That leaves 247 linked calls (1,306 click positions counted once),
five tag pairs and 49 ordered tag/excerpt pairs on four dates. In
each of 57 groups keep the same ordered tags, both REC labels,
second credit and first-view opening median band (≤1.69, >1.69 to
2.72, >2.72 ms, adapting [#748](../current/audio-ipi.md)). For
`w` warnings and `d` disagreements in `n` calls, random review at
equal cost finds `w*d/n` on average. Even perfect review can find
only `min(w,d)`. Singletons stay fixed.

| Date | Links scored | Hits | False alarms | Misses | Both negative | Expected hits | Best possible | Warnings in mixed groups |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 36 | 5 | 4 | 10 | 17 | 4.910 | 7 | 3 |
| 2015-03-19 | 11 | 0 | 3 | 1 | 7 | 0 | 0 | 0 |
| 2015-03-31 | 164 | 12 | 13 | 20 | 119 | 7.115 | 14 | 14 |
| 2015-04-01 | 36 | 3 | 5 | 2 | 26 | 3.200 | 4 | 1 |
| Total | 247 | 20 | 25 | 33 | 169 | 15.224 | 25 | 18 |

Of 57 groups, 19 mixed warning states and 28 had a disagreement.
Only 11 mixed both warning states and outcomes, so only these could
change their hit count. They held 18 warnings on three dates, above
the minimum of ten on two dates.
The 45 warnings clear the minimum of 20 on three dates. Pooling them
gives 44.44% hits, with 25 of 45 checks on 31 March. The planned
score averages the four daily fractions (5/9, 0/3, 12/25, 3/8).
The maximum is 45.94% at these budgets. Omitting one date gives
gains from -0.50 to +6.85 points. This measures leverage, without
assuming independent calls or estimating a population interval.

| Planned sensitivity | Hits / checks | Scored | Equal-date hit rate | Comparison | Gain in points |
| --- | ---: | ---: | ---: | ---: | ---: |
| Earlier support on both clocks | 19/43 | 227 | 35.66% | 31.40% | +4.26 |
| Swap sides when both nonfocal | 24/60 | 248 | 40.62% | 39.67% | +0.95 |
| Before 2015-04-01 | 17/37 | 211 | 34.52% | 27.67% | +6.85 |

Swapping restores the missing prefix. **Post hoc**, both openings
passed in 178 pairs, yet 23 of those disagreed. As in
[#192](pulse-repeat.md), a stored value can lie beyond the stated
length. Line 2095 has a sixth IPI for five clicks. Omitting 2095/2380
removes one correct pass and leaves both primary percentages unchanged.

## Limits and check

The [dates](../../experiments/fourth-pulse-screen-plan.md#sample-and-dependence)
overlap earlier work, including the spent F04 dates. FORK and TBB
each recur as tag wearers across scored dates. A date may contain many
correlated calls. There is no independent replication. The sequence
assumes the numbered fields follow click order. Annotations can reflect
later information and the labels themselves may depend on pulse spacing.
Apparent links could include echoes, missing marks or mistaken partners.
No independent path, caller identity, hearing or response is established.

We tested one fixed warning threshold and one fixed endpoint.
A separate SQLite reconstruction using decimal gap comparisons,
integer pulse values and independent date parsing agreed on all 247
ordered line pairs, flags, bands and outcomes, all daily counts and
the three sensitivities. Masking everything except IPI1-3 after the
third mark preserved every opening decision. The [replay](../../experiments/README.md#fourth-pulse-screen)
uses only the public table. A stronger check needs new dates with
synchronized audio, independently located sources and blind pulse picks.

[#1271](https://github.com/DenisSergeevitch/whales2human/pull/1271) -
@Doma-Sapiens with ChatGPT Codex -
[Code](../../experiments/fourth_pulse_screen.py)
