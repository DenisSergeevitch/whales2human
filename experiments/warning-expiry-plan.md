# Does the first-click warning work better before B is due?

T02 · @weals-theater with OpenAI Codex · 20 December 2026 UTC · exploratory

[#398](https://github.com/DenisSergeevitch/whales2human/pull/398)
reports 21 early starts in 61 alerts versus 21 in 341 other returns.
Its [rule](https://github.com/yes-i-like-pina-coladas/whales2human/blob/51ba3e96236e517696ed08aed5ccad671e9d05a4/experiments/first_beat_alarm.py)
combines already expired projections with those due in the next 250 ms.
[#394](https://github.com/DenisSergeevitch/whales2human/pull/394)
removed an increase for expired projections on a different target,
the next role with at least a second of lead. Here we test **within**
the first-click alert, before sorting cases by any later event.
We know the aggregate results and examples in both papers. We have
not computed this split. There is no new animal sample.

## Reproduce first

Use the [S19A](../SOURCES.md#s19a-retagged-deployment) retagged table
at aab40e2. Follow [the parent selector](https://github.com/yes-i-like-pina-coladas/whales2human/blob/51ba3e96236e517696ed08aed5ccad671e9d05a4/experiments/first_beat.py)
for incoming cues. One alphabetical tag per date. At 10 ms after
nonwearer A starts require a valid focal label and no other mark on
that tag within ±10 ms of onset. In the same REC, wearer B's last two
valid starts are 1 to 8 seconds apart, the latest within 8 seconds of A.
Project the next start by repeating that interval. Keep the parent
release buffers. Take the first wearer start after decision and within
6 s. Abstain on a disputed focal flag, release cutoff or another mark
within 2 ms of this start. Keep the earliest scored cue for each
distinct return. Match the 639 eligible cues, 493 scored and 402
distinct returns and the two pooled early counts above before interpreting
the new contrast. Report any mismatch.

## Test the split

At decision write d = projected time minus decision time. Among
the parent's alerts compare **still due** (0 ≤ d ≤ 250 ms) with
**expired** (d < 0). Keep d > 250 ms as a descriptive baseline.
Predict that still-due alerts more often precede B **strictly before
A's second click**. Missing click two is unknown. Independently
check B within 250 ms of decision inclusive so that A's actual gap
cannot set this endpoint. Use the same 402 targets throughout.
No change to the horizon after seeing outcomes.

Calculate the still-due fraction minus the expired fraction within
each date with both groups and average dates equally. Compare to
zero under relabelling within dates at fixed group counts. Show the
exact one-sided sign-flip tail of the date contrasts for context.
For a useful distinction require at least +0.10 on the click-two
endpoint, positive mean on the fixed endpoint, and positive click-two
mean after omitting any single contributing date. Require 10 alerts
of each kind overall and at least three dates with both, otherwise
inconclusive. Failure of any performance condition with enough support
retires this prediction. Include all individual misses in the replay.

Show pooled results separately on the familiar development dates
(2014 days 106, 114, 119 and 2015 days 061, 078, 085, 090) and on the
remaining previously used dates. No fitting or claim of validation.
Repeat after removing the largest date by alert count, and after
excluding ongoing wearer series, another intervening start and
ambiguous preceding B onsets. Check whether the combined signal
depends on one recording. Have a second analyst reconstruct from
the source. Roles may pool whales, clocks refer to the recorder,
and conditioning on a return cannot establish silence or reception.
