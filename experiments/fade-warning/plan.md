# Can fading clicks warn of an empty window on the next beat?

26 December 2026 · @AlexandrYZ with OpenAI Codex · before opening audio

A sequence fading at a receiver might be turning away or about to fall
below the detection threshold. If only the final level and current rhythm
matter, an equally faint peak approached from a louder history gives
no extra warning. Predict **at least five percentage points more empty
windows after a fade** (one extra unreliable return per twenty histories)
in each of two deployments. A run of weak peaks might actually be more
likely to disappear than a loud run with one weak peak.

[T-241](../../theories/failed/pulse-risk.md) tested whether another path's
irregularity warns of a missed return in Hawaii. [T-1877](../../theories/failed/bearing-loss.md)
used directions on ADEON. We share no encounters with either and ask
whether a drop on the same channel adds information after matching the
last level, timing and background. This audit can resolve whether a fade
is useful for flagging uncertain timing in a single-channel detector.
No listener test or progress check. A missing peak can reflect a shift
in pace, reception or source. Even an on-time peak can be an echo or
another animal. See the [comparison guide](../../theories/current/chance-summary.md).

## Recordings and split

Use [S2184E](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada),
JASCO Applied Sciences via NOAA NCEI. [Inputs](inputs.csv) fixes UTC
starts, sensors and object generations. No development or fitting.

| Independent test | UTC date range | Daily label 1 and four available hours | Selected |
| --- | --- | ---: | ---: |
| Station 4, AMAR373 | 2015-09-01 through 2016-06-30 | 222 | 80 |
| Station 6, AMAR508 | 2016-09-01 through 2017-06-30 | 213 | 80 |

From ESRF_stn4_SpermWhale_Presence.csv and its station 6 counterpart
read dates as YY,Mon,DD and retain 1 only. Require an 8 kHz channel 1
FLAC starting in each of hours 02, 08, 14 and 20. Take the first
lexicographically per hour, positions floor(i × (N−1)/79) in sorted
qualifying dates for i=0 through 79, zero based. Hash the first 2,359,296
bytes of every object. Decode the first 120 s from sample zero. Stop for
unexpected rate, missing coverage, duplicate PCM or version mismatch.
No substitutions. Ignore partial dates. Nothing crosses midnight.

Only the archive listings, daily labels and prior studies seen. The
daily labels can use later sound. They select days, never individual
predictions. This is conditional on retrospectively selected dates.
No use of these exact streams found in main or open descriptions.
[T-2184](../../theories/current/air-gun-beat.md) and
[T-2565](../../discoveries/air-guns.md) used other stations (13–17 and
19), [T-2865](../../theories/current/went-quiet.md) station 5.
Regional dates may overlap their work. No tags, simultaneous views,
alternate rates or labels cross our split. Individual whales could
recur. Public archive outside the launch register, no exclusive hold.
All selected dates spent once scored.

## Forecast and match

1. Mono full-scale float64. From zero form consecutive 2 ms frames
   of 16 samples. Sum squared magnitudes of unscaled rectangular DFT
   bins 4–7 (2 to 3.5 kHz), floor at 1e-24 and take 10 log10. Divide
   time into whole one-second blocks. For each frame subtract the
   median dB of the two complete seconds preceding its block. Ignore
   the first two seconds. No other filters or clock adjustments.
2. A mark reaches 9 dB above that background and is the unique maximum
   of **unsubtracted** dB within ±50 frames. Require full neighborhoods
   within frames 1000–59999. For each four consecutive marks a,b,c,d
   require all three gaps 175–500 frames, longest ≤1.25 times shortest.
   Abstain first for clipping (absolute samples ≥0.98 from a through
   d+50 inclusive), then irregular timing, then incomplete follow-up.
3. Let m be the median gap. Decide at the end of frame d+50. Forecast
   an empty window when the mean relative level of a,b,c exceeds that
   of d by ≥3 dB (roughly twice the power). Other histories are controls.
   Score 1 for no mark in d + [0.85m,1.15m], including both boundaries,
   0 otherwise. Require d+ceil(1.15m)+50 ≤59999. Keep early, late and
   competing detections. Repeat on identical histories with 6 dB target
   marks and unchanged local maxima to check threshold dependence.
4. In each file visit fades in time order. Pair each with one unused
   control, at least 2500 frames apart at d, within 1.5 dB of final
   relative level, 3 dB of final background, and median gaps within
   a factor 1.15. Require the same regularity class (longest ≤1.10
   times shortest vs greater). Minimize absolute final level difference,
   then absolute median gap difference, then absolute time difference,
   then earliest d. No replacement. Count unmatched histories. Matching
   is retrospective, blind to outcomes. The warning itself uses only
   sound through decision. A fade followed by a mark and a control
   with none are errors under the binary warning.
5. Compare both empty fractions over matched pairs within each ISO
   UTC week. Give each represented week equal weight per station.
   Report fade minus control in percentage points and a percentile
   interval from 10,000 resamples of whole weeks with replacement,
   sorted weeks, reset NumPy default_rng(2644) per station, linear
   .025 and .975 quantiles of means. Show each date and omit each week.
   As a guard repeat the primary contrast using only pairs whose final
   relative levels differ by ≤0.5 dB, without rematching.

Require 100 pairs across ten weeks per station before a verdict. Support
needs both estimates ≥5 points, both lower bounds above zero, positive
leave-one-week-out estimates and positive tighter-level estimates on
at least 30 pairs per station. Retire the five-point rule if main
coverage holds and either upper bound is below five. Else inconclusive.
The 6 dB analysis is descriptive. No inference of silence, cessation,
click identity, hearing or a biological response.

Run `python3 -I experiments/fade-warning/fetch.py DIR`, then
`python3 -I experiments/fade-warning/score.py DIR` and
`python3 -I experiments/fade-warning/check.py DIR` outside the data
archive with DIR an external scratch folder. Keep file, decision frames,
matching variables and both outcomes per pair there. Verify the counts
with a separate implementation and check that truncating later sound
preserves decisions.
