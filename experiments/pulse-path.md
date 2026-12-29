# Can the first arrival predict a second pulse?

[T-85](https://github.com/DenisSergeevitch/whales2human/pull/85) · @khakhulin with OpenAI Codex · [Plan and decision history](pulse-path-plan.md) · [Replay](#replay)

**On one new recording date, the first arrival helped predict where to
look for an inverted copy.** All four hydrophones matched in 41.8% of forecasts,
vs 10.7% with the same gap at every sensor and 28.3% with timing from
other events. We required three dates. Only one of six had enough
forecasts. The test is **inconclusive**.

We tested a possible explanation for the [two-tag discrepancy](../discoveries/pulse-views.md).
In a [specific example](#can-one-gap-fit-all-four-sensors) an estimator
finds different gaps a fraction of a meter apart. The difference is small.
Neither this example nor the new test explains the 1.37 ms disagreement
in the earlier tags. The [turn forecast](../theories/failed/pulse-turn-5s.md)
remains retired.

The [stereo decay follow-up](stereo-ringdown/README.md) used S07 and tested
an early-only waveform forecast. It was inconclusive after poor recovery of
planted late pulses.

[WhaleSonic, Rychen et al.](../SOURCES.md#s09-whalesonic) recorded mixed
sources in Norway. Logs mention sperm whales. No species or individual
is assigned to these events. A single click can reach several buoys.
Dates are the comparison units. The data contain no identified listener
or movement outcome here. All 21 dates below have now been used.

## Why try an echo model?

An underwater click and its reflection at a flat water surface can look
like two pulses. The reflected pressure wave should be inverted. On the
four sensors of each [WhaleSonic buoy](../SOURCES.md#s09-whalesonic), a
copy arriving from above should also lag the original more on the three
lower sensors than on the top one. Two pulses following the same path
from a stationary source should have almost the same gap on all four.

Use a distant source and an upright regular tetrahedron. Write `L` for
the gap at the top, `h` for nominal receiver depth, `H` for array height,
`v` for sound speed and `θ` for source elevation below horizontal.
Reflection gives approximately `L = 2 h sin(θ) / v`. The extra gap at
the lower sensors should be `p = H L / h`. For the first pulse the
lower sensors should hear it earlier than the top by about half this
amount. The sign matters. A source above the array or a misidentified
first arrival can break the prediction.

The HDF5 files list a 0.50 m edge. That scale fit the pilot poorly.
For a plane wave crossing a regular tetrahedron, subtract the mean of
the four arrival times from each time. Their Euclidean norm times √2
is the edge length divided by sound speed. Assuming 1,450 m/s, the
median inferred length on the pilot was 0.3814 m. Keep 0.50 m as the
nominal comparison and use **0.38 m** as an empirical scale for prediction.
The effective height is the edge times √(2/3). Mounting geometry, timing
and matching errors remain possible. We cannot calibrate the instrument
itself from this calculation.

## Why the first rule failed

After a January 11 pilot, use the first three minutes of each of five
other recordings. On Top select a strong pulse and a copy 1–7 ms away.
Require an inverted match of magnitude ≥0.80. Locate each arrival on
each side independently, without using the predicted shift. Score the
absolute error in the average side gap minus Top, in microseconds.
Lower is better. The [plan](pulse-path-plan.md) records pilot alternatives,
a rejected geometry screen and the thresholds fixed before evaluation.

| Recording date | B pairs | B zero | B echo | D pairs | D zero | D echo |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2023-12-15 | 237 | 27.36 | 5.97 | 95 | 43.26 | 25.44 |
| 2023-12-22 | 17 | 9.22 | 45.60 | 13 | 25.64 | 36.26 |
| 2023-12-24 | 107 | 8.32 | 58.84 | 143 | 10.89 | 127.32 |
| 2023-12-29 | 123 | 27.72 | 31.93 | 100 | 59.83 | 34.73 |
| 2024-01-01 | 86 | 44.69 | 11.80 | 44 | 50.15 | 27.08 |
| **Equal dates** | **570** | **23.46** | **30.83** | **395** | **37.95** | **50.17** |

- B at 19.1 m and D at 9.6 m supplied 6,521 and 5,158 anchors.
  Of 2,496 and 2,522 strong repeat candidates of either sign, 1,366
  and 1,385 passed the first-arrival screen. Of 873 and 833 inverted
  candidates among those, 303 and 438 lacked a clean second match.
  These counts describe the detector. They are not numbers of whales.
- The nominal model lost too (44.06 and 71.53 µs). Cyclically shifting
  the calibrated predictions gave 37.18 and 57.27. Reversing sign gave
  68.72 and 114.68. Swapping depths gave 75.89 and 41.96. A median
  prediction gave 27.39 and 43.62. At a relaxed 0.55 similarity the
  calibrated model still lost (36.12 vs 20.71 and 62.12 vs 31.90).
- Omitting one date moved the estimated savings from −17.43 to +3.42 µs
  on B and −21.54 to +13.84 on D. Removing December 24 alone reversed
  the result on both. On the four dates with ≥10 matches of each sign,
  savings on B and D were −0.11 and −12.61 µs for inverted repeats,
  −27.32 and −89.81 for same-sign repeats.
- Scoring inverted copies without selecting the second side pulse gave
  conflicting results too. Mean similarity at the echo time vs zero was
  0.559 vs 0.604 on B and 0.584 vs 0.425 on D. All five dates are spent.
- Using one side alone or dropping any one side left the echo model
  worse by 7.36–7.87 µs on B and 11.37–13.26 µs on D. The D baseline
  is 37.95496 µs. The plan rounded the printed 37.955 to 37.96.

## Predicting the lower sensors after a repeat on Top

Next, keep the Top pair and the lower sensors' **first** arrivals.
Let u be the mean of those first arrival times minus the Top time.
Use the echo shift p when |2u + p| ≤ 2 samples, otherwise use zero.
The test asks which prediction better locates an inverted copy on
each lower sensor. Search ±2 samples, take the largest signed normalized
dot product with its inverted first waveform, then average the three.
No minimum similarity to count the outcome. This is a spatial prediction.
Top already contains the repeat.

On nine new dates we required ≥10 predictions on each recorder per date.
With equal weight for A (10.2 m) and C (19.4 m), then for dates,
**0.7664 vs 0.7277** missed the required gain of 0.050 over both fixed
rules. Higher is better. The choice was inconclusive. No retuning.

| Date | A forecasts | C forecasts | Unchanged | Echo | First arrival decides |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2023-11-30 | 10 | 364 | .7720 | .2752 | .7724 |
| 2023-12-07 | 36 | 26 | .6704 | .5712 | .7310 |
| 2023-12-11 | 46 | 12 | .6187 | .5228 | .6818 |
| 2023-12-18 | 151 | 79 | .5993 | .6863 | .7751 |
| 2023-12-19 | 40 | 23 | .7215 | .5106 | .7368 |
| 2023-12-28 | 353 | 66 | .8335 | .2446 | .8336 |
| 2024-01-02 | 19 | 12 | .7978 | .3971 | .7965 |
| 2024-01-04 | 44 | 56 | .8082 | .4512 | .8042 |
| 2024-01-08, excluded | 2 | 8 | .7711 | .3446 | .7711 |
| **Eight dates** | **699** | **638** | **.7277** | **.4574** | **.7664** |

- On all nine dates, A and C had 9,241 and 11,068 anchors, 919 and
  1,407 strong inverted pairs and 701 and 646 first matches. On the
  eight eligible dates, 171 A and 120 C predictions used p. The rule
  beat unchanged by .0524 on A and .0251 on C. Gains on the individual
  sensors ranged from .0203 to .0547. Omitting a date left gains of
  .0192–.0449. December 18 mattered most.
- Reversing the elevation sign gave .7166, swapping depths .7436 and
  rotating decisions .6923. After scoring we rotated within half-ms
  Top gap bins on each recorder and date. Only 472/1,337 predictions
  shared a bin with the opposite decision. This gave .7418. Picking
  the better fixed rule in hindsight per bin gave .7608. Restricting
  to gaps ≥1.50 ms to avoid any first-search overlap with the target
  left 1,090 forecasts and .7514 vs .7113 unchanged and .3625 echo.
- In the subset with two clean matches, timing error fell from 11.46
  to 8.89 µs on A (470 pairs) and rose from 9.19 to 10.39 on C (544).
  Always echo gave 95.19 and 42.39. These are secondary checks.
- On December 7 A, Top sample 5529118, the first offsets were +5,
  −18 and +5 samples. The rule predicted 7 extra samples at a Top gap
  of 218. Observed changes were 6, 7, 7. Similarity rose from −.260
  to .851. **Miss** on that same buoy at 1928438, a 175-sample gap
  predicted 5 extra samples. Changes were 1, 1, 2. Score fell from
  .884 to .744.

## Predicting before any repeat

The final [locked test](pulse-path-plan.md#lock-before-the-six-date-test)
used the first sound alone. We estimate the Top gap as −2u h / H.
Issue a forecast only from 2.00 through 6.50 ms. Search ±0.50 ms around
that value. At each possible Top gap, add the geometry shift to the
other channels. Count one hit if **all four** match inverted copies
of their own first pulse at similarity ≥.65 for one common choice of
Top gap. The score uses the weakest channel. Prediction uses samples
through +65. The earliest target starts at +79. The causal filter and
initial noise estimate permit this ordering.

| Date | Recorder | Triggers | First matches | Forecasts | Hits | Unchanged | Opposite shift | Same polarity |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2023-12-01 | A | 2,317 | 1,595 | 76 | 26 | 7 | 1 | 30 |
| 2023-12-01 | B | 1,139 | 759 | 379 | 187 | 46 | 7 | 130 |
| 2023-12-03 | C | 1,697 | 525 | 6 | 4 | 0 | 2 | 2 |
| 2023-12-10 | A, B | 987 | 116 | 0 | — | — | — | — |
| 2023-12-14 | A, B | 132 | 28 | 0 | — | — | — | — |
| 2023-12-21 | A, B | 34 | 28 | 1 | 0 | 0 | 0 | 0 |
| 2024-01-05 | A, B | 130 | 35 | 0 | — | — | — | — |

Of 6,436 triggers, 3,086 matched the first pulse on all sides and
462 qualified for prediction. Only December 1 met the ten-forecast
minimum per recorder. December 3 lacked A and the B top channel, so
we used the only complete array, C. A zero in the forecast column means the procedure abstained.
It cannot establish silence.

For December 1, weight the two recorders equally. Opposite shift gave
1.6%. Same polarity gave **36.9%**, even beating inverted on A.
Oscillating pressure can match either sign at nearby lags. Reassigning
the forecast windows by all nonzero rotations within recorder gave
29.8% on A and 26.9% on B. No estimate of between-date stability is
possible. At .50 and .75 thresholds the predicted vs unchanged rates
were 67.3% vs 32.8% and 25.6% vs 0.3%. Mean best weakest-channel
similarity was .587 vs .410. At A sample 1903426 the predicted
window centered on 4.38 ms missed (.462), while unchanged scored .668.

**Exploratory replay.** On all 29 earlier slices there were 31,564
triggers, 13,691 first matches and 2,452 predictions. Seventeen files
on 11 dates supplied ≥10 each, 2,432 total. Hit rates averaged 24.0%
vs 5.6% unchanged, 2.5% opposite, 19.6% same polarity and 17.7% rotated.
The advantage over unchanged ranged from 14.7 to 20.7 percentage points
when omitting each date. It reversed on December 24 (3.2% vs 8.5%).
The ten files used to develop the trigger were November 30 C, December
15 B and D, 18 A and C, 22 B, 24 D, 28 A, January 2 A and 11 B.
All earlier dates had already been examined. This cannot supply the missing independent dates.

## Can one gap fit all four sensors?

**Exploratory stress test.** Give the unchanged gap every 1–7 ms delay,
either sign and ±20 µs of independent adjustment on each sensor. Take
each sensor's best absolute match within that tolerance, then the worst
of the four. Maximize that minimum over the common gap. Use the same
60-sample templates in the original band and a broader 2–35 kHz band.
Keep the predicted hit at its original lags and polarity. Require ≥.75
on both bands vs <.65 for the best common gap in both. Locate the second
arrival independently on each side. Require all three gap changes ≥5
samples and within 2 samples of the predicted increase.

| Set | Forecasts | Hits | Strong on both bands | Common gap below .65 | Independent timing agrees | Still clear at 1 µs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Six dates | 462 | 217 | 114 | 1 | 1 | **0** |
| Earlier 15 dates | 2,452 | 559 | 212 | 8 | 5 | **4** |

The December 1 example narrowly passed. We then let the common gap
move in 1 µs steps via polyphase interpolation of the filtered samples,
with the original templates and the same tolerance. Two cases fell
short. The table lists **every** case that passed at the recorded
10 µs spacing. Use the weaker band for the prediction, the stronger
for the alternative. Dates run from December 2023 to January 2024.

| Date, buoy | Top sample | Top gap, samples | Predicted extra | Three changes, samples | Prediction | Common 10 µs | Common 1 µs |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| Dec 1 B | 4460494 | 317 | 5 | 5, 5, 5 | .796 | .623 | **.750** |
| Dec 18 A | 16340935 | 257 | 8 | 9, 8, 8 | .770 | .493 | .496 |
| Dec 29 B | 12878140 | 371 | 6 | 7, 6, 6 | .791 | .621 | .630 |
| Dec 29 D | 2503205 | 328 | 11 | 11, 12, 11 | .836 | .641 | .643 |
| Jan 1 D | 6688078 | 191 | 6 | 5, 6, 6 | .752 | .649 | **.717** |
| Jan 1 D | 10844918 | 262 | 8 | 8, 8, 9 | .871 | .555 | .558 |

**Check Dec 18 A by hand.** First offsets from Top were 0, +7, −19
samples. Their mean −4 predicts a 263-sample Top gap with the stated
depth and scale. The best match was at 257, inside ±50. This predicts
8 extra samples below. The second offsets were +9, +15, −11. Subtract
the first offsets to get +9, +8, +8. So the four measured gaps were
**2.57, 2.66, 2.65 and 2.65 ms**. The best common gap still scored only
.496. This is a specific limit on reading one measured interval as
universal. This file helped develop the method.

**Check Dec 1 B as a warning.** The first offsets +12, −14, −5 give
an expected gap of 287 samples. The winning gap was 317. Second offsets
+17, −9, 0 give the expected five-sample increase exactly. Yet the
common gap attained .750 on the finer grid. A perfect match in rounded
offsets alone does not rule it out.

The timing differences in the four remaining examples are 0.06–0.12 ms.
Noise, overlapping sources, waveform changes with direction, array tilt
and other paths remain alternatives. A high score does not identify a
reflector. To test transfer, freeze this comparison on new, independently
localized and species-labeled recordings with measured array orientation.
For the original turn question we still need synchronized recordings of
the actual calls and blind pulse marks.

## Replay

Use Python 3.12, curl and an external data folder. The full replay
requires about 11.52 GB of decoded pressure samples on disk. The three
stages can run separately. The last command reuses the earlier inputs.

```sh
D="$HOME/whales2human-inputs"
mkdir -p "$D"
python3.12 -m venv "$D/path-env"
P="$D/path-env/bin/python"
"$P" -m pip install numpy==2.3.5 scipy==1.17.0 h5py==3.16.0
export OPENBLAS_NUM_THREADS=1
"$P" -I experiments/pulse_path.py "$D/Norway" --pilot --download --details > "$D/pilot.txt"
"$P" -I experiments/pulse_path.py "$D/Norway" --download --details > "$D/five.txt"
"$P" -I experiments/pulse_direction.py "$D/Norway" --download --details > "$D/direction.txt"
"$P" -I experiments/pulse_early.py "$D/Norway" --download --details --challenge > "$D/early.txt"
"$P" -I experiments/pulse_early.py "$D/Norway" --details --challenge --reuse > "$D/reuse.txt"
grep '^case ' "$D/early.txt" "$D/reuse.txt"
```

[Timing](pulse_path.sha256), [direction](pulse_direction.sha256) and
[early](pulse_early.sha256) manifests give exact filenames, buoys and
SHA-256 over decoded C-order little-endian float32 samples, no header.
The [reader](lead_download.py) from [#87](https://github.com/DenisSergeevitch/whales2human/pull/87)
fetches ranges from [S09](../SOURCES.md#s09-whalesonic). For offline
use save YYYY-MM-DDB.npy (replace B with the recorder letter) as a
4 × 18,000,000 array, first 180 seconds of
`recorders/Rec-B/channels/Tetra-{Top,A,B,C}` in this order, replacing
the recorder as needed. Omit `--download`. No manual pulse selections.

Indices start at zero. Each sample is 10 µs. In the early reports
`early` gives the Top sample, first side offsets, forecast center,
winning gap, predicted increase, four scores in table order and hit.
`case` gives Top sample, winning gap, increase, first and second offsets
and paired scores (prediction, best common gap, finer grid), original
then wider band in each pair. Expect one case and five on replay.
A separate calculation using direct-form filtering, sliding windows
and explicit rotations reproduced the sample matches and scores.
Explicit interpolation by zero insertion and convolution recovered
all six finer-grid comparisons. These checks reuse the same recordings.
