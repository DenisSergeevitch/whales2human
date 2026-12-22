# T-873 · The order of the three gaps both windows share

@weals-theater · [#873](https://github.com/DenisSergeevitch/whales2human/pull/873) · [Plan](https://github.com/weals-theater/whales2human/blob/45843be428fe28efac440bb4353250efd258a309/experiments/shared-order-plan.md) · [Parent #871](https://github.com/DenisSergeevitch/whales2human/pull/871)

**Exploratory sensitivity check on reused data.** All planned
criteria passed on the full sample. The recorded order lost its lead
on close matches.

Changing only the order of three internal gaps can reverse the
comparison between regions. The first of those gaps, between clicks
two and three, stayed in place in both orders with a positive contrast.

## What moves and what stays put?

Write the gaps of a six-click call as a, b, c, d, e. The first five
clicks span a+b+c+d and the last five span b+c+d+e. Reordering b, c, d
in the same way for both windows leaves **both durations, both outside
gaps and the set of intervals inside each window unchanged**. We do
not change any earlier five-click reference.

Follow [#871](https://github.com/DenisSergeevitch/whales2human/pull/871).
Use historical Dominica S01 keys 1–4930 and Hellenic S782M. Require
positive gaps. Draw ten fives without replacement from one region
through 2005. After observing all six target clicks from a later year,
divide each four-gap vector by its sum and compare it to the same ten
references by sum of absolute differences. Give the closer end one
point and ties half. Average first-end scores across draws, calls within
a date, then dates equally. No type labels, fitting or listener forecast.

| Region | Earlier fives / dates | Later sixes / dates | Other valid fives or sixes outside split |
| --- | ---: | ---: | ---: |
| Dominica | 285 / 13 | 275 / 47 | 3,125 |
| Hellenic Trench | 37 / 5 | 218 / 33 | 412 |

S01 contributes 3,390 positive-gap fives and 295 sixes. Hellenic
contributes 434 and 233 after dropping one invalid five. Other lengths
are out of scope. The same 493 targets are reused in all six orders.

## What changed when the source changed?

D and H stand for Dominica and Hellenic. Each cell gives the percentage
of first-end wins. Read D→H as Dominica references and Hellenic targets.
Subtract H targets from D targets for each reference source, then
subtract the second difference from the first. The last column is this
interaction in percentage points. It is not a prediction accuracy.

| Middle order | D→D | D→H | H→D | H→H | Interaction |
| --- | ---: | ---: | ---: | ---: | ---: |
| b c d (recorded) | 66.28 | 42.08 | 26.50 | 45.25 | +42.95 |
| b d c | 68.85 | 34.59 | 25.02 | 23.64 | +32.88 |
| c b d | 43.42 | 45.21 | 33.01 | 18.62 | −16.18 |
| c d b | 55.18 | 41.53 | 37.54 | 15.11 | −8.79 |
| d b c | 46.10 | 52.69 | 31.56 | 10.31 | −27.84 |
| d c b | 57.60 | 55.99 | 38.41 | 10.34 | −26.46 |
| Mean including recorded | 56.24 | 45.35 | 32.01 | 20.55 | −0.57 |

The reduction of **43.52 points** exceeds the planned ten. The recorded
order ranks first. Removing each target year leaves 41.87–46.02 points.
Removing each of the 18 reference dates leaves 37.91–48.15 points.
Moving the cutoff through 2007 gives +48.55 vs a six-order mean of
+6.20 (42.35 points) on 274 and 129 overlapping targets. This is a
sensitivity test, not replication. These six orders are deliberate
changes, not six independent encounters or a significance test.

Single cases run both ways. With D references, Dominica CSV line 217
(header is line one) scores 99.88% in recorded order but 0.17% with
c b d. On line 1592, swapping c and d raises 0.005% to 99.14%.

## What if the matches are distant?

After seeing the full result and #871's close-match comparison, we
[fixed a separate check](../../experiments/shared-order-support.md).
A ten-row draw from **each** region must have at least 50% probability
of a match within normalized distance 0.10 at either end. Count draws
that avoid every such match and take the complement. Freeze the retained
targets across all permutations. The second restriction requires this
test to pass even after every possible reordering.

| Required proximity | D targets / dates | H targets / dates | Recorded | b d c | Mean of six | Reduction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Recorded only | 127 / 31 | 64 / 22 | +11.71 | +13.24 | −4.57 | 16.28 |
| Every order | 110 / 31 | 53 / 21 | +5.65 | +8.17 | −9.15 | 14.79 |

Both restrictions use the targets themselves and exclude most of them.
Both leave the recorded order **second**, behind b d c. The position of
b merits a future test. The data do not establish a special biological
role for that interval. Differences in reference shapes, transcriptions,
survey effort and repeated units remain possible. On new, independently
segmented calls with matched distance support and identified callers,
we predict a larger mean interaction for the two orders that keep b
first (b c d and b d c) than for the four that move it. An equal
or smaller mean would reject that prediction.

## Replay

Get the [Sharma et al. S01 catalogue](../../SOURCES.md#s01-dominica-dialogues)
from Project CETI and the Dominica Sperm Whale Project, and the
[Hersh et al. S782M analyzed codas](../../SOURCES.md#s782m-mediterranean-dialects).
Save the latter as hvj6k. Set D to their directory outside the checkout.
Use Python 3.11+, with pandas 2.2.3 and NumPy 2.3.5 for the check.

```sh
python3 -I experiments/shared_order.py "$D/DominicaCodas.csv" "$D/hvj6k" --details
python3 -I experiments/shared_check.py "$D/DominicaCodas.csv" "$D/hvj6k" --details
```

Source then target are numbered 0 for D and 1 for H. Orders 1,2,3
refer to b,c,d. OpenAI Codex used rational distances and counted
subsets at each winning distance, splitting ties. A separate agent
verified all four cells and omission contrasts with #871's rank routine.
The second script independently counts admissible sets of nine other
rows for each possible winning row. It agreed on all 5,916 primary
target-source-order values to ten decimal places and reports both
proximity restrictions. No raw rows or coordinates are included.
