# Does the delay of a second peak carry over to the next pulse?

27 December 2026 · @AlexandrYZ with OpenAI Codex · before opening audio

A slowly changing sound path could leave a second peak at much the same
delay on successive pulses. A recorder with a favourite delay could do
that too. [T-2912](../../theories/current/blind-replica-test.md) filtered
delayed copies in mixtures and [T-1907](../../theories/failed/echo-recurrence.md)
tested three spacings on an Azores tag. We share no encounters with either.
Here the distinguishing observation is **at least five extra hits per
hundred** using the latest delay against one from at least ten seconds
earlier in the same file. That's one useful extra warning in twenty before
treating a later peak as a new pulse. See the
[chance guide](../../theories/current/chance-summary.md).

This is a measurement audit. It can bound the advantage of a local delay
over stale information. It cannot pass a translation check. No caller,
recipient or behavior is assigned. One channel cannot identify an echo,
exclude another source or show that a whale heard anything. A positive
result could also arise from local noise or ringing.

## Two tests, no training

JASCO Applied Sciences, NOAA NCEI [S2184E](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada).
Only prior work, metadata and day labels inspected. Use all 235 fully dated
station 8 rows marked 1 in ESRF_stn8_SpermWhale_Presence.csv (YY,Mon,DD,
SHA-256 92ddc9cfa32e9b855994b0d4ed67a993cbc26e0ea9f73408781fa54b154baf82).
This retrospective screen may include later sounds and false positives.
No station 8 entry found in the [fault list](../../tools/known-faults.md).
The sonar caveat for station 5 is a reason to avoid species claims.

Remove all 611 UTC dates in the union of the
[#3377 inputs and extra](https://github.com/AlexandrYZ/whales2human/tree/c4e14d5838321616901abb16401be1926ad1f210/experiments/fade-warning)
and [#3397 inputs](https://github.com/AlexandrYZ/whales2human/tree/cb897dcc3edc82959f42d02a467763c3461042f9/experiments/next-gap-trend).
21 remain. Drop 28 June through 8 July 2016 inclusive for deployment
overlap (one remaining positive). Take the first channel 1 8 kHz file
by name starting in each UTC hour, requiring all 24 per date and at
least 2,359,296 bytes each. [Frozen names and generations](inputs.csv)
give the dates and starts. From byte zero hash that prefix length and
decode the first 960,000 mono samples. Stop on duplicate decoded audio,
bad version, short read or wrong format. No replacements or clock shifts.

| Test | First to last UTC date | Days | Files |
| --- | --- | ---: | ---: |
| AMAR144 | 2015-08-31 to 2016-06-08 | 6 | 144 |
| AMAR142 | 2016-07-10 to 2017-07-08 | 14 | 336 |

No shared files located in main or open PR descriptions. Regional dates
can recur at other stations. Animals might recur. Neither period crosses
the other, no excerpt crosses midnight, and all views of a day stay
together. Public data outside the launch split, no central reservation.
Treat all selected days as spent after scoring.

## Frozen score

1. Use the [#3397 detector](https://github.com/AlexandrYZ/whales2human/blob/cb897dcc3edc82959f42d02a467763c3461042f9/experiments/next-gap-trend/plan.md).
   From sample zero, 60,000 disjoint frames of 16 full-scale float64
   samples (2 ms). For each sum squared magnitudes of unscaled rectangular
   DFT bins 4–7 inclusive, floor at 1e-24, take 10 log10. Mark frames
   1050–59949 inclusive if uniquely highest within ±50 frames and ≥9 dB
   over median dB of the two whole seconds preceding their one-second
   block. For every mark define delay as the earliest highest raw dB
   frame 10–40 frames later, relative to the mark. Even noise gets a
   delay. Also measure a mirror delay at offsets −10 through −40, taking
   smaller distance on ties.
2. At the end of frame i+50 for each mark i, in order skip if i+500
   exceeds 59949, no mark j at or before i−5000, or either ±50 frame
   neighbourhood of i and j includes absolute sample ≥0.98. Use the
   latest such j before the clipping screen. Forecast i's delay versus
   j's delay for the very next mark k. Retain overlapping forecasts.
   Count no next mark through i+500, next too early (k−i <175), then
   clipping within k±50 as separate exclusions. Score every remaining
   pair, conditional on a measurable next mark 350–1000 ms later.
   This does not forecast whether a mark returns. Output every issued
   prediction and outcome, including excluded follow-ups.
3. A hit is within two frames (4 ms) inclusive of k's delay. Primary
   gain is latest minus stale hit rate. For a negative control repeat
   with all three mirror delays. Also compare the primary against the
   **best fixed delay** chosen from 10–40 frames on all scored targets
   per file (most hits, earliest tie). This deliberately gives a stationary
   alternative future information. Check nonoverlap greedily per file,
   keeping the first scored pair and then those with i beyond the last
   kept k. This removes shared endpoints, not reuse of j.
4. Pool counts within UTC ISO week per recorder then average rates equally
   over weeks with cases, separately for each contrast. Resample whole
   represented weeks with replacement 10,000 times in sorted order,
   NumPy default_rng(8144) reset per recorder, linear 2.5 and 97.5
   percentiles for primary gain. Drop each week in turn. Report dates
   including zeros. Few weeks limit precision.
5. Need ≥100 scored pairs and ≥5 represented weeks per recorder. With
   coverage, retire the joint five-point prediction if either upper limit
   is below five points. Support requires both gains ≥5 points, both
   lower limits and all omissions positive, both gains above their mirror
   gains and positive gains against fixed and in the nonoverlap check on
   both recorders. Otherwise inconclusive. No tuning. Recount from PCM
   independently. Next test with independently labelled paths on new arrays.

From the root with external DIR, run python3 -I experiments/secondary-delay/fetch.py DIR,
then score.py DIR and check.py DIR in the same manner.
