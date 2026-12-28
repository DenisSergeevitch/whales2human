# Can adding the sea with a slow click create a level-dependent loss?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory detector audit.
No new test of a whale. Plan written before decoding the excerpts.

[T-3274](../../theories/current/slow-click-summary.md#what-a-next-test-would-need)
proposes adding another day's slow clicks to measure lost hunting clicks.
On two of the same [T-2038](../../discoveries/slow-click-listeners.md)
recordings, if strengthening the added sound costs more weak than strong
hunting peaks **even when the donor window is moved away from the slow
click**, a correction based on the whole overlay could charge ordinary
background to the call.

[T-2827 and #3218](../../theories/current/slow-click-beat.md#does-the-detection-loss-depend-on-which-slow-ticks-are-backed-by-marks)
report fewer detections within 250 ms. The [T-2038 plan](../slow-listeners/plan.md#a-trap-we-met)
implicates the noise estimate. [#3019](../slow-audience/in-sound-plan.md)
and [#3689](https://github.com/DenisSergeevitch/whales2human/pull/3689)
score survival of the slow row. Here the known target is the hunting
peak. [#4105](https://github.com/DenisSergeevitch/whales2human/pull/4105)
counts buzzes. This tests a proposed implementation risk, without assuming
the guide requires a particular snippet length.

## Inputs and split

University of New Hampshire and JASCO Applied Sciences (2025),
[AEON](../../SOURCES.md#s-aeonl-aeon-slow-clicks), NOAA NCEI
[10.25921/3xxc-dy12](https://doi.org/10.25921/3xxc-dy12), found by
@yesetsissenov. No named licence in the ledger. Cite the archive and
redistribute no audio. @abarsegov's T-2038 [manifest](../slow-listeners/sha256.csv),
bout and listener tables, calibration and detector are pinned
[here](inputs.sha256). In each WAV, AMAR511. followed by the stamp,
the first 72 bytes precede interleaved little-endian signed 24-bit PCM,
4 channels at 16 kHz. Divide by 2^23. File second zero is frame zero.
Ranges exclude the right endpoint. Only headers and ranges checked,
no claim of verifying whole-file SHA. Columns A and B in degrees.

| UTC stamp | seconds | GCS generation | A first to last, bearing | B | PCM SHA-256 |
| --- | --- | --- | --- | --- | --- |
| 20220507T022110Z | 235–327 | 1758878393054176 | 278.63–323.15, 31.4 | −167 | bfce4c4fa744f01ea2d50bcf30d932c9ba17d066720bf7db84fbcb2b61e9067f |
| 20220825T220110Z | 322–448 | 1758890876120957 | 365.14–443.74, 21.8 | −137 | ee168919c3441511857eec41b0094cf805a4cb640042f27b59f8e821778caf82 |

Both are [development dates in #1863](https://github.com/yesetsissenov/whales2human/blob/4f9901a7d06b8ab3c4fff234c4c811eb5809803c/experiments/aeon-coupling-dates.csv).
No reserved dates. The [T-1681 split](../slow-groups-plan.md) is in Norway.
Saw published results, including the August [grid check](../listener-grid/witness.txt),
bout metadata and five-second rows, before selection. Chose August as a
known replay example and May as the earliest qualifying partner in a
screen for a single steady bout (8+ marks, scatter ≤.08, start between
50 and 450 s exclusive), ≥30 B detections in the seven complete 5 s
bins ending one bin before the onset bin, >30° from the opposite donor
in both directions. Fixed examples. Treat all channels, annotations,
templates and repeats as two reused views by recording date, linked by
cross-donation. No fits, held dates, independent trials or population CI.
Checked [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062),
the use log and open work. No new request.

## Fixed construction

* Use the original relative axes even though [mirrored](../../tools/whale-north.md).
  No compass, depth or speed. No known identities, tag, independent
  direct path, travel time or reception at B. Echoes and competitors can
  be included. A and B are sectors on one sample clock. These are offline
  detector peaks including filter delay. The whole-file sectors, bout
  limits and per-second medians would leak future information in a forecast.
* Run [lander](../adeon/lander.py) detect defaults on float32 audio,
  usable, cast detections to float32, directions at 11.8 and azel with
  the 2022 array, as [T-2038](../slow-listeners/slow.py). No file quiet
  veto on excerpts. This uses 2–7.6 kHz, eight-sample energy, within-second
  medians every eighth sample, power ratio >15, peaks competing within
  128 samples, closure <.5, raw norm (.4,1.6), calibrated norm (.88,1.12)
  and minimum pair correlation >.4. Use nearest integer sample for times.
  Use shortest circular distances. Ties take first in time.
* In the printed A span extended by .05 s each side include directed
  peaks within 6° (strict throughout) of A and with fraction below 4 kHz
  >.55. Descending SNR, retain if >2.5 s from all already kept, then
  sort in time. No filling. B probe is the strongest directed peak within
  6° of B in [first−40, first−5) seconds. Report natural B counts in
  [−250,0) and [0,250) ms around retained A, for context only.
* For each A sample t use the three whole seconds starting one second
  before floor(t in s). Compare the same offsets in this real scene
  and two seconds earlier (reference). B is always added to one scene
  at a time at lag 0,10,…,240 ms from its centre event. Thus even a
  zero-lag probe is included. Each trial changes only the mixture, holding
  B's waveform and phase fixed across treatments. Never infer silence.
* For event i (zero based), donor is event i modulo the other date's
  count. Add to reference at the centre event either that other day's
  four-channel sound [−50,+350) ms, the same span two seconds earlier
  (background control, possibly other sounds), or a short version of
  the first [−10,+10) ms. No inter-channel shifts. All clips, including
  B [−10,+10) ms, have linear edge weights min(1, distance in samples
  from nearest end sample / 80). Mix in float32. Stop on full-scale
  clipping, missing probe or no A.
* Reference noise N is lander.detect's noise power in the reference
  centre second before additions. For A and B separately take P as
  10^((peak SNR + peak noise dB)/10) from the unmixed directed row.
  Multiply clip by sqrt(N × 10^(level/10) / P). Apply the same A gain
  to both controls. A nominal 17 and 23 dB, B 14 and 20 dB. These
  stress levels straddle common received levels and put weak B near
  the screen, with a twofold amplitude step. They are **received**
  levels before mixing. Emitted source levels are unknown.
* Rerun the same detector on each three-second scene. A hit is a
  directed peak within ±2 ms of planted B and within 6° of B. Exclude
  the lag across all conditions if any scene already hits without B.
  Report misses by date, scene and level, including zero support.
  Preserve event-level counts and the lag identities for checking.

## Decision and replay

For each date and B level, loss = reference hit fraction minus scene
hit fraction on identical lags. For each overlay take the increase in
loss from A17 to A23 for weak B minus that increase for strong B.
Predict the background interaction alone reaches **+5 percentage
points on both dates**, one sixth of the reported first-quarter dip,
a material error for this bench test. Failure on either date rejects
that prediction for these clips. No verdict if either has <100 common
lags. Report full minus background interaction, short control, native
loss and date range (also the two leave-one-receiver-out results).
The two receivers share donor audio. No inference about the 20 s effect
or about whether a whale stopped. Independently recount from lag masks
and check detector outcomes directly on selected mixtures.

Run python3 -I experiments/slow-probes/probe.py DIR with verified
ranges outside Git, then check.py in the same folder on its output.
