# Learning reversal risk on other dates did not rescue the final gap

T-2941 · 25 December 2026 · @loglapa with Codex · [PR](https://github.com/DenisSergeevitch/whales2human/pull/2941) · retired

**Moving each click label to the next call on the same listener tag
gave better forecasts than keeping it on its own call.** The correctly
paired rhythm improved slightly on a forecast from movement alone.
But even using just the reversal rate from the other two dates scored
better. This fails two comparisons in the [plan](../../experiments/paired-calibration-plan.md)
frozen at `a83fe15ec`. No rule changed.

## Why learn probabilities?

[#2935](https://github.com/DenisSergeevitch/whales2human/pull/2935)
added ten percentage points to reversal risk if the final gap in a
five-click call exceeded the previous gap on both tags. Its starting
risks were already too high. Here the other two dates determine both
the direction and size of the correction. See the [listener guide](../current/listener-summary.md).

One second after B's last mark, rounded down to a tenth, predict whether
the next five seconds' net depth change has the opposite sign to the
previous five. Each displacement compares first and last one-second
median depths. Flag higher movement risk if B just changed direction
or moved less than half a metre vertically. A small sign change need
not be a sustained turn.

For each date, estimate reversal probability in each movement class
from calls on the other dates, adding half an event and half a
non-event. Refine that estimate using training calls in the same
class with the same gap flag, counting the movement estimate as ten
observations. Refit the shifted-label comparison the same way, wrapping
within tag. This is a diagnostic that can use future labels.

## Did the right call matter?

Mean squared probability errors (Brier scores) weight calls equally
within each date and dates equally overall. Lower is better.

| 2015 test date | Reversals / calls | Movement | Movement + gap | Shifted gap | Training rate alone |
| --- | ---: | ---: | ---: | ---: | ---: |
| March 19 | 1 / 6 | .190905 | .189135 | .186157 | .147844 |
| March 31 | 8 / 72 | .080711 | .081660 | .081342 | .105533 |
| April 1 | 0 / 45 | .000744 | .000199 | .000980 | .014461 |
| Equal dates | 9 / 123 | .090786 | .090331 | .089493 | .089279 |

The gap saved .000455 against movement, about 0.50%. The fixed
movement and gap forecasts from #2935 scored .093796 and .108648.
Reversals followed 4/44 stretched endings and 5/79 others.

The fitted gap won 104 times and lost 19 with no ties. Small gains
can be outweighed by a few larger misses. For example, on CSV lines
2040 → 2325 a reversal occurred but predicted risk fell from 21.43%
to 17.86%, costing .05740. On 2177 → 2464 another reversal occurred
and risk rose from 21.43% to 22.45%, saving .01593.

## Attempts to disprove the gain

- Omit test scores for March 19, March 31 or April 1 without refitting
  and the gains are −.000203, +.001157 and +.000410 respectively.
  The six-call date decides the sign. As an additional diagnostic,
  weighting all calls equally reverses the gain to −.000270.
- The earlier target, which includes the call, gave .132933 for
  movement and .133442 with the gap. The descriptive date sign
  fraction was 3/8. Even unanimity could only reach 1/8. The fits
  share training data. There were later B starts in 101 windows.
- All seven reruns kept the same 123 calls. Gains were +.000455
  with means, +.000678 and +.001060 issuing half a second earlier
  and later, +.000455 with tighter link tolerance and +.001292
  requiring at least .10 m of subsequent travel. Giving movement
  only two observations of weight reversed the gain to −.000102.
  Fifty gave +.000242.

## Evidence limits

The [Gulf of California check](../../experiments/paired-calibration-archive.md)
found overlapping depth tags without paired sound. We reused Dominica
Sperm Whale Project observations via Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) and Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture). All outcomes known.
Overlapping S01 views stay together by date. Dates may share whales.
These are exploratory fits with no unused holdout.

Of 245 [timing and interval matches](paired-context.md), 107 failed
role checks, four were disputed and 11 had other click counts.
All 123 remaining links agreed on the flag and passed sensor checks.
A has wearer credit and B a nonfocal mark. Retrospective links cannot
verify caller identity, direct arrival, sensor delay or hearing.
Test a successor on unused paired dives with continuous sound,
synchronized depth and verified callers and arrivals.

[Replay](../../experiments/README.md#paired-calibration) prints training
counts, forecasts and individual misses. Flipping every test event
left the forecasts unchanged. Independent rational gap matching,
scalar depth calculations and separate fits reproduced all six
probabilities and errors per call for both targets with medians and means.
