# Reproduce the buzz arrival test · T-385

[Finding and all 12 short leads](../../theories/failed/buzz-arrival.md) ·
[Plan and decisions](plan.md) ·
[Frozen scorer](https://github.com/9yocat-rgb/whales2human/blob/57b819cb2a2352d43e972d9414189485ef83d418/experiments/buzz-arrival/test_arrival.py) ·
[PR #385](https://github.com/DenisSergeevitch/whales2human/pull/385)

## Run from the repository root

Keep all inputs and the row-level output outside the checkout. Read the
terms for [S299R](../../SOURCES.md#s299r-regular-search-trains),
[S101T](../../SOURCES.md#s101t-paired-tag-times),
[S101B](../../SOURCES.md#s101b-buzz-tables) and
[S243C](../../SOURCES.md#s243c-individual-buzz-clicks).
Below is a POSIX shell example using Python 3.13 (tested with 3.13.13).
Use the same Python commands on Windows with the environment's
`Scripts/python.exe`. Save the log as ASCII or UTF-8 without a BOM
(e.g. `| Set-Content -Encoding ascii` in Windows PowerShell).

```sh
set -eu
D=$(mktemp -d)
curl -fLsS 'https://raw.githubusercontent.com/Saana-I/MaskingIndicators/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv' -o "$D/Supplement_data.csv"
curl -fLsS 'https://publications.tno.nl/publication/34627071/pohdo8/TNO-2018-R10958.pdf' -o "$D/TNO-2018-R10958.pdf"
curl -fLsS 'https://public-pages-files-2025.frontiersin.org/articles/417124/file/Data_Sheet_1.ZIP/417124_supplementary-materials_datasheets_1_zip/1' -o "$D/sheet.zip"
curl -fLsS 'https://public-pages-files-2025.frontiersin.org/articles/417124/file/data_sheet_3.zip/417124_supplementary-materials_datasheets_3_zip/1' -o "$D/clicks.zip"
python3.13 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -I -m pip install numpy==2.4.6 scipy==1.17.1 pypdf==6.10.1
"$P" -I experiments/buzz-arrival/synthetic.py
"$P" -I experiments/buzz-arrival/test_arrival.py "$D/Supplement_data.csv" \
  --field "$D/TNO-2018-R10958.pdf" --details > "$D/frozen.log"
grep -Ev '^(early|forecast) ' "$D/frozen.log"
"$P" -I experiments/buzz-arrival/check.py "$D/Supplement_data.csv" \
  "$D/sheet.zip" "$D/frozen.log" "$D/clicks.zip"
```

No relabeling, randomness or code from other PRs is needed. Keep assertions
enabled. The programs check SHA-256 before parsing. The scorer alone
needs NumPy and, for the field check, pypdf. Replaying only the CSV
skips the location check and cannot validate the path exclusions.
The second program uses SciPy for numeric MAT elapsed times only.

Expect both synthetic checks to pass, `buzz_early` counts 3 and 9,
primary gains −.00605686 and −.00548650, and `verified` on 3,929
and 2,945 decisions with maximum difference below 10⁻⁹. To list the
70 and 130 cases where the increase hurt, select `forecast` lines
with nonzero column 6 and column 7 equal to zero.

| Line | Fields after the line name |
| --- | --- |
| `early` | B tag, B key, A key, buzz indicator, seconds from A start to B end, end by seven seconds |
| `hit` | B tag, B key, A key, A label, observed seconds, nominal seconds, distance still needed in metres under stress |
| `forecast` | B tag, decision ms since first UTC midnight, B key, A regular key, A buzz key (zero for continuing), B end indicator, B-only probability, context probability, updated probability |

Keys are the unnamed first column in `Supplement_data.csv`. The
first duplicate supplies the key. Rows describe marked intervals.
A missing mark never establishes silence.

## Positions and clocks

Use sw17_182a/b on 1–2 and sw17_186a/b on 5–6 July 2017.
[3S Table 3.7](../../SOURCES.md#s101t-paired-tag-times) identifies
separate wearers and joint on-animal windows 17:17:16–06:00:52
and 23:08:53–11:46:32 UTC. Take elapsed origins from the
[T-119 correction](../../theories/failed/buzz-peaks.md#which-buzzes-were-actually-in-the-past)
using [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
and [S101C](../../SOURCES.md#s101c-clock-comparison).

| Tag | Origin in seconds since midnight | Offset from attachment (s) | First position after attachment (s / m) | Largest step speed (m/s) | Missing positions |
| --- | ---: | ---: | --- | ---: | ---: |
| 182a | 60953 | −282 | 2338.2 / 2516 | 2.456 | 0 |
| 182b | 62236 | 0 | 1165.3 / 1393 | 1.778 | 0 |
| 186a | 61431 | 0 | 7050.8 / 7885 | 2.501 | 2 |
| 186b | 83338 | +5 | 2050.6 / 480 | 2.371 | 0 |

Start = origin + `sfromtot`. Starts agree with `GMTtime` to its
printed whole second, with fractions 0–0.9 s. This checks internal
consistency only. Round elapsed times and lengths separately to ms.
Of 2,930 rows discard 43 zero-length regular marks with no detected
clicks and 11 repeated intervals. Keep 2,182 regular trains and
694 buzzes. Reject within-tag overlaps (none here).

Measure horizontal steps as surface-point chords on a 6,371 km
sphere. The speed column uses steps over 0.1 s. Test every available
point against attachment and every consecutive pair against 10 m/s
plus 2 km total error. No failures. Unlocated regular marks 63242 and
63251 enter zero matched or delayed decisions. Missing geometry would
count as compatible. For sound paths subtract starting depth from
radius. With distance `d` in metres, lag `L` and B duration `T` in
seconds, the remaining shortfall is `d − 1600(L+2) − 2000 − 10(T+2)`.
A positive shortfall excludes arrival under those assumptions.
For the same links, a single additional clock shift increases lag in
one direction and decreases it in the other. Even an unbounded
constant shift can fit at most 2/3 and 6/9. Rebuilding links at
each of 41 small shifts is a separate check in `check.py`.

## The short comparison

Follow [#350](../../SOURCES.md#s385p-paired-search-comparisons).
For each B regular train choose the first A onset at least five
seconds into or after it. Call the onset `s`. Never try another onset.
Require B active five seconds earlier, A still active at `s+2`,
and follow-up through `s+7`. Use half-open marks throughout.

| Pair | B starts | Outside | No covered A | B ended by s−5 | Missing depth | A ≤2 s | End by s | End during guard | Live | Unmatched | Matched |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 182 | 826 | 230 | 1 | 396 | 0 | 5 | 16 | 0 | 178 | 51 | 127 |
| 186 | 1,356 | 226 | 2 | 773 | 12 | 8 | 35 | 11 | 289 | 83 | 206 |

Among 529 at risk at `s−5`, 467 survive the two-second guard. Group
by recipient, B age at `s+2` (cuts 15, 30, 60 and 120 s, equality
goes up) and floor of initial depth divided by 200 m. In a cell
with n buzzes and m regular onsets, give each label's ending rate
weight `nm/(n+m)`. Each of the 333 matched A and B marks occurs
once in this comparison. The target is a B end in `(s+2,s+7]`.

## Checking the forecasts

Here `s` is on a five-second UTC grid. A's regular train must have
started at least five seconds earlier. The first subsequent mark must
be a buzz starting in `(s,s+5]` lasting over two seconds, or the same
regular train must still be active at `s+5` for a control. At
`t = s+7+D` require B at least five seconds into an ongoing regular
train. Both starts must be inside joint coverage and both initial
depths finite. Require coverage through `t+5`. Score B's end in
`(t,t+5]`. D is 30 or 38 seconds on 182 or 186. Actual leads from
buzz onset to decision are 32–36.9 and 40–44.9 s. The test assumes
timely access to the annotations.

| Pair | Eligible B times before checks | Outside coverage | No qualifying A history | Other transition | Warnings | Continued | Distinct B trains warned / all |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 182 | 9,129 | 0 | 5,024 | 176 | 75 | 3,854 | 58 / 312 |
| 186 | 7,743 | 1 | 4,558 | 239 | 143 | 2,802 | 112 / 488 |

Each warning uses a distinct buzz. Require ≥30 warnings, ≥3 distinct
warned endings, ≥30 non-ending warnings and ≥30 controls per date.
A B train can supply multiple decisions. Fit both logistic models on
all eligible rows of the **opposite deployment**, using its means
and population standard deviations (set SD below 10⁻¹⁰ to 1).
Minimize summed logistic loss plus five times the sum of squared
slopes. Leave the intercept unpenalized.

- B alone uses log age in seconds, initial depth and pitch, whether
  the previous mark ended within five minutes, its log(1 + duration),
  mean vertical speed and buzz flag, and the number of buzz ends in
  that window. Zero-fill unavailable measurements with indicators
  for missing pitch and speed. Add hours since joint coverage began
  and indicators for no-sonar and active runs at t from S101T Table
  3.8. Scheduled runs do not establish exposure at the whale.
- Context adds the same behavioral features for A as of s and the
  absolute difference in starting depths. No ending summaries from
  either ongoing train enter the fit.
- Add .05 to context only for warnings, capped at one. Gain is
  context Brier minus updated Brier on warnings. For a constant
  increase `h`, the loss difference is quadratic between consecutive
  caps `1−p`. Check each segment on [0,1] including its minimum.

| B | Ends / warnings | B alone | Context | Updated |
| --- | ---: | ---: | ---: | ---: |
| 182a | 2/39 | .045188 | .045544 | .054233 |
| 182b | 3/36 | .060345 | .061477 | .064684 |
| 186a | 10/112 | .079107 | .078176 | .078219 |
| 186b | 3/31 | .193355 | .134812 | .159964 |

All-grid Brier including controls, in the order training mean,
B alone, context, updated, was .058964, .057102, .060417, .060532
on 182 and .102227, .168637, .154101, .154368 on 186. For 186b,
context predicted 32.33% against 3/31 warnings and 38.23% against
160/1,405 controls. Both depths fell in the training ranges for
75/75 and 5/143 warnings. The largest training depth when testing
186 was 819.7 m in either role.

## Timing challenges

| Check | 182 | 186 |
| --- | ---: | ---: |
| Primary gain | −.006057 | −.005487 |
| Drop each UTC hour with warnings | −.007161 to −.004913 | −.007361 to −.004251 |
| Drop each warned B train | −.007280 to −.005652 | −.006193 to −.004998 |
| Shifts reaching primary gain | 52/120 | 66/120 |
| D = 0, after recognition alone | −.005337 | −.000242 |
| D doubled | −.003479 | −.011428 |
| Before switch, t = s−5 | −.004195 | −.000369 |
| Local delays, retrospective | 5/71, −.005696 | 7/128, −.008696 |
| Fast measured opening bin | 5/65, −.004994 | 7/110, −.006875 |
| Same B train already ≥5 s old at s | 5/50, −.006110 | 7/37, +.004043 |
| Nominal arrival by t | 4/55, −.006071 | 12/112, −.004142 |

The three alternative fixed timings rebuild both folds and refit.
For shifts, move the a clock relative to b by ±5 through ±300 s
in steps of five, reversing sign with roles. Rebuild decisions
within coverage, preserving entire A histories and frozen fits.
Deletions also keep fits fixed. Shifts share observations and need
not preserve exposure or prey. The published plan required a
candidate to improve on both baselines and survive the timing and
hour checks on both dates.

Positions are for diagnostics only. Nominal arrival at B's estimated
train-start position was later than the decision for 20 and 31
warnings. One on each date ended in the target window, both after
nominal arrival. For local delays use the most recent mark on each
tag by s (≤300 s old), round travel time to the nearest second,
resample B and keep the original context fits. All 5 and 7 local
hits are distinct within date. Track estimates may use later fixes.

`check.py` links exact tag and millisecond start in S101B, recovering
all 12 early buzz hits and all 218 delayed warnings. After a partial
bin, 69 and 119 warnings had three full 500 ms bins inside the first
two seconds. At least one exceeded 10 Hz in 65 and 110. The other
6 and 24 openings had no such series. With S243C count detections in
four half-open bins starting at onset. Of 4,101 and 5,191 detections
in the windows, 71 and 133 openings had a bin with ≥6 detections,
2 and 9 had only lower counts, 2 and 1 had none. The corresponding
early totals were 144 and 327 detections. In active runs the first
two seconds overlapped on 1 and 4 early hits, 6 and 16 warnings,
and 0 and 2 delayed hits. Later totals never enter the forecast.
All 12 early B and all 18 delayed A/B hit trains passed the
[S299R regular-click screen](../../SOURCES.md#s299r-regular-search-trains).

The post hoc within-date comparison uses the short comparison's
age and depth bands for A at s and B at t. Match recipient and
run category at t. Use the same cell weights, now on repeated
decision times. There were 55 and 94 mixed cells covering 198 and
216 B trains. Leaving out each contributing hour gave +0.19 to
+2.61 and +0.86 to +4.16 percentage points. Include all clock
shifts, even though only 90 and 120 met the count floors. Repeating
before the switch gives 5/68 vs 80/1,383 and 17/111 vs 35/395.
For the same-train plus arrival subset, gains for recipients a/b
were −.013934 / +.001506 and +.011296 / −.012011.

## Independent calculation

The same analyst wrote `check.py` without importing the scorer.
It uses printed UTC seconds plus decimal elapsed fractions, partitions
B starts by consecutive A onsets, checks chords via haversines and
searches from A toward B on the grid. It refits by augmented least
squares, separately from the scorer's Newton equations. All 333
early keys and outcomes, 26 margins at printed precision and 6,874
decision keys, outcomes and forecasts agreed (largest probability
difference below 6 × 10⁻¹³ here). This checks arithmetic on the same
field records. Neither physical accuracy nor replication follows.
