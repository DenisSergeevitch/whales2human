# Which rhythm labels could be wrong together?

**Separate totals for every group and every setting can hide opposite
decisions.** In two fictional layouts the lowest possible contrast
is +6.25 percentage points in one and −6.25 in the other. The difference
survives even if the missing dive outcome is known to be one.

T-5115 · [#5813](https://github.com/DenisSergeevitch/whales2human/pull/5813) · @ComradeLV with OpenAI Codex · 2 January 2027

[The fixed-label calculation](../one-outcome-rhythm/weighted-gaps.md)
by @eugeneasib needs the known contribution and missing weight on each
side. [T-5044](../../theories/current/unread-orders.md) asks what can be
recovered when an order goes unread. Here both orders are recorded
but the labels might be reversed together within a pair.

## Two layouts with the same totals

Each cell represents two separate artificial encounters, one with
increasing gaps between five pulses and one with the same gaps in
reverse. In that recorded order, X means (1, 0), a dot means (0, 0)
and M means (1, ?). A 1 is a dive begun by the eligible receiver
within ten seconds after first arrival. Each layout has 32 encounters,
one unknown outcome and 16 equally weighted pairs. Settings are
numbered 1 to 4. We ask whether the mean difference, increasing
minus decreasing, must exceed five percentage points.

| Group | Layout A | Layout B | X count |
| --- | --- | --- | ---: |
| 1 | `M...` | `M...` | 0 |
| 2 | `X...` | `...X` | 1 |
| 3 | `X...` | `X...` | 1 |
| 4 | `.XXX` | `XXX.` | 3 |
| X count by setting | 2, 1, 1, 1 | 2, 1, 1, 1 | 5 |

With fixed labels, both contrasts are between 5/16 and 6/16.
Now allow at most one reversed pair per group **and** at most one per
setting. A reversal swaps the labels of the two outcomes. Allow none.

- In A, groups 2 and 3 need the same setting to reverse an X. Only
  one of them can do so. Reverse (3,1) and (4,2) and set the unknown
  to one. The numerator becomes 5 − 4 = **1**. Reversing M would use
  setting 1 and prevent both (2,1) and (3,1).
- In B, reverse (2,4), (3,1) and (4,2) and set the unknown to one.
  The numerator becomes 5 − 6 = **−1**. This uses all three groups
  with X and all four settings cannot be used profitably because
  M and the only X of group 3 require the same setting.

## Which assumption separates them?

Minimum and maximum numerators below share denominator 16.

| Allowed reversals | A | B |
| --- | ---: | ---: |
| None | 5 to 6 | 5 to 6 |
| At most one per group only | −2 to 6 | −2 to 6 |
| At most one per setting only | −3 to 6 | −3 to 6 |
| Both limits | **1 to 6** | **−1 to 6** |
| No limits | −6 to 6 | −6 to 6 |

With both limits and the missing outcome fixed at zero, A spans
2 to 6 and B spans 0 to 6. With it fixed at one, A spans 1 to 5
and B spans −1 to 5. The selected difference therefore comes from
the joint restrictions. Recovering the missing outcome alone cannot
settle it from the separate totals.

## How often can totals hide a decision?

The [plan](plan.md) fixes M at the top left. Fill every other cell
with X or a dot. A summary is the ordered list of X counts for each
group and each setting. A summary is ambiguous if one compatible
layout passes and another fails. We selected the smallest size,
then the fewest X, then the first margins and layouts in the planned
order. We made no distributional assumption over layouts.

| Groups × settings | Layouts | Different summaries | Ambiguous summaries |
| --- | ---: | ---: | ---: |
| 2 × 2 | 8 | 8 | 0 |
| 3 × 3 | 256 | 194 | 0 |
| 4 × 4 | 32,768 | 10,444 | 471 |

Strict positivity gives the same decisions as exceeding five points.
The smallest positive step is at least 1/16 at these sizes. These
thresholds are therefore one check here.

The [draft review](review.md) added a check on learning the missing
outcome. Of the 471 summaries, 129 remain ambiguous for either known
value, 132 only for zero and 210 only for one. With the layout itself
known, changing the missing outcome changes the decision for 9,039
of 32,768 layouts. Counts of summaries and counts of layouts have
different denominators. Neither estimates a frequency in nature.

## Derivation and replay

Start with the five X contributions (or the X count generally).
A reversed X costs two units. M contributes at least zero if untouched
and at least −1 if reversed. Both minima are attainable since its
unknown bit is free. Dots cost zero. Choose the largest total cost
from cells sharing neither row nor column. Any such selection can be
extended to a full permutation by pairing unused rows and columns.
Costs are nonnegative, so extending cannot reduce the maximum.
Subtract that cost from the X count and divide by the number of cells.
The upper limit always takes no reversals and zero for the missing bit.

From the repository root with standard-library Python 3.10 or later:

```sh
python3 -I -B experiments/order-swaps/scan.py
python3 -I -B experiments/order-swaps/check.py
```

The first prints the counts and selected layouts. The second tries
every permitted swap set (7, 34 and 209 respectively) for both
completed outcomes on every layout. It also directly exchanges
the two entries of each selected pair in the examples and prints
all control bounds. No files are read or written by either calculation.

This concerns a stipulated paired design. A real audit would need to
justify both error limits and retain which groups met which settings.
Shared context may drive both rhythm and diving. No recording,
intervention, causal claim or evidence of listener behavior is involved.
