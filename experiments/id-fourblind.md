# The later 4D catalogue cannot compare 5130 against 5722 symmetrically

[Plan](id-fourblind-plan.md) · [calls](id-fourblind-calls.csv) · [support by type](id-fourblind-summary.csv) · [dates](id-fourblind-counts.txt)

**No 5130 test cases outside 2005.** S01 has 28 rows for 5130,
including ten 4D, all in 2005. The 5722 history starts with 44 4D
rows in 2005. Later 4D returns are exclusively 5722, with 125 calls on
eight dates. There's no two-sided held-date discrimination estimate.
A rule that always picked the historical frequency leader would get
every one of those returns right.

The nearest rhythm template passed the fixed half-separation radius
on 28/125 returns. It gave 16 correct names, ten assignments to 5130
and two to 5561. Duration gave 16/32. The prior frequency control got
28/28 and 32/32 on those same issued subsets. On March 3, 2010,
5561 had earlier records in F but no earlier labelled 4D. Shape
misassigned three of its eleven calls to 5722, while duration refused
all eleven. These eleven share one caller and date. Two other units
each had one type arrival with an empty roster. No 4D query tested a
catalogue newcomer with competing names. No audio or #1011 assignments
were used.

## Open chronological challenge across types

Use the [#1201 historical S01 screen](id-verification.md) from Sharma
et al. and DSWP. Of 1,508 retained rows, 1,194 followed 2005. Exclude
174 without any past same-unit, same-type, same-count ID and 205
with only one. Every decision used only prior dates. Unlike [#1200](name-or-abstain.md),
one prior event suffices for enrollment and only one cue determines
each decision. No same-day grouping or query order enters the rule.

| Rule | Return hits / issued out of 721 | Incorrect offers on 61 new-type calls | Incorrect offers on 33 first ID calls | Overall precision |
|---|---:|---:|---:|---:|
| Gap shares |115/161|27|6|115/194|
| Duration |136/304|34|3|136/341|

Neither passed precision, recall or the new-type error requirement.
Of 161 shape issues on returns, frequency alone issued on 160 and
got 86 correct. For duration the control issued on 298 and got 139
correct. A frequency tie abstains. The 33 first-ID calls came from
four catalogue labels across four dates. The 61 new-type calls came
from six labels across eight dates, spanning 15 combinations of label,
date and type. Shape misassigned at least one call in seven combinations.
Of the 27 errors, 12 came from 5727's 19 calls of type 5R2 on February
12, 2010. Earlier records include otherwise ineligible rows for
determining whether a label appeared before. These are first labelled
records in the unit, with no inference about arrival, learning or
independently verified sources.

## Replay

Use the pinned [S01 catalogue](../SOURCES.md#s01-dominica-dialogues) and
the included #1201 loader. Python standard library only.

```sh
python3 -IB experiments/id_fourblind.py ../inputs/S01/DominicaCodas.csv > experiments/id-fourblind-counts.txt
```

## Sensitivity to the mix of returning labels

On the 161 returns selected by rhythm, the [balanced comparison](id-fourbalance.md)
shows that removing ID 5979 changes 115 versus 86 hits to 82 versus 86
for rhythm versus frequency. Giving each date equal weight and then
each label within the date gives 59.78% versus 59.70%. The aggregate
advantage depends on who appears and how dates are weighted.

[Relative pace on other types](id-crosspace.md) flagged 13 of the 27
false assignments to type newcomers. It also withheld 14 correct
returns and six incorrect return choices. All 13 intercepted
errors came from two dates, with the correct alternative suggested
only five times. None of the six first-ID errors was prevented.

[Same-peer pace comparison](id-pacerevisit.md) found seven ID pairs
that shared a coda type on one date and another type on a later date.
The same label had the shorter mean duration in two pairs. Four pairs
relied on at least one single-call mean. The data are too sparse to
claim a reversal.
