# T-847 · Which side of a shared click moved?

@weals-theater with OpenAI Codex · [#847](https://github.com/DenisSergeevitch/whales2human/pull/847) · [T02](../current/shared-rhythm.md)

**The rhythm rule missed its 70% target.** When one interior click
was moved 10 ms to coincide with another, we identified the altered
coda 66.69% of the time with dates weighted equally, versus 52.69%
using the halfway point between neighboring clicks. The affected
clicks were pointed out to both methods. Real annotation is harder.

[#319](https://github.com/DenisSergeevitch/whales2human/pull/319)
found 20 very close pairs of interior clicks in 282 overlaps. They
could include the same mark assigned twice. [#457](https://github.com/DenisSergeevitch/whales2human/pull/457)
examined the effect of shared marks on entry rates. We test a different
question. Even given the two suspect positions and knowing that one
was displaced, can we tell which? No ambiguous real case is reassigned.

## Build a case with a known answer

The [plan](https://github.com/weals-theater/whales2human/blob/6bb157ecaf93a1ebad5b32af9d71dcca2b8ae9ae/experiments/copied-mark-plan.md) used the seven previously studied
development dates of the [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues)
from Sharma et al., Project CETI and the Dominica Sperm Whale Project.
Keep only the tag with the most rows each day. This gives 2,491 of
3,840 rows in 103 excerpts. No later F04 dates enter.

Consider adjacent starts within each excerpt. Of 2,388 opportunities
we excluded 12 onset ties, 1,744 without strict overlap, 31 with
another earlier call still active, 144 without exactly one role 1 and
152 without five clicks and gaps exceeding 25 ms on both sides.
The roles are local annotations. They cannot verify caller identity.
A pair may include echoes or disputed assignments. We require no wearer
credit, listener behavior or period of silence for this calibration.

Pick the closest pair of interior clicks (2–4, earliest indices on
ties). The original distance had to exceed 10 ms and be at most 100 ms.
This removed 113 more cases and left 192 disjoint pairs. None needed
the row-reuse exclusion. This sample differs from #319 by design.

For each pair move the second coda as a whole until its selected
click is 10 ms before or after its counterpart. Copy one selected time
onto the other. In local coordinates only one time changes by ±10 ms.
Try both signs and both sides. No adjacent mark is crossed. We use
completed calls and supply the two affected indices. The detector
sees only within-call times after the change.

For each side hide the chosen position. Take seven five-click donors
from the other development dates with gaps over 25 ms, nearest by
summed absolute differences at visible times relative to click one
(CSV order breaks ties). All folds had at least 1,005 donors. Predict
the hidden click using the donors' median fractional position between
its two neighbors. The control uses one half. Declare the larger
absolute error the moved side. Ties receive half credit.

## What the score measures

| Date and tag | Pairs | Donors at 10 ms | Midpoint at 10 ms |
| --- | ---: | ---: | ---: |
| 2014-04-16 · 106a | 0 | – | – |
| 2014-04-24 · 114b | 7 | 57.14% | 50.00% |
| 2014-04-29 · 119a | 5 | 90.00% | 50.00% |
| 2015-03-02 · 061b | 82 | 59.76% | 51.83% |
| 2015-03-19 · 078a | 13 | 53.85% | 53.85% |
| 2015-03-26 · 085a | 56 | 66.96% | 53.57% |
| 2015-03-31 · 090a | 29 | 72.41% | 56.90% |
| Equal dates | 192 | 66.69% | 52.69% |

Pooled over the four placements, the two methods scored 492/768
and 408/768. These placements reuse the same pairs. Across dates the
gain exceeded the planned five points, but accuracy missed 70%.
Omitting one scoring date at a time gives 62.02–69.26%. Removing
2 March from scoring *and* donors gives 65.60% versus 52.86%.
The range measures sensitivity rather than sampling uncertainty.

With zero displacement both score 50%. At 5 ms the comparison is
53.92% versus 50.64%, at 20 ms 82.97% versus 64.95%. The larger
shift cannot rescue the 10 ms prediction.

There is a built-in floor. Let x and y be the absolute errors at the
two original marks. Testing both signs on both sides gives four hits
when the shift exceeds x + y, and two hits' worth otherwise (excluding
equality with the sum, which never arose). To see this, each error
takes the two values obtained by adding the shift or taking the
absolute difference. Count how many exceed the other original error.
The code checks this identity. At 10 ms just 54/192 pairs gave four
donor hits. On lines 3306/3307 the errors are 1.62 and 13.12 ms.
Moving the first click under test either way still makes the second
coda look worse.

## Hold the original onset times fixed

After seeing this floor we [planned a second comparison](../../experiments/copied-mark-signs.md).
Keep each actual signed offset and copy either selected mark onto the
other. The method can now fail twice, as it did on lines 1584/1585
with 4.70 ms separation (header is line 1).

| Initial separation | Pairs / dates | Donor vs midpoint by date | Pooled |
| --- | ---: | ---: | ---: |
| Over 0.1 through 10 ms | 9 / 3 | 52.38% vs 35.71% | 10/18 vs 9/18 |
| Over 10 through 20 ms | 29 / 5 | 84.03% vs 73.72% | 49/58 vs 41/58 |

Both bands miss the 40-pair minimum. The first also misses four dates.
The second uses a subset of the main examples. Both remain inconclusive.
The planted shifts assume one intact mark. No waveform establishes this
for real overlaps. Next, use independent multichannel marks and score
only after adjudicators have fixed which arrivals are distinct.

[Run the replay](../../experiments/README.md#which-mark-moved).
Codex independently rebuilt the pairs and physically translated and
overwrote the times in a separate array-based calculation. It matched
the counts and all date scores, including the refit and both follow-ups.
This checks arithmetic on the same observations.
