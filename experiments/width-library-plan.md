# How wide should the fourth-gap forecast be on another archive?

@weals-theater with OpenAI Codex · exploratory selection from 50 screens

The first prediction was frozen locally with 49 others before scoring
(batch revision `66e8811978187b795dcfae9fd6b4e7a377f16624`). This public
plan follows selection. **The initial result is known.** The historical
library of 7,766 rows on 98 dates gave an 80% interval score of **0.307223**
on 980 wearer codas on ten later dates, against 0.339705 with a common
width and 0.338613 with shuffled widths. Coverage was **80.04%**.
All scores average dates equally. These reused dates cannot confirm the rule.

## Original comparison

At click 4 predict the log interval in seconds to click 5, conditional on
five recorded marks. We expect similar opening rhythms to have similar
uncertainty. This is one recorded sequence. There is no recipient inference.
[#664](https://github.com/DenisSergeevitch/whales2human/pull/664) changes
the uncertainty of a next-role timing prediction. [#719](https://github.com/DenisSergeevitch/whales2human/pull/719)
scales timing across calls and [#724](https://github.com/DenisSergeevitch/whales2human/pull/724)
compares labels. Our target is the width around a fixed timing prediction.

Use [S01 DominicaCodas](../SOURCES.md#s01-dominica-dialogues) 2005–12
for the library and [S19A](../SOURCES.md#s19a-retagged-deployment)
2014–16 for evaluation. Require at least five clicks, first four intervals
≥10 ms. Use one test tag per date (106a 114a 119a 061b 078a 085a 090a
091a 097a 100a 103a 115b), Focal 1 and Whale 1, count ≤41 with all
intervals ≥10 ms. Remove rival wearer credits that day with equal count
and every gap within 2 ms. Retrospective quality selection can condition
on later clicks. No future gap, final count, role or category enters the fit.

Take 24 Euclidean neighbors in the log first three gaps. Center on their
median log fourth gap. Use a symmetric interval with **full width** equal
to their 90th minus 10th percentile, linear interpolation. The fixed control
has half-width equal to the 80th percentile of historical absolute errors
from leaving each historical date out. Average over all within-test-date
permutations of local widths as a second control. Score width plus ten
times the distance outside it, zero distance inside. Require lower score
than both controls and coverage between 70 and 90 percent.

## Further challenge specified before those calculations

Ordinary tempo or a single neighborhood size may explain the gain.
Keep the same 24-neighbor center in every comparison. Change only width.

1. Compare 12 and 48 neighbors using the same log-gap distance.
2. For a tempo-only width use 24 closest historical rows by absolute
   difference of log opening span (sum of first three intervals).
3. Report all three scores and coverages, per-date differences, omission
   ranges and paired 95% intervals over 10,000 date draws with predictions
   held fixed (seed 3351). Break distance ties by source row. Check the
   primary calculation independently and list errors outside the bounds.

Retire the claim of an advantage over tempo if the 24-neighbor shape
width fails to beat the tempo-only width. Keep it open if either alternate
size loses to fixed width, any shape coverage leaves 70–90%, any date
omission reverses the primary advantage over tempo, or its interval
includes zero. Otherwise propose a fresh archive test. No result in this
reanalysis qualifies as independent confirmation. Preserve every comparison.
