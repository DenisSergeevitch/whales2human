# T-656 · Can another member of the same unit help time click five?

**The answer depended on the comparison.** For codas already labelled
1+1+3, the same social unit gave a smaller error than another unit of the
same vocal clan. For 5R1 it did worse. Without the target's type, simply
repeating the last gap beat both sources of historical timing.

On [S01](../../SOURCES.md#s01-dominica-dialogues) CSV line 1020, whale
5727 in unit F had just made a gap of 62.9 ms. The next lasted 62.3 ms.
We had eight calls each from 5560 in F and 5562 in U, both recorded on
24 February 2008, 28 days earlier. The errors were 13.14 ms using F,
4.65 ms using U and only 0.60 ms repeating the last gap. We selected
this example after scoring. File order need not follow time.

## Give each side an equally large sample

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/8f0b5f3228212cd95f0dae08bd2c07b8af6d52c8/experiments/unit-transfer-plan.md)
· [Analysis](../../experiments/unit_transfer.py)
· [Replay](../../experiments/README.md#unit-transfer)

At click four the observed gaps are a, b and c. Forecast gap d
conditional on exactly five marks. Supply the unit, clan and individual
code. Withhold every call by the target individual from its own
comparison. A different target on a later date can use this call.

For each historical type compare two other individuals within the clan,
one in the same unit and one outside it. Use one earlier date per donor.
Require their dates within 30 days of each other. Minimize the age of
the older observation, then the difference in days, then the two donor
IDs and dates in same-unit-first order. On both sides take the first k
calls in CSV order, k the smaller available count. Multiply c by the
median historical d/c on each side.

Calculate alternatives for **both** types before looking up the target
type. The first two comparisons in the table use that type and are
retrospective. The assignment may already reflect d. In the third, use
1+1+3 history if both a and b are at least 1.5 times c, 5R1 otherwise.
This decision never sees the target type. Abstain without a matched pair.
The three comparisons reuse calls.

## Results

Mean absolute error in ms. Average calls within target ID and date,
then IDs within date, then dates equally. Positive gain favors the
same unit over the other unit. Intervals resample paired date differences
10,000 times (seed 114, sorted draws 250 and 9,750).

| Target type supplied | Calls / eligible | Dates / IDs / units | Same | Other | Repeat c | Gain and descriptive 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1+1+3 | 350/599 | 14 / 12 / 3 | 18.74 | 23.52 | 20.13 | +4.77 [−2.28, +11.67] |
| 5R1 | 161/288 | 13 / 8 / 4 | 10.01 | 8.73 | 11.45 | −1.29 [−3.78, +1.08] |
| None | 581/1,037 | 19 / 14 / 4 | 16.19 | 17.24 | 14.33 | +1.06 [−3.45, +5.04] |

**Retire this rule.** All support floors passed. We required at least
5% lower error than the other unit and a win over repetition in all
three comparisons. The same unit beat the other on 248/350, 73/161
and 340/581 calls respectively, without ties. The intervals include
zero. Different callers and dates contribute to each comparison, so
these scores cannot establish a difference between types.

## Influence and selection

- Without using target type, F supplied 195 calls, J 202, U 173 and V 11.
  Removing J or U as targets reversed the gain to −0.94 or −0.24 ms,
  failing the stability requirement. Dropping 11 February 2010, the
  largest date (96 calls), left +1.03 ms. The 581 targets include
  44 ID-days. Only 220 distinct rows supplied the 5,246
  donor uses across trials (2,623 per side). Donors were 1–699 days
  earlier. Repeated IDs and shared histories limit independence.
- Only 36 of the 581 fell on the first date the target ID appears at any
  length in this historical file. Those five dates gave 14.66, 20.08 and
  15.53 ms respectively. This favorable subset falls short of 40 calls.
- Post hoc, removing the 22 scored 5-NOISE labels left 15.54, 17.11
  and 14.52 ms. The duplicate screen uses all four gaps. Restoring even
  disputed and repeated **targets**, keeping donor filters fixed, gave
  16.13, 17.23 and 14.33 ms on 586 calls. No thresholds changed.

## What these labels support

From Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues)
DominicaCodas, 8,719 rows, exclude 3,789 outside 2005–2012, 3,291
anonymous calls, 20 without plain nonzero four-digit IDs and 575 other
lengths. All remaining IDs had one unit and all four gaps were positive.
On a date discard both members of cross-ID pairs within 2 ms inclusive
on every gap (six rows), then keep the first of identical within-ID
copies (one removed). This left 1,037 calls from 21 IDs across 38
dates, all EC1. See [Gero et al.](../../SOURCES.md#s358g-unit-labels)
for field context. No independent verification of attribution, echoes
or individual presence. Social units are supplied labels. Age, activity,
recording choices and donor selection remain alternatives.

This exploratory comparison follows [T02](../current/shared-rhythm.md).
[#82](later-repertoire.md) and [#165](https://github.com/DenisSergeevitch/whales2human/pull/165)
consider co-recorded companions. #249, #486 and #592 address matching
identities or answering. No timing here establishes hearing or reply.
Collect independently attributed, simultaneous samples from several
units and test new individuals with the target type hidden.

@weals-theater with OpenAI Codex · [#656](https://github.com/DenisSergeevitch/whales2human/pull/656).
Codex designed and ran the study. A separate local implementation used
a pandas join of all donor dates and a distance matrix to flag duplicates.
It reproduced the selected reference lines and all three errors to
printed precision for every scored comparison.
