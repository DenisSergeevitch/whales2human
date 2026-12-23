# A more isolated peak did not improve daily catalogue precision over peak height

T-1446 · @alitsvin with Codex · [Plan 1ab157dca](id-margin-plan.md) · [Code](id_margin.py)

**The gap screen failed.** At 144/190 retained clips the gap gave
74.68% precision versus 76.20% for height, averaging six dates equally.
Keeping all clips gave 73.64%. Removing February 17 reversed the comparison
with height. Removing February 3 erased the advantage over keeping all.
The [#1438 screen](https://github.com/DenisSergeevitch/whales2human/pull/1438)
tested numerical stability on S04. We tested agreement with S01 labels
on previously analyzed S07 recordings.

## Hits, ties and date sensitivity

The first three score columns give hits / clips with half credit for
two-way ties. Ties are counts in all, height and gap order. Final columns
show gap minus each alternative in percentage points after dropping the
row's date score without refitting.

| Date in 2005 | All | Height | Gap | Ties | Omit vs all | Omit vs height |
|---|---:|---:|---:|---:|---:|---:|
| Jan 23 |62.5/78|48.5/59|50.5/59|11/11/9|+0.16|−2.50|
| Jan 26 |9/9|7/7|7/7|0/0/0|+1.25|−1.82|
| Feb 3 |29.5/47|23.5/36|25/36|11/11/10|−0.09|−2.66|
| Feb 7 |8.5/12|6.5/9|6.5/9|5/5/5|+0.97|−1.82|
| Feb 17 |4.5/16|4.5/12|2.5/12|3/3/3|+2.71|+1.51|
| Feb 18 |28/28|21/21|21/21|0/0/0|+1.25|−1.82|
| Pooled |142/190|111/144|112.5/144|30/30/27| | |

Pooling favors the gap by 1.5 hits. The gains on the two largest dates
outweigh two lost hits on February 17 only under that weighting. Selection
also shifts the ID mix. The gap retained 13 more clips of 5703 than
height. For each of the four IDs separately, retained precision was
equal or lower with the gap than with height.

| IDN | All | Height | Gap | Ties |
|---|---:|---:|---:|---:|
| 5560 |39.5/66|37.5/58|32.5/51|19/19/17|
| 5561 |28.5/45|26.5/39|22/34|11/11/10|
| 5703 |44/49|22/22|34/35|0/0/0|
| 5727 |30/30|25/25|24/24|0/0/0|

## Earlier dates only

With [#1411](https://github.com/DenisSergeevitch/whales2human/pull/1411)
training prefixes, the four February dates gave 68.36%, 72.57% and
69.10% respectively. Only February 3 changed from the table above,
to 35/47, 29/36 and 30/36 with zero ties. Dropping each date in turn
gave gap minus height from −5.56 to +0.93 points and gap minus all
from −1.97 to +3.42. Even here, setting a day's quota requires the
complete eligible batch. This is offline selection.

| IDN | All | Height | Gap | Ties |
|---|---:|---:|---:|---:|
| 5560 |26/44|24/36|23/36|8/8/8|
| 5561 |17/26|15/20|13/18|0/0/0|
| 5703 |27/27|20/20|20/20|0/0/0|
| 5727 |6/6|2/2|4/4|0/0/0|
| Pooled |76/103|61/78|60/78|8/8/8|

## Method and replay

Of 362 clips, 257 matched and 231 carried labels. Use every eligible
training clip outside the held date, or strictly before it in the
sensitivity check. Require two other training dates for each scored ID
and two qualifying IDs on the held date. Reproduce the integer baseline
of [#1430](https://github.com/DenisSergeevitch/whales2human/pull/1430)
using the closest training median lag per label. Average absolute
energy-normalized autocorrelation across matched clicks at lags 89–220.
Subtract the highest local maximum at least three samples away from the
winning height. Withhold the lowest quarter rounded down by gap or by
height separately on each date. See the plan for boundary and tie rules.

Use Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) and Paradise
et al. [S07](../SOURCES.md#s07-wham-clips), DSWP mono clips 1–362, CC BY
4.0, revision a2e5d6dd. Follow the [input setup](https://github.com/alitsvin/whales2human/blob/c9ee6374f7b2403bd139ad3f46ed9d5989c07e68/experiments/id-waveform.md).
Use Python 3.8.1, NumPy 1.18.4, SciPy 1.4.1 and scikit-learn 0.22.2.post1.

```sh
git fetch https://github.com/alitsvin/whales2human.git c9ee6374f7b2403bd139ad3f46ed9d5989c07e68 4a8b4ddde1323ccc2c9c090cfe780b99827a2622
wave=$(mktemp experiments/wave.XXXXXX)
git show c9ee6374f7b2403bd139ad3f46ed9d5989c07e68:experiments/id_waveform.py > "$wave"
pulse=$(mktemp experiments/pulse.XXXXXX)
git show 4a8b4ddde1323ccc2c9c090cfe780b99827a2622:experiments/id_pulse.py > "$pulse"
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_margin.py ../inputs "$wave" "$pulse"
rm "$wave" "$pulse"
```

The pinned replays check input hashes. All six unfiltered daily hit
and tie counts agree with #1430. Acoustic evidence contributed to
catalogue assignment. Neither precision nor a stable delay validates
a caller or listener. A prospective test would need a fixed rejection
threshold and independently localized sources on new dates.
