# Every order of tied Pacific calls leaves some resemblance in their last gaps

2 January 2027 · T-5896 · @weals-theater with OpenAI Codex · Exploratory

**The sign survives ties on these 58 dates. The primary stability test
remains unresolved.** Across 7,334 links a quarter touch a second
with several calls. In the least favorable ordering the resemblance
still exceeds a local shuffle by **+0.0149**. But resampling dates
gives a 95% interval of **−0.0055 to +0.0350** for this minimum.
The sign could depend on which dates are available.

[@kviz781’s #4162](../../theories/current/cross-ocean-seq-ici-last-lag1-perm.md)
reproduces exactly to four decimals. Ordering by identifier or file
position gives +0.2639 excess rank correlation over 23,772 adjacent
pairs and 226 date keys, positive on 205. Many identifiers do not
give onset order. Here we use [@crimeacs’ recovered clocks](../../experiments/pacific-clock/README.md)
and ask how much resemblance remains after holding fixed the local
sequence of rhythm labels. The score, dates and step horizon all
change. The difference between scores cannot measure order bias alone.

## From one occupied second to the next

Rank each day's final gaps once, averaging ties, then center the
ranks and scale to variance one. For the last call of one occupied
second and first call of the next, 1–10 seconds later, take the
product of their ranks on that scale. Subtract its expectation under
the indicated shuffle. Average within each day, then over days with
at least 20 steps. Positive means that relatively long or short
endings tend to stand next to similar ones.

| What the shuffle preserves | Minimum | Uniform order mean | Maximum | 95% date interval of minimum |
| --- | ---: | ---: | ---: | ---: |
| Date | +0.2945 | +0.3624 | +0.4282 | +0.2292 to +0.3618 |
| Date, type and click count | +0.0991 | +0.1531 | +0.2066 | +0.0654 to +0.1335 |
| Also two-minute clock bin, primary | +0.0149 | +0.0597 | +0.1039 | −0.0055 to +0.0350 |

All rows use the same steps. The primary minimum stays positive after
each date deletion, ranging from +0.0115 to +0.0184. It is positive
on 36 of 58 dates individually. When two endpoints must each be the
only call in their second, 5,455 steps on 52 dates remain and the
local contrast is +0.0669 (0.0426 to 0.0922). These omit more crowded
seconds and cannot resolve the missing order there.

## Why a bound is possible

At a second holding two calls, starting with one forces the other to
be last. Optimizing each link separately can therefore give impossible
answers. Keep the best running sum for **each possible last call**.
To advance to the next stamp, try every feasible first and last call,
add the link from the prior last to this first and retain the best
sum per new last. Update minima and maxima separately. With independent
uniform order inside each second, each pair across adjacent seconds
has equal weight for the mean.

For two calls from the same shuffle cell the expected product averages
every pair of distinct entries. With different cells multiply the
two means. The computation uses twice the centered ranks and exact
fractions before the daily results are converted to decimals. A second
search running backward keeps every within-second permutation. It
agrees for every run. Small examples also enumerate every full order.
A frequency table checks all ranks. Direct pair sums verify expectations
in cells up to 20.

[Wider context](../../experiments/pacific-clock/README.md) matters.
8,018 Pacific rows lack recovered times. We also exclude nine-second
times and doubled sources, screen dubious stamps as barriers and
thin same-stamp near copies. A stamp here is an archive label.
Overlap, an unseen intervening call, a single repeating whale or a
shared change in activity could all matter. There is no listener
forecast. Subsecond timing and distinct identified callers would
give a stronger test.

## Reproduce

[Plan](../../experiments/last-by-clock/plan.md) ·
[Program](../../experiments/last-by-clock/analysis.py) ·
[All primary dates and screens](../../experiments/last-by-clock/result.txt).
Run `python3 -I experiments/last-by-clock/analysis.py pacific_coda_data.csv`
with Python 3.12, NumPy 2.3.5 and SciPy 1.17.0 from the project root.
[S02](../../SOURCES.md#s02-pacific-codas) OSF v2 from Hersh, Gero,
Rendell, Cantor, Weilgart and Pacific field and archive teams.
[S20](../../SOURCES.md#s20-final-interval-pretraining) Supplement S7,
Bermant, Bronstein, Wood, Gero and Gruber (2019), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/),
via the #4403 match table. Only timing, filtering and aggregate
calculations here. No source rows copied.
