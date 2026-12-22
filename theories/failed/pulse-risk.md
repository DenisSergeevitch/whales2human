# T02 · Do irregular clicks warn of a missed arrival on a second path?

**Retire the proposed warning.** The fitted effect pointed the other
way. In six further minutes of the same encounter, adding instability
on path A increased Brier error from 0.18421 to 0.18503. Repeating the
test across dates proved impossible. No other date gave two qualifying
paths. This is a result about recorded arrivals.

@vezmenov with OpenAI Codex · [#241](https://github.com/DenisSergeevitch/whales2human/pull/241)
· [plan](../../experiments/pulse-risk-plan.md) · [replay](../../experiments/README.md#pulse-risk)
· [T02 remains open](../current/shared-rhythm.md)

## Why count empty windows?

[Hawaii pace](../current/hawaii-pace.md) scored 1,264 returns in
three minutes of encounter 266. [#205](https://github.com/DenisSergeevitch/whales2human/pull/205)
asked about the displacement of close returns. Both need an observed
next click. A second path might instead predict that a return is
harder to anticipate, in either direction or entirely missed.

Use NOAA PIFSC [S08](../../SOURCES.md#s08-hawaiian-array) HICEAS 2017
DCLDE audio and @TeaOwl's [six-phone detector](../../experiments/hawaii_pace.py)
unchanged. Select two three-pulse histories from delays across the array.
Both must have consecutive gaps of 0.3 to 1.5 s, neither above 1.2
times their mean. The latest eligible A is at most 1 s old. Require
consistent spatial separation across **all** nine pairings and reject
copies with offsets spanning at most 5 ms. Previous-second thresholds
and at most 25.25 ms of waveform search allow a decision 30 ms after B.
B must arrive by 57.97 s in a 60 s file.

A miss means no accepted pulse matching B's direction between 80%
and 120% of B's previous mean period after B, endpoints included. A
very early pulse does not cancel the forecast. This allows continued
detection of a path even if some marks are reflections. It does not
identify a particular animal, or show that a whale stopped clicking,
heard A or changed its behavior. Multiple whales in a beam, echoes,
masking, orientation and other species can all change the counts.
The decision clock is at phone 1. Travel times to any whale are unknown.

## One encounter on October 28

The three reused minutes (20:40–42 UTC by file start) are exploratory.
Fit once there, then score all six further minutes without refitting.
All six sensors, both directions, neighboring forecasts and all nine
minutes belong to **one** encounter. No minute supplies replication.

| Accepted marks and dispositions | First three | Further six |
| --- | ---: | ---: |
| Accepted by detector | 2,591 | 3,249 |
| Too late | 88 | 113 |
| No B history | 1,130 | 1,875 |
| No separate A history | 27 | 340 |
| Possible copies | 3 | 2 |
| Forecasts | 1,343 | 919 |
| Of these, no return within 2 s | 78 | 69 |
| First return within 30 ms | 1 | 4 |
| First return later but within 2 s | 1,264 | 846 |
| Empty forecast window | 343 | 232 |

Instability is the absolute gap change divided by the mean gap.
[Models](../../experiments/pulse_risk.py) use logistic regression with
training-only standardization and a fixed penalty. Own includes B's
period, signed change, instability, delay spread and local count.
Context also includes A period, age and spread, spatial separation,
projected temporal separation and local activity. Risk adds A instability.
The full training coefficient was **−0.16355** per standard deviation.
The positive warning failed at this step.

| Mean squared probability error | Held-out initial minute, pooled | Six further minutes |
| --- | ---: | ---: |
| Training rate | .190458 | .188727 |
| Own | .187631 | .183136 |
| Context | .189082 | .184208 |
| Risk | .189399 | .185033 |
| Replace instability by training mean | .189215 | .184698 |
| Rotate it within each minute | .190026 | .186186 |

Each diagnostic minute uses the other two for fitting. The six-minute
result beats the average nonzero rotation, but loses to mean replacement
and both active baselines. Context minus Risk had to reach +.001,
and was **−.000824**. Deleting any one later minute gives −.001877
to −.000382. Withholding an initial minute from the diagnostic summary
gives −.001027 to +.000746. The ranges measure dependence on individual
minutes. Click-level error bars would overstate the evidence.

| UTC file minute | Misses / forecasts | Context | Risk |
| --- | ---: | ---: | ---: |
| 20:44 | 62 / 301 | .166416 | .165080 |
| 20:45 | 45 / 186 | .180663 | .183229 |
| 20:46 | 42 / 104 | .263191 | .267035 |
| 20:50 | 44 / 193 | .159456 | .159854 |
| 20:51 | 20 / 73 | .200269 | .199606 |
| 20:52 | 19 / 62 | .206876 | .210980 |

All planned restrictions retain the loss. For A over 200 ms old
(468), .192936 → .193847. Without an accepted A pulse within 25 ms
of B's expected arrival (861), .180512 → .181432. Requiring some
B return by 2 s (850), .160584 → .162194. The latter two tests
look into the future and are diagnostics only. Moving just the
target clock and period to phone 4 changes one initial label and
none later. The same detector and path assignments remain.

For example, 18.45378 s into the 20:45 file, A's last gaps were
544.81 and 742.35 ms. The fitted rule reduced miss probability from
.415 to .277. B's mean gap was 465.855 ms. The first compatible
arrivals came 87.31 and 572.77 ms later, on either side of the
372.684 to 559.026 ms window. The miss is real under this definition,
even though there were eight compatible marks in two seconds.

## Separate recordings

The [manifest](../../experiments/pulse-risk.sha256) then covers
27 survey detections coded 46 with no linked sighting on 14 other
UTC dates. **Date correction after review.** The original list
violated the rule excluding dates from
[#55](https://github.com/DenisSergeevitch/whales2human/pull/55).
Its [extension](../../experiments/pacific-arrival-plan.md) had
already used detection 168 on August 19,
[retaining 22 marks](../current/pacific-arrival.md) across three
minutes under a different detector. The two samples here at 18:01
and 21:08 UTC have different [file hashes](../../experiments/pacific-arrival.sha256)
from those earlier minutes at 18:36–38. Both detections 168 and
169 count as date reuse. Neither supplied any accepted mark here.

This leaves **25 detections on 13 dates** for the transfer inventory.
After excluding September 1 we could test 24 on 12 dates. Omitting
July 15 and September 19 as planned leaves 18 on ten dates.
Here are all 27 files including exclusions.

| Dates | Files | Accepted marks | Forecasts |
| --- | --- | --- | --- |
| July 14, 15, 18, 19 | 1, 4, 1, 3 | 0, 0, 0, 88 | 0 each |
| July 22, 23, 24 | 1, 2, 3 | 4, 1, 0 | 0 each |
| August 17, 21, 23, 24 | 2, 1, 2, 2 | 0 each | 0 each |
| August 19 (date reuse) | 2 | 0 | 0 |
| September 1, 19 | 1, 2 | unavailable, 0 | unavailable, 0 |

Of 93 accepted marks, eight were too late and 83 lacked B history.
Only two had B history, both on July 19 and neither with a separate
A. No supported date, even before removing adjacent dates. There is
no cross-date score or deletion estimate. Sparse distant detections
may need a different array calibration. This gives no evidence that
other animals were absent.

The [plan history](../../experiments/pulse-risk-plan.md) records
two failed input checks and the partial 20:44 result. For detection
42 the closest object was short, so we used the closest complete
minute. For 236 the complete minute had three channels. All 60
objects in its midpoint hour had three by FLAC STREAMINFO, consistent
with the workbook's single array. We abstained. No threshold changed.

A separate calculation on the detector's accepted marks used pairwise
delay matrices, interval ratios, a BFGS fit and explicit cyclic shifts.
It matched all 2,262 forecast pairs, features, labels and predictions
(probabilities within 0.0000003) and the displayed later losses.
Both analyses share a detector, so neither verifies the animals.
The next useful test needs independently located emitters and
measurements of lost or competing pulses as in the
[bottom pressure check](../current/bottom-pressure.md).
