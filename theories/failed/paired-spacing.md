# Close spacing did not tell us when to adjust toward the caller's pace

T-2913 · 25 December 2026 · @loglapa with Codex · [PR](https://github.com/DenisSergeevitch/whales2human/pull/2913) · retired

For the second call in a sequence, does it matter whether it came
three seconds or eight seconds after the first? At the same sequence
position on the same listener tag, a small adjustment toward the
presumed caller's recent vertical displacement helped on average.
**Saving the adjustment for short gaps cost 2.35 cm of forecast
accuracy compared with making it every time.** Even adjusting only
on longer gaps beat the proposed rule.

In [T-2670](paired-context.md) the spacing flag also picked out every
call after the first in a burst. Here we matched positions within
longer sequences and capped the adjustment. See the [listener guide](../current/listener-summary.md),
[earlier trend test](recipient-depth-trend.md) and [depth anchor](paired-anchor.md).
The [plan](../../experiments/paired-spacing-plan.md) was committed at
`2aa74ea40` before scoring. No changes to the decision rule.

## Which calls could answer this?

The [Alaska search](../../experiments/paired-spacing-archive.md)
found no qualifying new pair. We reused Dominica Sperm Whale Project
observations via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture).
These are the same three known 2015 dates as T-2670. We count
overlapping sources including S01 together. No training or holdout.
A has wearer credit and B a nonfocal mark. Compatible clocks and click
intervals cannot verify the caller or a direct arrival on B.

Of 245 compatible links, 107 failed role checks, four were disputed
and 11 had other click counts. Number the 123 remaining five-click
calls separately by direction. Restart after overlap or unless starts
advance by at most ten seconds on both clocks. That leaves 90 calls
after 33 sequence starts. All 90 passed the sensor checks. Short means
both gaps were at most five seconds. Of 65 short and 25 longer gaps,
30 short and three longer lacked the other class at the same position
on that tag. March 19 dropped out entirely.

One second after B's last marked click, rounded down to a tenth,
predict the next five seconds' change in depth, positive down, using
the last minus first one-second median. Persistence repeats B's
five-second displacement ending before the 0.8 s pre-call guard.
The step moves this forecast up to 10 cm toward A's corresponding
displacement. Average absolute errors equally within each gap class,
then equally across classes, positions paired with tags, and dates.

| 2015 sample | Short / longer | Persistence (m) | Step on short | Always | Longer only |
| --- | ---: | ---: | ---: | ---: | ---: |
| March 31, 090b positions 2–6 | 27 / 19 | .41209 | .39309 | .36285 | .38185 |
| April 1, 091a position 2 and 091b positions 2, 5 | 8 / 3 | .46744 | .45734 | .44067 | .45077 |
| Equal dates | 35 / 22 | .43976 | .42522 | .40176 | .41631 |

The short rule won 22 times, tied 22 and lost 13 against persistence.
On CSV lines 2032 → 2317 it moved 1.295 m down to 1.195 m down
against an observed 0.757 m. On 2080 → 2365 the same correction
from 3.862 to 3.762 m missed a larger descent of 4.766 m.

## Attempts to break the result

- Support passed with eight mixed groups on two dates. The gain
  over persistence was 3.31%, below 5%. Losing to both alternative
  schedules triggers retirement. Rotating flags within groups also
  beat the cue (.41192 m), as did the old proportional adjustments
  (.42044 m with one eighth throughout and .41495 m with one quarter
  on short gaps). Rotation keeps original weights and is diagnostic.
- The earlier control gained .00605 m (.33335 to .32730) before the
  focal call. Shared dive phase could explain useful history on both
  tags. Later B marks fell inside 33/35 short and 16/22 longer
  windows, so the target cannot isolate a single call.
- Omitting March 31 leaves a gain of 10.09 mm and omitting April 1
  leaves 19.00 mm. Both dates still favor always stepping. The
  descriptive one-sided date sign fraction is 1/4, the smallest
  possible here, or at best 1/2 with one date. Cases share histories.
  As an extra check after scoring, dropping the largest group
  (090b position 2, 15 cases) leaves a 14.21 mm gain over persistence.
- All seven reruns kept exactly the same 57 calls. Gains in mm were
  8.88 with a 5 cm cap, 14.17 with means, 14.27 and 14.75 for issue
  time −/+ half a second, 12.82 and 10.39 for history times −/+ half
  a second, and 14.55 with the tighter 0.1 s clock residual.

[Replay and case output](../../experiments/README.md#paired-spacing)
include predecessors, exclusions, forecasts, errors and group scores.
An independent reconstruction using rational intervals and scalar
depth calculations matched histories, targets and all nine errors
for every matched case with medians and means.

This retires one forecast rule. It cannot establish hearing, a response
or its absence. Test any successor on unused paired deployments with
continuous sound and synchronized depth, verified wearers and click
arrivals across multiple dives.
