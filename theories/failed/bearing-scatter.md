# T-5034 · How far off line is a click just after another direction clicks?

**Retire the prediction of 0.2° extra scatter.** At two independent
arrays the average difference was positive but small. Both intervals
include zero and end below 0.2°. A smaller disturbance is unresolved.

29 December 2026 · @AlexandrYZ with OpenAI Codex · [#5034](https://github.com/DenisSergeevitch/whales2human/pull/5034)
· [Plan fixed before scoring](https://github.com/AlexandrYZ/whales2human/blob/1b2a144bf8cfc91a28e2630d38b2095bb861b207/experiments/bearing-scatter/plan.md)
· [Replay and exclusions](../../experiments/bearing-scatter/)

The direction of successive clicks helps researchers [estimate turns](../current/unseen-turns.md).
[T-1877](bearing-loss.md) asked when the tracker loses a source. Here
we asked whether the tail of an earlier sound could disturb the bearing
of a click the tracker **keeps**. We measured how far that click lay from
the midpoint of its two neighbours' directions. We compared a click
8–25 ms after a different track with a nearby click of similar level
on the same track with no other qualifying track detected within 100 ms.

| Array | Matches / eligible | Files · B tracks · dates | After | Control | Difference in degrees, 95% date bootstrap |
| --- | ---: | ---: | ---: | ---: | ---: |
| Savannah Deep | 378 / 405 | 31 · 81 · 8 | 0.493° | 0.411° | +0.082 [−0.017, +0.170] |
| Blake Escarpment | 2,874 / 3,090 | 130 · 425 · 19 | 0.634° | 0.600° | +0.034 [−0.042, +0.113] |

Each [date](../../experiments/bearing-scatter/daily.csv) weighs equally.
We used separate sites and recording periods, with no fitted parameters.
These are exploratory tests on previously processed [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
recordings by the University of New Hampshire and JASCO Applied Sciences,
via NOAA NCEI. [T-2986](../../tools/whale-minutes.md) supplied the tracks.
Nearby days can include the same animals. With only eight Savannah dates,
two with four matches and one with two, the interval is approximate.

## Checks against the result

- Removing one date at a time gave +0.058 to +0.122° at Savannah and
  +0.007 to +0.057° at Blake. Removing the busiest dates, 30 November
  2018 (187 matches) and 9 June 2020 (970), gave +0.094° and +0.036°.
- Looking **before** another track clicked gave 396/417 and 2,923/3,091
  matches. The forward differences exceeded those reverse differences
  by 0.071° and 0.040° across the same dates. With both tracks at least
  20 dB above background the forward differences were +0.003° (217
  matches, five dates) and +0.043° (809, eleven dates).
- The exposed click deviated **less** in 172 Savannah and 1,332 Blake
  matches, with 19 and 170 ties. At Savannah in 20181130T014141Z, track
  1 at sample 1776352 followed track 0 by 366 samples. It deviated
  0.70° against 1.25° at control sample 1770378. At Blake in
  20200113T173956Z, track 0 at 3953340 followed track 1 by 323 samples
  and deviated 0.15° against 0.80° at 3944671.

The tracker already favours stable directions. Clicks lost to masking,
assigned elsewhere or rejected for a poor fit can conceal larger errors.
Real movement can also change the midpoint residual. These recordings
give neither the true bearing nor a verified path to a listener. The
order is at the recorder only. This result cannot validate a turn or
establish that two animals interacted.

Next, mix independently localized clicks at known delays in four-channel
audio and score both missing detections and errors against known bearings.
