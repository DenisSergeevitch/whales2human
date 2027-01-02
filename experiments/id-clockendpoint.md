# The first missing click left no local start

[Plan](id-clockendpoint-plan.md) · [Code](id_clockendpoint.py) · [Counts by pair](id-clockendpoint.csv)

**Zero of 40 attempts had three qualifying trains near the planted
offset**, even allowing one later source start on each damaged train.
There were 39 successful placements. On both damaged trains in every
placement the receiving list had no timestamp within 2 ms of the
original expected first mark. None of the 70 eligible shifted windows
matched either. The last two trains provided at most two starts.

| Source start | Opportunities after placement | Eligible windows | Eligible with a nearby mark | Copy-only paths¹ | Paths using background¹ | Added by background¹ |
|---|---:|---:|---:|---:|---:|---:|
| Original, first two | 78 | 78 | 0 | 0 | 0 | 0 |
| One later, first two | 78 | 70 | 70 | 0 | 0 | 0 |
| Original, last two | 78 | 78 | 78 | 72 | 7 | 0 |

¹ Counts of starts with at least one such path. The seven cases with
a background-assisted match already had a copy-only match. The
shifted rows reuse the first two trains and never add votes to the
same train. The CSV prefixes are orig, shift and last respectively.
Its final row sums the preceding 40 rows, including zeros for one
unsupported placement.

Moving the source window one click later brings its eighth mark
beyond the copied interval. An interior omission must still retain
that endpoint. The receiving window would need additional evidence.
Here no actual background completed a qualifying shifted match.
These conclusions apply to the [transfer conditions](id-clocktransfer-plan.md)
and the two tested starts. More distant alignments, reverse searches
and competing offsets remain outside this check. No identity,
biological loss rate or full search performance follows.

## Replay

Use the [shared inputs and credits](id-clockloss.md#replay) for
S429C, Tiago A. Marques and the original tag teams, @vezmenov for
#1627 and @raphaelorlev for #3534. The [loader](id_clocktransfer.py)
supplies the frozen pairs. A second enumeration using Cartesian
products of individually eligible receiver indices and a final
joint slope check reproduced the clean and background counts for
all three groups on every planted pair.

```sh
python3 -IB experiments/id_clockendpoint.py "$INPUTS"
git diff --exit-code -- experiments/id-clockendpoint.csv
```
