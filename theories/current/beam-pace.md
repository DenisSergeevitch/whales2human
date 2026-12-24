# Does a sudden level rise predict a faster return?

**Inconclusive.** Only 19 of 480 forecasts changed. Shortening
the predicted interval helped slightly, but repeating the last
interval was better. The two most influential successes followed
a single pulse. Neither animal identity nor hearing is known.

[T02](array-pace.md) · @vezmenov · [#423](https://github.com/DenisSergeevitch/whales2human/pull/423)
· [Decisions](../../experiments/beam-pace-plan.md)
· [Replay](../../experiments/README.md#level-and-pace)
· [511 screened CCES rows](../../experiments/beam-trials.csv)
· [Recount without audio](../../experiments/README.md#recount-the-480-cces-forecasts)

## A level change, then a different train's next interval

A source turning toward a shared target might precede faster
clicks on a second path. Received level can change just because
the source turns relative to the sensor. An echo, masking or two
unrelated animals in the same scene can also produce a pair.

At B's fourth pulse plus 50 ms require an A history ending 50
to 1,250 ms before B's last pulse. Pick the most recent eligible
one, before the waveform test. Both histories need three
0.30–1.40 s gaps, longest at most 1.5 times shortest, consistent
polarity, no clipped windows and separate interchannel delays.
Require ≥30 ms between all cross-path arrivals. Veto three
matching offsets or a common stretch within 2% as in
[#415](https://github.com/DenisSergeevitch/whales2human/pull/415).
The next B detection within 1.5 s must be unambiguous. Count
returns already underway and unresolved cases separately.

For each history take the strongest 3–10 ms peak of the mean
absolute autocorrelation across four clicks, normalized separately
at zero lag. Use 8 ms before to 20 ms after the arrival and
26 µs Gaussian smoothing. Require the two sensors to agree
within .20 ms for each train and the two trains to differ by
at least .50 ms at each sensor. This checks waveform structure,
without revising the labels using the outcome. Surface paths
and aspect can change these peaks for a single animal.

Shared predicts B's last gap plus one eighth of each train's
change from first gap to second. A rise of ≥6 dB over the
previous three levels on **both** sensors shortens that
forecast by 2% of B's last gap. Compare also to Last, B's
median, the opposite adjustment, B's own rise, the rise one
click earlier on A, adjusting Last directly and always
shortening Shared. Score mean absolute error in ms, averaging
within date then equally across dates. Require ≥10 warnings
and ≥10 controls each on three or more dates across two
drifts, saving ≥1 ms over Shared, beating all controls and
surviving date and drift omissions, unfavorable assignments
and 999 within-file circular shifts (tail ≤.05).

## Can the detector distinguish the published examples?

[Poupard et al.](../../SOURCES.md#s2bm-bombyx)
describe a single whale in clip 1 and two in clip 2. I reviewed
both clips in [#421](https://github.com/DenisSergeevitch/whales2human/pull/421#issuecomment-7897338917).
That work tests two successive timing changes. Use its
initial detector settings here, tracking without preassigned
centers. Take the first 20 s for calibration. Of 52 and 150
stereo detections, 38 and 118 yielded regular histories.

- Clip 1 had 11 histories with time coverage and no qualifying
  pair. A single negative control cannot exclude false splits.
- Clip 2 lost one clipped history and 37 to coverage, seven
  without A. 72 returns and one unresolved before waveform
  testing, **56 and one** after. Refiltering both sensors at
  6–18 kHz with zero phase gives 80/83 distinct arrival lags
  within 25 µs, all nine on 45 trials. Shared 70.345 vs Last
  68.251 ms. No warnings. Close arrivals can interfere, e.g.
  at 26.449–26.454 s one path may mask the other.

[Whalesafari Andenes](../../SOURCES.md#s382b-bleik-stereo)
recorded the 2011 encounter. Use usual-click periods from
Cosentino et al., outside the clang study in
[#382](https://github.com/DenisSergeevitch/whales2human/pull/382).
A large fraction of matched peaks in the first 300 s were at
zero lag with reversed polarity. Exclude all exact zero lags
in this recording as possible interference. The pilot and
both further sections had no pair even before waveform testing.

| File seconds | Peaks | Matched | Zero delay | Kept | Regular histories |
|---|---:|---:|---:|---:|---:|
| 0–300 | 1,873 | 216 | 171 | 45 | 0 |
| 300–3,300 | 23,861 | 2,110 | 1,623 | 487 | 2 |
| 6,000–8,400 | 15,343 | 1,316 | 964 | 352 | 4 |

## Separate CCES survey

Use [NOAA](../../SOURCES.md#s279a-california-current-audio),
[Simonis et al.](../../SOURCES.md#s279r-california-current-field-methods)
and [Adrift](../../SOURCES.md#s285a-adrift-markers). Select
all 102 files with 25–49 Pm marks in minute one on drifts 4
and 17 outside [#279](https://github.com/DenisSergeevitch/whales2human/pull/279)
and #415. B anchors in minute two only. Both deployments
used recorder SM3M #3. Selection informed by the other studies,
no common file. A Pm mark somewhere in a file cannot validate
individual clicks. Adjacent forecasts can reuse histories.

Among 16,984 regular histories, 426 had clipping, 8,336
failed time coverage and 4,131 lacked A. Of the rest, 38 had
already started, 226 were missing, 96 had competing returns
and 14 returned with clipping. This left 3,717 with scores,
including 135 warnings, across 16 dates. Before requiring
the within-click test Shared 101.221 → 101.290 ms, Last
100.748 ms. Both drifts lost. After it, 3 underway, 18
missing, 9 competing, 1 clipped and **480 scored on 12 dates**
in 39 files. Day totals before and after the test follow.

| UTC 2018 | Files | Before | After | Warned | Helped | Last | Shared | Shorten |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Jul 31 | 1 | 133 | 8 | 0 | 0 | 8.336 | 6.300 | 6.300 |
| Aug 01 | 3 | 374 | 45 | 1 | 1 | 73.121 | 74.255 | 73.923 |
| Aug 09 | 1 | 18 | 2 | 0 | 0 | 12.948 | 12.416 | 12.416 |
| Aug 10 | 15 | 734 | 94 | 7 | 3 | 50.218 | 48.903 | 48.986 |
| Aug 11 | 3 | 0 | 0 | 0 | – | – | – | – |
| Aug 12 | 9 | 581 | 127 | 5 | 3 | 37.554 | 38.062 | 38.013 |
| Aug 15 | 3 | 0 | 0 | 0 | – | – | – | – |
| Aug 16 | 1 | 0 | 0 | 0 | – | – | – | – |
| Aug 17 | 1 | 0 | 0 | 0 | – | – | – | – |
| Aug 18 | 3 | 11 | 0 | 0 | – | – | – | – |
| Oct 03 | 2 | 0 | 0 | 0 | – | – | – | – |
| Oct 08 | 1 | 2 | 0 | 0 | – | – | – | – |
| Nov 07 | 6 | 95 | 10 | 0 | 0 | 187.710 | 194.115 | 194.115 |
| Nov 09 | 16 | 318 | 14 | 2 | 2 | 43.013 | 42.623 | 40.928 |
| Nov 10 | 12 | 275 | 14 | 0 | 0 | 41.318 | 39.981 | 39.981 |
| Nov 11 | 1 | 24 | 3 | 0 | 0 | 257.514 | 262.019 | 262.019 |
| Nov 12 | 2 | 253 | 0 | 0 | – | – | – | – |
| Nov 13 | 1 | 86 | 1 | 0 | 0 | 62.531 | 58.138 | 58.138 |
| Nov 14 | 10 | 665 | 147 | 4 | 3 | 60.311 | 62.026 | 61.886 |
| Nov 15 | 10 | 87 | 15 | 0 | 0 | 87.606 | 89.480 | 89.480 |
| Nov 16 | 1 | 61 | 0 | 0 | – | – | – | – |
| Date mean | 102 | 3,717 | 480 | 19 | 12 | 76.848 | 77.360 | 77.182 |

- Seven warnings hurt. Neither 1 ms nor the coverage threshold
  was met. On 10 August at 05:00 the forecast for B at sample
  9,427,266 (96 kHz) followed A at 9,389,244. Error rose
  8.285 → 24.079 ms. The next warning there helped.
- Other errors in ms were median 83.864, opposite 77.573, B
  rise 77.599, earlier A 77.549, always shorten 81.790.
  Shortening **Last** on warnings gave 76.665. This secondary
  gain of .184 ms also misses the target. Weighting individual
  cases gave 56.769 → 56.649 vs 56.137 repeating.
- Saved .060 ms on drift 4 and .262 on drift 17. Omit one date
  and the saving ranged from .040 to .202. Allow every unresolved
  return in either direction by its possible absolute error
  change (2% of Last if warned, zero otherwise). Include those
  returns in date counts. The saving ranges from .062 to .254 ms.
  This bound cannot address incorrectly assigned histories.
- All eight dates outside both earlier studies (Jul 31, Aug 11,
  15, 17, Oct 3, 8, Nov 11, 15) gave a combined 26 scores,
  **zero warnings**. Thus no independent date test of the cue.
- In the primary score 31/999 circular shifts of the warning
  sequence within file met or beat the gain (tail .032 with
  the observation). On 9 November at 11:52 both improvements
  followed A at sample 9,518,860. This single trigger gave
  1.696 ms of improvement on that date. Keeping the first
  issue per A including unresolved cases, 422 scores with 16
  warnings gave 73.457 → 73.325 vs Last 73.126. Tail .061.
  The unfavorable bound now reaches −.00017 ms.
- The separate native comparison agreed on 1,559 of 1,657
  distinct pulse delays. Requiring all nine gives 388 scores
  with 15 warnings. 59.339 → 59.176 vs Last 57.439. Tail .072.
  Both restrictions are exploratory. Each rotation preserves
  the warning count per file but can break dependence between
  successive alerts and does not model assignment uncertainty.

## Busier recordings reverse the direction

After seeing those results, apply the same rule to the 117
files with ≥50 Pm marks in minute one previously scored for
a different outcome in #415. This is a challenge on known
recordings from the same deployments. Use the same clipping
and timing rules as for the 102, without pooling samples.

- 35,330 regular histories. Drop 2,101 for clipping, 16,758 for
  coverage and 5,130 without A. 74 underway, 318 missing, 258
  competing, 108 clipped returns. On 10,583 scores before the
  waveform check, 78.174 → 78.492 ms.
- The check left 12 underway, 38 missing, 28 competing, 8
  clipped and 1,469 scored in 71 files on ten dates. Of the
  38 warnings, **13 helped and 25 hurt**. Shared 67.100 →
  67.157 ms vs Last 67.058 and adjusted Last 67.128.
  Rotation tail .850. Both drifts lost. Savings stayed negative
  after dropping any date (−.071 to −.046 ms) and even at the
  favorable unresolved bound (−.042 ms, including one date with
  only an unresolved case). Pooling events gave 52.942 → 53.027.
- By date the helped/warned counts were 0/2 on 1 August, 1/1
  on 10 August, 0/1 on 12 August, 5/14 on 10 November, 5/15 on
  12 November and 2/5 on 14 November. The remaining dates had no
  scored warnings. Neither drift had three dates meeting the
  two minima. The only two such dates both lost.
- First issue per A, 33 warnings on 1,248 scores, 67.356 →
  67.408 ms. 5,037/5,136 distinct lags agreed at native rate.
  With all nine verified, 35 warnings on 1,361 scores, 45.407 →
  45.482 ms.

An independent calculation reconstructed groups, warnings,
returns and errors from the pulse lists, sharing the initial
detector. A fresh environment reproduced the first two studies'
trial and verification logs byte for byte with new BOMBYX
downloads and the retained verified Bleik WAV. CCES had one
detection run per file, plus native waveform checks and
the independent calculation. This evidence does not justify
using the adjustment. Test a new pair with known identities,
matched received levels on the recipient tag and separate
measurements of both animals' orientation.
