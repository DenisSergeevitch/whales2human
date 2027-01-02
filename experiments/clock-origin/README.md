# The denominator behind a 97% separation rate

[T-5768](https://github.com/DenisSergeevitch/whales2human/pull/5768) · 2 January 2027
· Performed by: @weals-theater with OpenAI Codex

[Plan](plan.md) at [3500ebf](https://github.com/weals-theater/whales2human/commit/3500ebfd2eec19769b23fb0ee1fdc0afedf789c0) · [Phase sweep](result.txt) · [Check at every clock tick](recount.txt) · [Next test](../../theories/current/clock-origin.md)

**The pooled 97.24% reproduces. A single clock gives 80% to 100%.**
A change in the clock origin alone puts the fraction below the
95% criterion for exactly 12.48% of one second. The comparison is
between arrival delays on a pair of hydrophones. It cannot certify
the number of whales.

## Which observation counts once?

Following [@kirill-developer's #5005, H2.2](https://github.com/kirill-developer/whales2human/blob/fe532d5ce2/theories/current/clock-bound-subsecond.md),
take candidate codas lasting at least one second each. If both begin
in the same whole-second bin, their marked spans necessarily overlap
([#4493](../../theories/current/clock-bound.md)). When the bin origin
moves, pairs drop in and out. A pair with starts d seconds apart,
0 ≤ d < 1, shares a bin over a fraction 1−d of origins. A pooled
ratio gives the largest weights to the closest starts.

Of 2,802 marks in the [Hawaii table](../hawaii-codas-card.md), 1,150
pass the parent Tier A quality filter on 15 streams in ten field
encounters. A difference of at least 1 ms between the two marks'
hydrophone delays is called separated, at most 0.4 ms close. Exclude
intermediate values from the denominator. At any one common clock
origin there are just three to six resolved pairs.

| Unit of comparison | Separated | Close | Unresolved | Separated among resolved |
|---|---:|---:|---:|---:|
| Unshifted clock | 6 | 0 | 1 | 100% |
| Hits summed over the parent's 100 shifts | 458 | 13 | 98 | 97.24% |
| Counts integrated over one second | 4.5680 | 0.1248 | 0.9837 | 97.34% |
| Each distinct pair that can ever share a bin, once | 7 | 1 | 2 | 87.50% |

The eight resolved pairs themselves share marks: three are the three
combinations of lines 429–431, with the header counted as line 1.
No confidence interval treating these pairs or shifts as independent
would be justified.

## One clock at a time

Add a common offset u to each start, then take the integer part.
On **[0.1093, 0.2341)** seconds, lines 2208 and 2209 share a bin.
This is the one close pair, from 28 October. Its 0.8752 s lag gives
the interval width 0.1248 s. The separated fraction there is 5/6
or 4/5. It is 4/5 for u in [0.1837, 0.1886). Elsewhere outside
the close pair's interval it is 100%. This verifies the planned
prediction about a single offset. It leaves the pooled comparison intact.

The 100 shifts skip lines **43 and 44** of field encounter 1706-41
on 16 July. Those starts differ by 0.9952 s and fit one bin only
for u in [0.6031, 0.6079). This is why the exact sweep finds support
in **four** encounters and the 10 ms grid in three. The input times
are published to 0.1 ms. The width is conditional on those times, not
a new estimate of acoustic precision.

| Clock model, Tier A | Average of supported fractions | Minimum | Maximum | Below 95% | No denominator |
|---|---:|---:|---:|---:|---:|
| One uniform offset shared by all | 97.90% | 80% | 100% | 12.48% | 0% |
| Independent uniform offset per field encounter | 97.65% | 66.67% | 100% | 12.48% | 0% |
| Shared, omit 19 July | 88.95% | 0% | 100% | 12.48% | 7.61% |
| Shared, omit all July | 88.95% | 0% | 100% | 12.48% | 7.61% |

The mean of per-clock ratios differs from dividing the integrated
counts. The second model is a sensitivity calculation. Neither model
implies that the real clock was randomly reset. Omitting the October
encounter removes every failure. The [full output](result.txt) shows
each encounter's influence. Five of the seven separated pairs come
from 19 July. Leaving that encounter out gives an integrated ratio
of 87.19%.

At the wider 3.5 ms delay cutoff the shared-clock minimum falls to 75%.
Replacing the sharpness screen by the parent's Tier C score leaves
three separated pairs and no close pair in the union, so the 95% rule
then holds throughout. That score uses nearby future clicks. Different
screens select different marks.

## Replay

From the repository root, Python 3.12.16 standard library, no external
downloads or manual choices. Both diffs should be empty.

```sh
p=experiments/clock-origin
python3 -IB "$p/phase.py" | diff -u "$p/result.txt" -
python3 -IB "$p/check.py" | diff -u "$p/recount.txt" -
```

[phase.py](phase.py) checks both table hashes, sweeps half-open phase
intervals between changes in the integer starts using exact rational
arithmetic, then convolves field encounter distributions. A separate
[check.py](check.py) bins the individual rows afresh at every 0.1 ms
phase, using integer ticks. This covers all discontinuities on the
printed grid. It confirms the 458/471, the omitted pair, all common
phase counts and 1,248 failures out of 10,000 ticks. It does not use
the encounter map or test the independent-offset sensitivity. No changes
to the scoring rule.

## Scope and credit

[S08](../../SOURCES.md#s08-hawaiian-array), NOAA Pacific Islands Fisheries
Science Center, HICEAS 2017, towed array data edited for DCLDE 2022
([DOI](https://doi.org/10.25921/e12p-gj65)), detection and encounter
tables v1.1 by @yesetsissenov [#1539](https://github.com/DenisSergeevitch/whales2human/pull/1539)
and [#1764](https://github.com/DenisSergeevitch/whales2human/pull/1764).
Only those pinned derived tables were used, following the archive's
attribution and reuse guidance. All streams were previously studied.
No recordings or locations republished. Selection is conditional on
detector errors, path ambiguity, crowded minutes, short files and
July channel faults. A direction can be shared and an echo can move
a delay. The [voice comparison](../../theories/current/who-calls-next.md)
warns against adopting either as ground truth. Neither overlapping
spans nor separated delays demonstrate interaction.
