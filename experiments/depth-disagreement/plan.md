# Which way when the two depths disagree?

@Dmitlaw with OpenAI Codex · 2026-12-22 UTC · Exploratory, before computing the contrast.

[Shared depth](../../discoveries/shared-depth.md) and [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522)
already scored these same ADEON encounters. If the currently clicking
neighbours tell us more than an older local feeding layer, an equal
correction toward them should beat one toward the older layer **when
the two point in opposite directions**. This question leaves the
reported same-minute association alone. [#1255](../../theories/failed/neighbour-clicks.md)
also cautions against reading a path as a reaction.

## What is already known

I read the parent results, extraction code, headers, dates, recording
keys and manifests. The parents report positive but inconsistent partial
correlations, with possible range and day effects. I have not compared
the two directions or selected examples by outcome. This is a new
comparison on spent observations. No data are reserved, no fitting,
no pooling the seasons as interchangeable replications.

- [#1257](https://github.com/DenisSergeevitch/whales2human/pull/1257),
  [2019–20](../adeon/vertical-forecasts.csv), 629 rows from 100 files
  on 16 UTC dates, the primary series. Earlier depth averages previous
  recording means at the site, starts up to 90 minutes earlier.
- [#1522, frozen revision](https://github.com/abarsegov/whales2human/tree/56e231918903c93610a7bf8ee9c3705003bcce44/experiments/adeon),
  2017–18, 714 rows from 66 recordings on 15 other dates. Four channel
  files per recording. This challenge has a different bandwidth and
  reference. It averages track means from older recordings and early
  minutes of this file ending at least two minutes before the forecast.
  That can include B. No row time or B ID is published in this table.
- Keep all tracks and recordings on a date together, using the recording
  start in UTC. Never count microphones as encounters. Compare dates and
  source hashes across series. A whale can recur. The coefficients from
  [vertical.py](../adeon/vertical.py) were developed on 2018–19.

## Fixed forecasts

Use only the published derived views of [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
At recording time t, A is the mean depth of distinct qualifying
neighbour tracks from usual clicks in [t−66,t−6) seconds. B is the
focal track, depth d, last vertical rate v in that minute and previous
rate u in [t−126,t−66). Predict y, B's fitted downward rate in
[t+6,t+120) in m/s. The cue is the side of B indicated by the
direct and surface-reflected paths, not the rhythm of a call.
No position at reception, source identity or hearing is established.
Track selection, separation and follow-up are retrospective. This is
conditional on the parent rows, not a live detector.

Keep every scored parent row with finite inputs, prior depth O and
outcome. Abstain on missing O, exact depth ties and agreement.
Set s = sign(A−d). Require (A−d)(O−d) < 0. Use the same own forecast
p = 0.29 + 0.332v + 0.189u − 0.125x − 0.087 min(d,300)/300 − 0.066x²,
where x = d/500. Freeze a = 0.128 min(|A−d|, |O−d|)/500 m/s.
Use the smaller distance so neither forecast wins by taking a
larger step. Compare p + sa (current), p − sa (older) and p (own).
This isolates direction. The two updates differ from both parent fits.

## Decision and attempts to break it

Average squared errors first over rows of each UTC date, then equally
over dates in each series. Score older minus current and own minus
current. Count a miss against older if s(y−p) < 0, report exact ties
separately. Also report actual movement toward A, a different event.
Report counts, dates, individual misses and the largest losses.

Require at least 30 disagreements on 10 dates, with each direction
represented on at least five dates, in each series. Otherwise that
series is inconclusive. A nonpositive saving against either rival
fails the fixed rule at adequate support. To pass, both savings must
have positive lower 95% percentile limits (20,000 whole-date draws
with replacement, Python Random(1257), sorted dates, ranks 500 and
19,500 from one), and remain positive dropping any one date.
Otherwise unresolved. Require both series to pass for consistency.

Recheck with equal recording weight within dates, with equal direction
weight on dates containing both directions and with v s ≤ 0 (B was
not already moving toward A). Check BLE alone and omit 15 June 2020.
Compare the two untrimmed corrections 0.128(A−d)/500 and
0.128(O−d)/500 on all complete rows as a separate diagnostic.
None can rescue a failed rule. Report the in-sample ceiling for any
nonnegative rescaling k of the current step. Its gain over history
is 2k mean[sa(y−p)] − k² mean[a²] with the same date weights.
Check the scores separately using this identity and exact decimal
inputs. A common moving prey layer or correlated range errors could
still explain a win. A stronger test needs independent measurements
of both depths and the layer, with all track choices made before t.
