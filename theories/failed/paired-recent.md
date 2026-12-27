# The listener's latest movement beat a correction toward the caller

T-2915 · 25 December 2026 · @loglapa with Codex · [PR](https://github.com/DenisSergeevitch/whales2human/pull/2915) · retired

One second after a five-click call, we tried predicting the next
five seconds of vertical travel by repeating the presumed listener's
latest movement. **Moving that prediction up to 10 cm toward the
presumed caller's earlier movement increased error by 1.46 cm.**
It helped on one of three dates. Even a correction of the same size
toward zero did better than using the caller.

[The previous test](https://github.com/DenisSergeevitch/whales2human/pull/2913)
favored always adjusting over adjusting only after short gaps.
It used older listener history and only calls with matched sequence
positions. Following the timing concern in [#2897](https://github.com/DenisSergeevitch/whales2human/pull/2897),
we updated listener history and tested all links. See the
[listener guide](../current/listener-summary.md) and
[plan](../../experiments/paired-recent-plan.md) frozen at `8a9212cbf`.
No decision rule changed.

## What was measured

The [Bahamas search](../../experiments/paired-recent-archive.md)
found no qualifying new pair. We reused Dominica Sperm Whale Project
observations via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture).
All three 2015 dates have known outcomes. Overlapping views including
S01 count together. No training or holdout.

Of 245 [timing and gap matches](paired-context.md), 107 failed role
checks, four were disputed and 11 had other click counts. All 123
remaining links passed sensor checks. A has wearer credit and B a
nonfocal mark. Retrospective matching cannot establish who emitted a
click, direct arrival, sensor delay, hearing or the order of any reaction.

At B's last mark plus a second, floored to a tenth, take the past five
seconds through that tick. Subtract the first one-second median depth
from the last. Compare this with the same displacement over the next
50 ticks. Positive is down. The step moves B's forecast toward A's
five-second displacement ending strictly before A's start minus 0.8 s.
Average absolute errors by call within date and equally across dates.

| Date | Calls | Latest B (m) | Toward A | Toward zero | Gain toward A if date omitted (cm) |
| --- | ---: | ---: | ---: | ---: | ---: |
| March 19 | 6 | .25885 | .29385 | .24339 | −0.44 |
| March 31 | 72 | .27315 | .26399 | .27470 | −2.65 |
| April 1 | 45 | .30836 | .32634 | .33492 | −1.29 |
| Equal dates | 123 | .28012 | .29473 | .28434 | |

The step won 59 times and lost 64. On CSV lines 1474 → 1333, B
rose 0.349 m. Repeating 0.350 m was close. Adjusting to 0.450 m
overshot. On 1350 → 1478 a forecast of 1.039 m down improved to
0.939 m down but missed the observed 0.031 m rise.

## What survived the checks?

- Pulling toward B's own pre-call displacement gave .30703 m.
  Cycling A within listener tag gave .30213 m. Before the call the
  step actually helped (.31351 to .30323 m). Shared dive phase could
  create apparent coordination. Later B marks fell in 101 windows.
- A preceding linked call within five seconds on both clocks marked
  65 short gaps, with 57 later-mark windows. The step lost 3.62 cm
  there and 0.26 cm on the other 58 calls (44 with later marks).
  Applying it only on short gaps gave .29402 m overall and only
  elsewhere .28083 m. Each subset weights dates anew.
- No rerun changed membership or spacing labels. Extra error in mm
  was 6.21 with a 5 cm cap, 17.11 with means, 22.51 and 0.81 issuing
  half a second earlier and later, 18.83 and 11.95 shifting pre-call
  cutoffs earlier and later, and 14.60 with 0.1 s clock tolerance.
  The descriptive date sign tail was 7/8. Even unanimity gives only
  1/8, and adjacent calls share movement windows.

## Why this differs from the earlier result

After scoring we also held the [earlier sample and weights](../../experiments/README.md#paired-recent)
fixed. The change in history alone reduced the apparent benefit.

| Sample and weights | Older B | Older B adjusted | Latest B | Latest B adjusted |
| --- | ---: | ---: | ---: | ---: |
| 57 calls, eight matched groups | .43976 | .40176 | .37161 | .36333 |
| 123 calls, equal dates | .35250 | .36333 | .28012 | .29473 |

On the matched sample, updating B cut the gain from 3.80 cm to
0.83 cm. On all calls the step already lost with older history.
The sign change cannot be attributed to fresher history alone.

[Replay](../../experiments/README.md#paired-recent) prints every
forecast and error. Independent rational gap matching and scalar
depth calculations reproduced all 123 links, flags, histories, targets
and eleven errors per case with medians and means. This rejects the
forecast ranking on these calls. A behavioral test still needs unused
dives with synchronized continuous audio and depth on both tags,
verified callers and direct arrivals.
