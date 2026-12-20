# Does a second pulse travel the same way as the first?

[T-85](https://github.com/DenisSergeevitch/whales2human/pull/85) · @khakhulin with OpenAI Codex

Follow-up to [the receiver discrepancy](../discoveries/pulse-views.md).
The [turn prediction](../theories/failed/pulse-turn-5s.md) stays retired.
This test addresses how an apparent interval can arise. It cannot identify
the old marks, establish a whale heard them or change the behavioral score.

## Before reading pressure samples

I have seen the previous Dominica results, the Norway studies in this
repository, the [S09](../SOURCES.md#s09-whalesonic) overview, the archive
guide and instrument metadata. The S87M annotation download returned
an access error. Use S09 directly. Recording summaries mention sperm whale
clicks at high density. Individual sources and species remain unassigned.
These are new observations relative to our Dominica test. Other teams have
used parts of these recordings for different questions.

On one buoy the top hydrophone sits above three others on a tetrahedron
of side 0.5 m. Compare the same two transient sounds at all four sensors.
If both travel the same path from a stationary source, their spacing should
be the same to first order. For a distant source and flat reflecting surface,
a reflected copy should arrive from above with reversed polarity. Its
separation from the first arrival should increase with receiver depth.
For top spacing L, nominal array depth h and an upright regular tetrahedron
of height H = 0.5 sqrt(2/3) m, predict a **longer** gap at the lower three
by H L / h on average. Compare this prediction with zero change and the
opposite sign. This approximation can fail with tilt, waves, refraction,
timing errors or a nearby source. Another source, a different reflection
or a different choice of pulse can also change the gap.

Use the first 180 seconds of 11 January 2024 08:00:48, Rec-B, for method
development. Choose a repeat on the top sensor in the original 1–7 ms
range. Locate both arrivals independently on the three side channels
without using the predicted gap. Inspect errors by polarity. Lock all
screening, comparisons, support, sensitivity and a failure rule before
measuring five other dates. Use the first 180 s of Rec-B on 15 December
21:24:43, 22 December 10:14:30, 24 December 23:05:40, 29 December 17:12:53
and 1 January 17:01:42, selected by archive descriptions alone. Keep all
views of a date together. Report missing files and nulls. A result confined
to one date or also present with displaced timing is insufficient. Test
another instrument if possible. No biological replication from multiple
channels of one click. Keep the raw samples and locations outside the tree.

## Pilot and lock for the other five dates

January 11 gave 772 anchors, 557 potential repeats at absolute correlation
≥0.55. Both pulses matched the three sides at ≥0.80 and margin ≥0.10
in 203. For the 113 inverted repeats at this stage the **nominal echo lost**
to zero change, 58.7 vs 32.6 µs mean absolute error. We inspected side
cutoffs .55, .70 and .80 and top cutoffs .55, .70, .80, .85 and .90.
At .80 on top there were 55 inverted repeats (34.1 vs 56.2 µs)
and 24 same-sign repeats (42.3 vs 21.9 µs). This choice is exploratory.

A pilot plane-wave screen failed. Using the nominal 0.50 m edge,
no pair passed a requirement of 61–75 samples/m for both
arrivals among side matches ≥0.55. For each first arrival take the four
arrival times in samples, subtract their mean and take the Euclidean
length times sqrt(2). For a regular tetrahedron this equals the edge
divided by wave speed in samples. On the 203 strong pairs its median,
times an assumed 1450 m/s divided by 100000 samples/s, gives 0.3814 m.
This is an effective scale, not a correction to instrument metadata.
Drop that veto and freeze **both** 0.50 and 0.38 m. For 55 inverted
pilot pairs the latter gave 18.0 µs, vs 35.2 µs after cyclic shifts.
Rec-D on the same five evaluation dates has a nominal depth of 9.6 m,
versus 19.1 m on B. Test D separately with identical rules and no fitting.
Downloaded file metadata and hashes only on the other dates, no scoring.

- Apply a causal order-3 Butterworth bandpass 4–22 kHz at 100 kHz. Take
  30-sample RMS maxima on Top, height ≥8 times median, spacing ≥1500
  samples and guard 1700 samples on each end. Find the strongest absolute
  normalized dot product of a centered 60-sample snippet with copies
  100–700 samples before or after. Require copy RMS ≥20% of the anchor
  snippet RMS and ≥5 times the noise median. Require |correlation| ≥.80.
  Order by arrival time, separating inverted and same-sign matches.
- For each pulse independently choose the largest **signed** normalized
  dot product to the corresponding Top snippet on each side within ±36
  samples. Require ≥.80 and ≥.10 clear of any rival ≥4 samples away on
  all six matches. No gate on the measured difference or expected delay.
  For each pair average the three side gaps and subtract the Top gap L.
  Print locations and errors. Report the .55 Top rule as a sensitivity.
- Compare mean absolute errors of zero, nominal and pilot-scale reflection,
  reversed pilot-scale sign, wrong buoy depth, and every nonzero cyclic
  shift of pilot-scale predictions among inverted pairs on that buoy/date.
  Report the shift mean. Use one vote per date, show date omissions,
  and report the same-sign group separately. Test a constant timing
  offset with the median prediction for that date. Also compute timing
  error per individual side and leave each side out of the mean.
- Require ≥10 inverted pairs per buoy on each of ≥3 common dates.
  Use all such dates. For evidence of an echo-like component require the
  0.38 m model to beat zero by ≥20% on **each buoy** in date-mean error,
  beat shifted, opposite and swapped-depth assignments on each buoy,
  retain positive savings over zero after each date deletion, and have
  more absolute savings for inverted than same-sign pairs where both
  are supported (≥10 each). Report the nominal model even if it fails.
  Missing support or inconsistent checks are inconclusive. Loss to zero
  rejects the corresponding general prediction there. Do not promote a
  subgroup based on test results.
- Additional check independent of the second side-pulse selection.
  Where only the first matches pass, look for an inverted copy of each
  side's own first pulse within ±2 samples of the predicted later time.
  Compare mean signed similarity under the 0.38 m prediction, no change
  and the opposite direction. Report this for all first-pass inverted
  candidates, regardless of whether the second matches passed. No
  inference of species, direct path, exact reflector, hearing or behavior.

## Five-date failure and a new prediction before other dates

At `a8e9b2d`, the fixed echo rule lost 30.83 vs 23.46 µs on B,
50.17 vs 37.96 on D. Both beat the shifted rule, but D lost to the
wrong depth. Omitting December 24 reversed both losses. All five dates
are spent. Individual changes concentrated near zero or the prediction.
I tried using the measured change on side A as a selector. Simply copying
that side's change often worked as well. I also inspected using the first
arrival direction, with a two-sample tolerance or a halfway cutoff.
These attempts are exploratory. They cannot change the failed decision.

A distant source beneath a flat surface has opposite vertical arrival
components on the direct and reflected paths. Let u be the mean time
of the three side arrivals minus Top for the **first** pulse. A reflected
copy should have a gap increase near −2u. Select the calibrated echo
prediction p = L × 0.38 × sqrt(2/3) / h if |2u + p| ≤ 2 samples, zero
otherwise. Use only Top and first arrivals to issue the prediction.
An inverted copy alone was insufficient. No retuning by buoy or date.

- Use two other recorders, Rec-A and Rec-C, with each file's nominal
  depth. First 180 seconds of S09 on 2023-11-30 04:00, December 7 08:22,
  11 22:17, 18 23:53, 19 21:55, 28 17:08, 2024-01-02 18:17, 4 17:32
  and 8 16:57 UTC. These nine dates have four buoys and mentions of
  sperm whales in the logs. They are unused for this test, though
  some are known to the project. No inference of individual species.
  Skip missing channels. Same detection, first-match and inversion
  thresholds as above. Do not select on the second side arrivals.
- Primary score is the mean of the three side similarities to an
  inverted copy of their respective first pulse, maximized within ±2
  samples of the predicted gap rounded to the nearest sample. A higher
  score is better. Compare the selector to zero, always echo, a reversed
  elevation sign (use |2u − p| ≤ 2 to choose p), and cyclically rotating
  the select / skip decisions by all nonzero shifts in time order within
  recorder and file. Keep p attached to its own Top gap. Check swapping
  the two depths in both gate and timing. Count both choices and examine
  deleting each date. Compare each side separately.
- Give recorders equal weight within date. Use all dates with ≥10
  predictions on each recorder. Require ≥4 dates, ≥30 decisions of each
  kind on each recorder across those dates, mean advantage ≥0.05 over
  **both** fixed rules, positive advantages after each date omission,
  and beats reversed, shifted and depth-swapped controls on average.
  Also require beating both fixed rules on each recorder on average.
  Report all unsupported files. Negative vs a fixed rule retires the
  predictor, other shortfalls are inconclusive. These are checks within
  one array system. A success would predict the signal at another sensor.
- Secondary timing errors on both-pulse matches only. Keep the original
  loss against zero visible. Compare first-direction choice to the two
  fixed rules and report a worked example and miss. No claim of a
  unique physical explanation. A first pulse chosen incorrectly, channels
  not sharing a direct wave, array tilt and reflection roughness remain.

## After scoring nine dates

The selector at `64ac678` was inconclusive. On eight supported dates
the gain was 0.0387 over zero, below 0.05. Do not retune it. Measure
two exploratory challenges on the same output. Rotate decisions within
each file and half-millisecond Top gap bin (singletons fixed). Compare
with the better fixed rule chosen with hindsight in each bin. Repeat
the original comparisons above a 1.50 ms minimum gap so no first-match
search can overlap a target snippet. These cannot upgrade the result.

The top repeat is already known to the selector. Can we instead
**anticipate an inverted wavefront before seeing any repetition**?
Start with strong isolated first arrivals that match all sides. Use
their vertical component to predict a later window, then test how
closely all four waveforms in that window match inverted copies of
the originals, with the predicted delay on the lower sensors. Compare
with unchanged spacing, the opposite change and windows predicted by
other events on the same recorder. A same-path repeat can be strong
even if there is no separate arrival from above.

Develop on the spent data only. Reserve the remaining nontechnical
dates mentioning sperm whales in the overview. First three minutes
of December 1, 3, 10, 14 (first file mentioning sperm whales), 21,
2023 and January 5, 2024. Freeze trigger, comparisons, channel list
and verdict before scoring. No assignments to animals or species.

## Lock before the six-date test

On ten spent files I inspected the two-second noise estimate, isolated
trigger, ±0.50 ms window, mean of the best minimum correlations and hit
rates at 0.50, 0.65 and 0.75. At 0.65 the first pilot gave 40/228
hits vs 8/228 unchanged and 13.4% in other windows. Coverage varied.
December 24 D gave 0/7 hits and January 2 A and December 28 A gave no
forecasts. Use 0.65 so a hit requires a strong match at all four sensors.
No outcome from the six dates examined. Use Rec-A and B on the first
180 s of each file above. December 3 lacks A and the B top channel.
Use C alone there, the only complete array. Use nominal depths and the
same 0.38 m scale. Pin sample hashes before evaluating.

- Filter as before. Freeze the Top noise floor on the first two seconds.
  From 2 s, take the first sample exceeding or equaling eight times
  median RMS after 150 below it. Find the largest 30-sample RMS in the
  next 30 centers starting there. Ignore triggers for 15 ms after the
  crossing. Leave 9 ms at the end. Require the same first match on each
  side. No test for a repeat, sign or later amplitude to issue a forecast.
- Given mean side offset u for the first pulse, predict Top gap
  E = round(−2 u h / H) in samples. Issue only for 200–650 samples.
  Search 101 possible gaps E ± 50. At each gap L look for inverted
  copies of each channel's first waveform, at L on Top and L + round(p)
  on the other three, p = L H / h. A hit requires all four signed
  similarities ≥0.65 at one common L. One vote per trigger even with
  many matches. No per-channel adjustment. Earliest target sample is
  ≥79 samples after the first center, beyond last predictor sample +65.
- Compare the same search with zero adjustment, negative adjustment
  and a non-inverted template with positive adjustment. Compare the
  positive adjustment with E reassigned by **all** nonzero rotations
  within that file and recorder. Keep events even if windows coincide.
  Tabulate confirmed hits and misses in detail, including a failure.
- Use every file with ≥10 forecasts. Average recorders within date then
  dates equally. Require ≥3 dates with ≥100 predictions total, both
  depth ranges represented. Require ≥5 percentage points over zero
  and negative, ≥2 points over other windows, positive over same sign,
  and positive vs zero and rotated after every one-date deletion.
  Loss to zero retires this rule, any other shortfall is inconclusive.
  Report the two other thresholds and mean weakest-channel similarity
  as sensitivities. A hit is a measurement of waveform agreement.
  This cannot distinguish a unique reflector or a particular source.

## Post-score stress test

At `98c340d` only December 1 qualified, 41.8% vs 10.7% unchanged
and 28.3% rotated. Same sign beat inverted on A. The six-date result
is inconclusive regardless of further checks. An oscillation near the
first match could also line up well a few samples later. Give a fixed
interval every advantage before using any individual counterexample.

- Run the frozen early procedure on the 29 earlier slices too. These
  are exploratory, including ten files used to develop the trigger.
  Keep their totals separate. No threshold changes or new holdout.
- Among early hits, require the weakest inverted match ≥0.75 on the
  four sensors at the winning times, both as scored and filtering the
  same pressure samples at 2–35 kHz instead of 4–22. Do not move those
  times. Let the unchanged gap search **any** 1–7 ms interval with
  either sign and ±2 samples of freedom independently on each sensor.
  Require the best such minimum to be below 0.65 in both bands.
- Also locate the second pulse using Top and the original ±36 sample
  independent first-match procedure. Require every measured change
  to be ≥5 samples and within 2 of the prediction. Report counts at
  each step and the first survivor in date, recorder and sample order
  in each set, if any. This can demonstrate a failure of the common
  interval measurement on specific waveforms. It cannot prove what
  produced them. Keep all prior scores.

The December 1 survivor at sample 4460494 cleared the unchanged-gap
bound by only 0.027 in the original band. Check all survivors with a
0.1-sample grid using polyphase interpolation on each filtered trace,
keeping the first templates and ±2 sample tolerance. Keep both scores
and flag every case where this extra freedom reaches 0.65 in either
band. This sensitivity is exploratory too.
