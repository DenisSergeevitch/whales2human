# T-1259 · Replay the buzz time forecast

[Result](../../theories/failed/buzz-seconds.md) · [plan](plan.md) ·
[decisions and corrections](decisions.md) · [PR #1259](https://github.com/DenisSergeevitch/whales2human/pull/1259)

Run from the repository root. Use the original
[Isojunno S148M release](../../SOURCES.md#s148m-norwegian-minute-records)
(CC BY 4.0). Both readers check the [pinned SHA-256](plan.md#sample)
before reading mtab as data. Tested with Python 3.11.9. If the file is
already in an external directory D, skip the download and use that D.
No hand alignment or manual exclusions.

```sh
D=$(mktemp -d)
python3.11 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==1.26.4 pandas==2.2.3 rdata==1.0.0 xarray==2024.11.0
F="$D/Manuscript_mtab_etab.Rd"
curl -fLsS --retry 2 https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$F"
"$P" -I experiments/buzz-seconds/score.py "$F" "$D/seconds.csv"
"$P" -I experiments/buzz-seconds/check.py "$F" "$D/seconds.csv"
"$P" -I experiments/buzz-seconds/diagnose.py "$D/seconds.csv"
"$P" -I -c 'import pandas as p,sys; d=p.read_csv(sys.argv[1]); d[(d["shift"]==0)&(d.saving<0)].to_csv(sys.argv[2],index=False)' "$D/seconds.csv" "$D/misses.csv"
```

Expect **RETIRE**, equal-date squared error 24.833598 → 24.829399,
114 misses against context and 1,819 verified rows across the three
clock settings. Keep both CSVs outside the repository. `a,ar,b,br`
identify the tag suffixes and original R row names. `shift` is seconds
added to tag a's clock (the suffix letter, regardless of direction).
`lag` is the gap from the end of A's minute to B's target. `seconds`
and `expected` give observed and predicted A time, `r` their difference.
`h,c,cue,opposite` predict B time `y`. Positive `saving` favors the
cue over c. The scorer overwrites later activity fields including B's
target and verifies each input vector and cue time remain unchanged.
The checker reconstructs the rows with a millisecond interval join
and rolling columns and solves augmented least squares independently.
Row keys agreed exactly and the largest numeric discrepancy was
3.5 × 10⁻¹³ or less. This checks calculation on the same observations.

## Coverage and assignments

One view per tag in the same S148M release. Below are first and last
minute starts on Start_UTC, rounded down to displayed minutes. The
scorer prints exact boundaries. Each deployment, including overnight
continuations and both directions, stays together. No partial dates,
new encounters or reserved tests. Other versions, including S101B,
supply no extra observations. Earlier uses include
[T-216](../../theories/failed/regular-time.md) and
[T-1104](../../theories/failed/search-stroke-change.md).

| Use | Tag | Start to last minute | Baseline / all |
| --- | --- | --- | ---: |
| Fit | sw05_199a | 2005-07-18 11:35 to Jul 19 13:13 | 1539/1539 |
| Fit | sw05_199b | 2005-07-18 13:13 to Jul 19 02:31 | 799/799 |
| Fit | sw05_199c | 2005-07-18 15:27 to Jul 19 04:18 | 772/772 |
| Evaluate | sw17_182a | 2017-07-01 17:36 to Jul 2 13:43 | 437/1208 |
| Evaluate | sw17_182b | 2017-07-01 17:36 to Jul 2 05:58 | 281/743 |
| Evaluate | sw17_186a | 2017-07-05 19:00 to Jul 6 11:43 | 811/1004 |
| Evaluate | sw17_186b | 2017-07-05 23:40 to Jul 6 13:29 | 271/830 |

Sequential exclusions on the reported clocks, one B minute per possible
other tag. The training weights sum to one per distinct B minute.
Only the last two rows enter the final score.

| Group | Possible | B history or depth | Shallow | B already active | A unavailable | Target outside baseline | Unknown outcome | Scored / unique B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 199 | 6220 | 996 | 1756 | 916 | 486 | 0 | 0 | 2066/1176 |
| 182 | 1951 | 1241 | 300 | 94 | 2 | 0 | 0 | 314/314 |
| 186 | 1834 | 762 | 203 | 220 | 356 | 1 | 0 | 292/292 |

The only later exclusion followed zero A buzz time. The baseline
session label is a retrospective coverage screen. Marked starts on
A/B total 47/63 and 105/53 in the selected minutes on July 1 and 5.
Every positive B target has a start. The five-minute histories overlap.
As in T-216, BUZZ_prop and RC_prop use a seconds scale. Together they
fit within 60 s on every complete tag minute to 10⁻⁶ s tolerance.
Zero marked time allows other clicks. We never use missing marks as zero.

Credit the 2005 and 3S crews and Isojunno et al. for deployments,
annotations and movement measures. Inherit wearer assignments via
T-216 from [Teloni et al. S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
and [Lam et al. S101T](../../SOURCES.md#s101t-paired-tag-times).
Separate deployments support distinct wearers independently of click
timing. No new attachment check is possible from these summaries.
Use the recording grid directly, as in [the clock audit](../../theories/failed/buzz-strokes.md#why-the-clock-matters).
A common two-hour discrepancy in 2005 cancels within that trio.
The 0.1 s storage grid does not bound offset, drift or filtering delay.
Waveform sampling, competing peaks, tag copies, masking, clipping,
direct paths, range and travel time are unresolved here. A's measured
minute precedes the target under the tested shifts. The order of
arrival at B and any reaction remains unknown.

## Checking the minimum

For fixed context c and residual r the forecast is clip(c + kr, 0, 60).
Between successive weights where a forecast touches 0 or 60, the
clipped rows contribute constants. On the remaining rows minimize the
weighted quadratic by dividing the sum of w r (y − c) by the sum of
w r², restricting the answer to that interval. Check every boundary
and stationary point. Here w gives each direction half the date weight.

As a separate check, the nearest point on a grid of 100,001 weights
in [0,1] changes any prediction by at most |r|/200,000. Since both
absolute errors are at most 60, their squares differ by at most
120 |r|/200,000. Subtract the weighted bound from the grid minimum
for a lower bound. The two optima lie in [32.16452, 32.16543] and
[17.44469, 17.44548], well above the 1% targets.

## Where the small saving came from

After scoring, [split](diagnose.py) the original saving into contributions
without changing denominators. Each pair of columns sums to that day's
saving apart from rounding. Counts of wins ignore their size.

| July | A zero | A positive | B zero | B positive | Total saving (s²) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | −.07062 | +.08656 | −.09220 | +.10813 | +.01593 |
| 5 | +.03900 | −.04653 | +.03690 | −.04444 | −.00754 |

In the 124 minutes with measured A buzz time, the adjustment won
18/47 and 37/77 times. The positive-time contribution changes sign
between dates. This partition is descriptive and uses the original
forecasts. No subgroup was used to select another rule.
