# Does the next peak keep getting earlier or later?

26 December 2026 · @AlexandrYZ with OpenAI Codex · frozen before audio

After three steadily shortening or lengthening intervals, project one more
step of the same size. If the pace really drifts, that should beat holding
the newest interval fixed. If we selected jitter or a displaced final
arrival, extending the drift should hurt. This tests which prior-pace
forecast a future listener study should have to beat.

[Array pace](../../theories/current/array-pace.md) moved a median using
another train and [BOMBYX](../../theories/failed/bombyx.md) found repeating
the last gap hard to beat. We share no recordings with either or with
[#3377](https://github.com/DenisSergeevitch/whales2human/pull/3377), which
predicted empty windows from level. Here the distinguishing observation
is a smaller timing error than last-gap persistence on the same trends,
also beating the opposite step. See the [comparison guide](../../theories/current/chance-summary.md).

## Two independent recording periods

Use JASCO Applied Sciences via NOAA NCEI [S2184E](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada).
Only metadata, day labels and earlier studies seen. No fitting or development.
The [manifest](inputs.csv) fixes each UTC start and object generation.
Use channel 1 at 8 kHz only. Both periods are tests, reported separately.

| Station and recorder | Inclusive UTC screen | Positive dates | After exclusions from #3377 | Complete dates | Files |
| --- | --- | ---: | ---: | ---: | ---: |
| 6 AMAR370 | 2015-08-01 to 2016-06-20 | 234 | 83 | 82 | 656 |
| 4 AMAR511 | 2016-08-01 to 2017-06-30 | 277 | 113 | 113 | 904 |

Read fully dated YY,Mon,DD rows labelled 1 in ESRF_stn{6,4}_SpermWhale_Presence.csv.
SHA-256 in that order:

    6aab878dd7f05e5832213cabe1a5f0faf2dc56e06faef4e3c0e064e5c6377dc2
    62c218ea6ff9741714cc3e18169af4903f07aa369ba44e241c4ed222214a11da

Remove all 416 dates at any station in the
[inputs and extra lists](https://github.com/AlexandrYZ/whales2human/tree/339795d23c78f954a7c69019f5261c5ecc4df964/experiments/fade-warning).
Take the first file by name starting in each UTC hour 01,04,07,10,13,16,19,22.
Require all eight and at least 2,359,296 bytes each. Hash that many bytes
from offset zero, decode samples 0 through 959999. Stop on version, rate,
length or duplicate PCM problems. No replacements. No midnight crossings.
Hold all views of a date together. No corresponding file located in main
or open PR descriptions. Other stations studied on regional dates and
individual animals could recur. Public archive outside the launch split,
no exclusive reservation. Mark all selected dates used after this run.

The retrospective day screen can include later sound. It identifies
neither species at a peak nor direct paths. A single receiver cannot
separate echoes, machinery or multiple sources. No assigned caller,
recipient, hearing, absence of calls or animal response is tested.

## Fixed rules

1. Reuse the [#3377 detector](https://github.com/AlexandrYZ/whales2human/blob/339795d23c78f954a7c69019f5261c5ecc4df964/experiments/fade-warning/plan.md).
   From zero group mono full-scale float64 into 60,000 nonoverlapping
   16-sample frames (2 ms). Sum squared magnitudes of unscaled rectangular
   DFT bins 4 through 7, floor at 1e-24, take 10 log10. In frames 1050
   through 59949 require a unique raw dB maximum over ±50 frames and
   at least 9 dB above the median dB in the two whole seconds before
   the frame's one-second block. No adjustments to clocks.
2. For every four consecutive marks a,b,c,d, in order exclude any absolute
   sample ≥0.98 from a through d+50 inclusive, then irregular histories
   (gaps x=b−a, y=c−b, z=d−c outside 175–500 frames or max >1.25 min),
   then those without x<y<z or x>y>z, then d+650>59949. Keep overlapping
   histories. At the end of frame d+50 predict the next marked gap
   **z+(z−x)/2**. Hold half frames exactly. Compare z, the median y
   and the reversed step z−(z−x)/2 on the same cases.
3. For each guess take absolute error in ms capped at 100 ms. Use the
   first further mark through d+650 inclusive, even if early. Charge
   100 ms to all if none occurs. All guesses are ≤550 frames, so no
   later mark could help. Also count hits within 20 ms inclusive. Emit
   every case including misses, by file and frame, and counts by date.
4. Primary gain = loss of z minus loss of extension, averaged over cases
   within each UTC ISO week then equally across represented weeks per
   recorder. Report the other contrasts likewise. Resample whole weeks
   with replacement 10,000 times (sorted weeks, reset NumPy default_rng(370)
   per recorder, linear 2.5 and 97.5 percentiles of means). Omit each week
   in turn. Report shortening and lengthening separately with the same
   weighting. As a guard against overlapping histories repeat primary
   scoring greedily keeping the first eligible history per file and then
   the next with a beyond the last kept d+650, iterating to file end.
5. Require ≥100 forecasts and ≥10 weeks on each recorder. Support requires
   ≥2 ms primary gain (one frame) on both, both lower limits above zero,
   all week omissions positive, and positive gains against median and
   reversal and in the nonoverlap guard on each. With coverage, retire
   the two-recorder prediction if either primary upper limit is below
   2 ms. Otherwise inconclusive. No tuning. Next, separate direct paths
   on fresh synchronized arrays to test whether reception drives errors.

Run from the root with an external DIR. Verify the decisive decisions
and errors by a second implementation from waveform samples.

    python3 -I experiments/next-gap-trend/fetch.py DIR
    python3 -I experiments/next-gap-trend/score.py DIR
    python3 -I experiments/next-gap-trend/check.py DIR
