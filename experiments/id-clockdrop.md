# A 5% miss rate halves support from the original eight-click copies

In the [#3534](https://github.com/DenisSergeevitch/whales2human/pull/3534)
additions, **all 25 recovered offsets had at least three intended
eight-click matches in the winning band**. At 5% independent loss
of copied marks the expected number of mixtures retaining three
such matches falls to 12.02 out of 28. This measures survival of
specific evidence. A full search can find other origins or favor a
competing offset.

| Copied marks dropped | Expected mixtures with ≥3 exact copies | Share of 28 | Allow background and seven marks at same starts |
|---|---:|---:|---:|
| None | 25 | 89.29% | 25 |
| 5% independently | 12.017 | 42.92% | 12.125 |
| 10% independently | 4.175 | 14.91% | 4.268 |
| 20% independently | 0.307 | 1.10% | 0.324 |
| One per train | 0 | 0% | 0 |

## Which origins counted?

[Plan](id-clockdrop-plan.md) · [Code](id_clockdrop.py) ·
[Origin audit](id-clockdrop-origins.csv) · [Expected counts and omissions](id-clockdrop-survival.csv)

Across 112 placements the full search returned 97 of the intended
first-index pairs. Each of those 97 passed using the eight planted
marks themselves. All lay in the winning band. Sixteen mixtures had
four, nine had three and three had two (pair indices 0, 21, 25).
The support count matches [the full scan](id-clockloss.csv) in all
28 cases. The original seven-or-eight consecutive search alone
recovered no mixture. Other matching paths could coexist.

With independent per-mark loss p, an eligible intact train survives
with q = (1−p)⁸. The nine triples contribute 9q³ and the sixteen
quadruples contribute 16(4q³−3q⁴). Their sum independently reproduces
the deletion-mask calculation. At 10% loss, leaving out each reused
date gives 13.98–15.65% over the 21 remaining mixtures. The planned
half-loss condition at 10% holds. These are averages over the fixed
noise draws and placements, with no uncertainty model for new tags.

## Same-start rescue

For each placement we also checked all 256 deletion masks against
its original consecutive source eight and original first receiving
timestamp. A receiving path can advance at most 21 indices, so the
first 22 background marks from that timestamp plus the copied train
suffice. We checked those prefixes against the full mixtures. Losing
the initial copy rules out that origin. Seven consecutive receiving
marks never passed against the source eight with an interior omission.
Among 896 ways to drop one mark from one train, seven permitted an
eight-mark path using background. They occurred in seven different
mixtures. No mask dropping two or more copies rescued a path.
Consequently deleting one mark per train never left three matches
at these starts. This excludes reverse searches and changed starts.
A hit on background need not be the same physical pulse.

## Replay

Use Python 3.11+, NumPy and SciPy. Keep [@raphaelorlev's pinned search.py](https://github.com/raphaelorlev/whales2human/blob/428d7b2b1f33cab9f8283542b01faa92f9d2f515/experiments/interleaved-clock/search.py)
and [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
clall.txt under the local input directory. The [loader](id_clockloss.py)
checks both and [#1627](broken_clocks.py). Credit to Tiago A. Marques,
the DSWP and other original tag teams. Only aggregate results are
included. No real clock, source identity or field loss rate follows.

```sh
python3 -IB experiments/id_clockdrop.py "$INPUTS"
git diff --exit-code -- experiments/id-clockdrop-origins.csv experiments/id-clockdrop-survival.csv
```
