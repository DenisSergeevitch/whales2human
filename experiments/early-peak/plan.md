# Does an early peak replace the old beat?

27 December 2026 · @AlexandrYZ with OpenAI Codex · before reading test audio

A short new gap could be the start of faster clicking. Or a second source,
echo or noise could have interrupted the detector's view of a continuing
rhythm. Predict that keeping the original beat locates the **first** further
peak more often than repeating the short gap or restarting the old period.

[Skipping beats](../../theories/failed/ticks.md) lost to the last gap on
labelled calls. [#3397](https://github.com/DenisSergeevitch/whales2human/pull/3397)
tested a gradual trend. We share no test recordings with either. Here,
after an abrupt early arrival, a surplus at the original time on **both**
sides of half a period would distinguish preserved phase from simply
preferring the shorter forecast. See also [#303](../../theories/failed/phase-witness.md)
on uncertain intervening marks and the [comparison guide](../../theories/current/chance-summary.md).

## Two tests, no fitting

JASCO Applied Sciences via NOAA NCEI [S2184E](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada).
Only archive metadata, daily labels and earlier work inspected. Public
recordings outside the launch and blinded batches. [Inputs](inputs.csv)
fix all UTC starts and object generations, mono 8 kHz, no clock adjustment.

| Station, recorder | Inclusive UTC dates | Positive days | After #3377 and #3397 | After station 8 | Files |
| --- | --- | ---: | ---: | ---: | ---: |
| 4 AMAR373 | 2015-08-01 to 2016-06-22 | 224 | 15 | 10 | 480 |
| 6 AMAR508 | 2016-08-01 to 2017-07-22 | 257 | 28 | 21 | 1008 |

Use fully dated YY,Mon,DD rows marked 1 in ESRF_stn{4,6}_SpermWhale_Presence.csv
(SHA-256 in order below). This retrospective screen can use later sound.
No S2184E entry in the [fault list](../../tools/known-faults.md).

    62c218ea6ff9741714cc3e18169af4903f07aa369ba44e241c4ed222214a11da
    6aab878dd7f05e5832213cabe1a5f0faf2dc56e06faef4e3c0e064e5c6377dc2

Drop the union of 611 UTC dates from [#3377 inputs and extra](https://github.com/AlexandrYZ/whales2human/tree/339795d23c78f954a7c69019f5261c5ecc4df964/experiments/fade-warning)
and [#3397](https://github.com/AlexandrYZ/whales2human/blob/cb897dcc3edc82959f42d02a467763c3461042f9/experiments/next-gap-trend/inputs.csv),
then dates in the concurrent [station 8 list](https://github.com/AlexandrYZ/whales2human/blob/ba1b3a08a337d97f414fb3ad0b7b3761efcd9d9b/experiments/secondary-delay/inputs.csv).
Take the first two files by name starting each UTC hour, requiring all 48
at least 2,359,296 bytes each. Hash that many bytes from offset zero and
decode the first 960,000 samples. Stop on version, rate, length or duplicate
PCM errors. No substitutions or midnight crossings. Treat all views of a
date together and mark all dates spent. Regional dates can recur in other
studies, including offshore air-gun work. No unique animals assumed.
A single sensor cannot assign species at a peak, separate paths or establish
caller, recipient or hearing. This audit tests a timing baseline under
clutter. No listener or translation check can pass here.

## One guess per rule

1. Copy the [#3377 detector](https://github.com/AlexandrYZ/whales2human/blob/339795d23c78f954a7c69019f5261c5ecc4df964/experiments/fade-warning/plan.md).
   From sample zero use nonoverlapping 16-sample frames (2 ms). On full-scale
   float64 take 10 log10 of summed squared magnitudes of unscaled rectangular
   DFT bins 4 through 7, flooring the sum at 1e-24. Mark frames 1050–59949
   inclusive if unique maximum dB over ±50 frames and at least 9 dB above
   median dB of the two complete seconds preceding the frame's one-second block.
2. For every consecutive a,b,c,d, retain overlaps. Reject in order any
   absolute sample ≥0.98 from frame a through d+50, either x=b−a or y=c−b
   outside 175–500 frames or max(x,y)>1.20 min(x,y). Set P=floor((x+y)/2),
   h=d−c. Require 0.25P ≤ h ≤ 0.75P, |P−2h|>30, then h≥66 and P−h≥106,
   then d+P+15≤59949. All bounds inclusive unless strict as written.
3. At the end of frame d+50 guess the remaining wait **P−h**. Alternatives
   are h (repeat), P (restart) and shifts of the original guess by −40 and
   +40 frames to measure nearby background. Each gets a hit within ±15
   frames (30 ms) of the first mark after d through d+P+15. An early miss
   stays a miss even if a later peak fits. Without a mark all lose. Emit
   every decision, miss and date count. The earliest window begins after
   issue and all windows have equal width.
4. Primary score is old hit rate minus repeat hit rate, cases pooled within
   UTC ISO week then equal weight per represented week, separately by recorder.
   Use the same weights for all comparisons. Bootstrap whole weeks with
   replacement 10,000 times (sorted weeks, reset NumPy default_rng(373)
   per recorder, linear 2.5 and 97.5 percentiles of mean difference). Drop
   each week in turn. Also compute the primary score separately below and
   above half a period and greedily keeping only the first history per file
   then each next a beyond the last retained d+P+15, iterating to file end.
5. Require 100 cases, six weeks and 20 cases each side per recorder.
   Support requires on both a primary gain ≥5 percentage points (one
   extra hit in 20), lower limit >0, positive omissions, side and disjoint
   gains, and more hits by week weighting than restart and each shift.
   With coverage retire the two-recorder prediction if either upper limit
   is below five points. Otherwise inconclusive. No tuning. Next test
   would require independently assigned arrivals on synchronized arrays.

From the root with an external DIR, check decisions from samples separately.

    python3 -I experiments/early-peak/fetch.py DIR
    python3 -I experiments/early-peak/score.py DIR
    python3 -I experiments/early-peak/check.py DIR

### 27 December 2026, implementation before scoring

The public [overlap check](overlap.py) also excludes any accidental overlap
with [#3581](https://github.com/DenisSergeevitch/whales2human/pull/3581)
on these instruments. Zero shared dates with any of the five lists,
651 dates in their union. No change to selection. Verify prefix stability
by cutting each contributing file at its first issue and redetecting marks
through d. Run replay.py on the daily table for the decision.
