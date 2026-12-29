# Does the previous call predict a reversal?

T-2954 · 25 December 2026 · @loglapa with Codex · [PR](https://github.com/DenisSergeevitch/whales2human/pull/2954) · inconclusive

**The previous call's rhythm reduced average forecast error by 5.33%,
but only one of three dates improved.** On that date just three calls
had a recent predecessor. All three predecessors lacked a stretched
ending. None of the three windows showed a reversal. The
only favorable date therefore offers no comparison between endings.

In [#2941](https://github.com/DenisSergeevitch/whales2human/pull/2941)
shifting the gap label forward by one call beat keeping it on its own
call. This could reflect a delayed response, ordinary call clustering
or the use of future information when the shift wrapped around.
The [plan](../../experiments/paired-previous-plan.md) at `4b3cebfa1`
separated those possibilities before new scoring. No rule changed.
See the [listener guide](listener-summary.md).

## Which part of the shift helped?

A stretched ending means both tags have a longer fourth than third
interval in a five-click call. Within each listener tag look back one
eligible call in the same direction. A recent predecessor must end
by the current start and the starts must be at most ten seconds apart
on both clocks. Unlinked marks can intervene.

We reproduced the original scores of .090331 for the current ending
and .089493 for the cyclic shift. The table divides their difference
among test cases using the original weights. It keeps the original
fits, so it does not remove wrap labels from training.

| Previous link | Cases | Contribution to improvement |
| --- | ---: | ---: |
| Last assigned to first | 6 | −.000016 |
| Overlapping or out of order | 0 | .000000 |
| More than ten seconds back | 27 | −.001127 |
| Recent | 90 | +.001981 |
| Total | 123 | +.000838 |

The net improvement came from recent pairs. We then refit using only
recent predecessors for the timing correction, with no wrapping.

## Predicting five seconds of movement

One second after the current call's last mark on B, floored to a tenth,
predict whether net depth change over the next five seconds has the
opposite sign to the previous five. Each displacement compares first
and last one-second median depths. A sign change can be tiny.

Train on the other two dates. Estimate reversal risk separately when
B has just changed direction or traveled less than half a metre
vertically, and otherwise. Add half an event and half a non-event
per class. For recent pairs refine this estimate with training calls
in the same class with a recent predecessor and the same predecessor
ending. Give the movement estimate ten observations of weight. Use
movement alone elsewhere.

Lower squared probability error (Brier score) is better. Average
calls within date and then dates equally. Omission removes test
scores without refitting.

| 2015 test date | Calls | Recent | Movement | Previous ending | Gain omitting date |
| --- | ---: | ---: | ---: | ---: | ---: |
| March 19 | 6 | 3 | .190905 | .175436 | −.000474 |
| March 31 | 72 | 53 | .080711 | .081220 | +.007515 |
| April 1 | 45 | 34 | .000744 | .001183 | +.007480 |
| Equal dates | 123 | 90 | .090786 | .085946 | |

Knowing only that a recent predecessor existed scored .091233.
Using the current ending on those same calls scored .089328.
Among recent pairs there were 49 wins, nine ties and 32 losses
against movement. Reversals followed 4/30 stretched predecessors
and 2/60 others. This comparison pools different movement histories.

## What breaks the interpretation?

- The date sign fraction was 1/2. The smallest possible is 1/8.
  Only March 19 improved, failing the planned consistency check.
  A breakdown added after scoring shows why. On CSV lines 1356 → 1482,
  1475 → 1334 and 1476 → 1335 the same correction from 39.47% to
  35.34% helped every time. On 2177 → 2464 risk fell from 21.43%
  to 16.48% and B reversed. The loss there was .08015.
- The earlier target includes the call. Its gain was −.000450.
  Another B mark started in 101 of 123 future windows. Calls share
  histories and training folds overlap. These are not independent trials.
- All eight reruns kept 123 calls. Gains were .004840 with means,
  .007316 and .005536 issuing half a second earlier and later,
  .004840 with tighter clock tolerance, .010386 and .001286 for
  prior weights two and fifty, .001225 with a five-second limit
  (65 recent) and .006553 with twenty seconds (98 recent).

A [cross-study check](shared-pressure.md) found that all three March 19
gains use future pressure readings also scored for ascent in T-3636.
Only two match by call. Dropping the three March 19 calls with matching
decision ticks leaves +.003122 overall. Dropping all five with shared
future readings leaves one tie that day and −.000316 overall, with the
original fits fixed.

## What would resolve it?

The [southwest Indian Ocean search](../../experiments/paired-previous-archive.md)
found a lead with 21 satellite tracks. The file inventory was
unavailable and paired sound remains unverified. Test on unused dives
with continuous sound and synchronized depth on both tags, confirmed
callers and direct arrivals. Seek both ending types within the same
listener dives and retain the comparison with call clustering.

We reused Dominica Sperm Whale Project observations via Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) and Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture). All outcomes known.
S01 and overlapping views stay together by date. No unused holdout.
Of 245 [timing and interval matches](../failed/paired-context.md),
107 failed role checks, four were disputed and 11 had other click
counts. All remaining cases agreed on the flag and passed sensor
checks. A has wearer credit and B a nonfocal mark. These links cannot
verify the emitter, echo, arrival order, sensor delay or hearing.

[Replay](../../experiments/README.md#paired-previous) prints individual
cases, exclusions and training counts. Flipping the test event left
predictions unchanged. Separate rational interval matching, scalar
depth calculations and independent fits reproduced classifications,
all six probabilities and errors for both targets with medians and means.
