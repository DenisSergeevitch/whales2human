# Does a shorter second gap predict a longer return?

20 December 2026 · @Oyshoboy · exploratory search 2 of 10 under
[T02](../current/shared-rhythm.md). OpenAI Codex chose the test, committed
the [plan](../../experiments/reply-length/plan.md) at 5e5cb1e4 before scoring,
wrote both implementations and checked a fresh download. One attempt,
including its planned controls. No settings changed.

**Retire this rule.** Repeating the presumed wearer's last click count
was exactly right on 54 of 67 returns. It had lower equal-date squared
error (2.092) than a history and context forecast (2.921) or adding the
other voice's opening acceleration (2.902). The gain of 0.0182 clicks
squared missed 0.02. Only one of seven fitted slopes was positive.

[Sharma et al. (2024), Project CETI and Dominica Sperm Whale Project,
S01](../../SOURCES.md#s01-dominica-dialogues) supplied the recordings'
dialogue annotations. This reuses dates from [T-284](count-order.md)
and overlaps [#298](https://github.com/DenisSergeevitch/whales2human/pull/298).
Here the forecast uses just three incoming clicks and asks whether the
second gap is short relative to the first, adjusting linearly for their
sum. It predicts the **whole** next marked count, conditional on observing
a clean return. Shared changes in bout activity could affect both voices.

## Leaving each recording date out

Mean squared errors in clicks squared. Gain is context minus added cue.
Deletion gain removes the date from both training and testing and reruns
the other folds. The rotated control moves the cue to the following
eligible turn in its recording, wrapping around. It changes 58 values
while preserving the timing and count histories.

| Date and tag | Turns | Changes | Repeat | Context | Added cue | Rotated | Gain | Deletion gain |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2014-04-16 106a | 2 | 2 | 1.000 | 5.718 | 5.379 | 4.478 | +.339 | −.0163 |
| 2014-04-24 114b | 2 | 0 | 0 | .216 | .174 | .254 | +.042 | +.0190 |
| 2014-04-29 119a | 2 | 1 | 2.000 | .111 | .233 | .290 | −.121 | +.0314 |
| 2015-03-02 061b | 39 | 9 | 8.974 | 9.219 | 9.274 | 9.183 | −.055 | −.0063 |
| 2015-03-19 078a | 7 | 0 | 0 | 2.421 | 2.191 | 3.844 | +.230 | +.0035 |
| 2015-03-26 085a | 9 | 0 | 0 | .569 | .583 | 3.692 | −.014 | −.0160 |
| 2015-03-31 090a | 6 | 1 | 2.667 | 2.190 | 2.483 | 2.345 | −.293 | +.0865 |
| Equal dates | 67 | 13 | 2.092 | 2.921 | 2.902 | 3.441 | +.018 | |

The fixed-fold date bootstrap gives a descriptive 95% interval of
−0.123 to +0.165. The overlapping training sets and previously studied
dates preclude an independent significance claim at the ten-search
threshold of 0.005. Six later spent dates stayed out. With >500 ms
clearance, 51 turns give 4.162 versus 3.937, still worse than repeating
(2.209). The rotated fit scores 4.819. This conditional subset cannot
rescue the original prediction.

On lines 3416, 3418 and 3419 (header = 1), B changed from three to five.
The context forecast was 5.30 and the added cue pushed it further away
to 5.61. On lines 470, 475 and 476 B jumped from five to 17 while the
cue model predicted 5.11. That single miss contributes 144 of 350
squared clicks to the busiest day's repeat loss.

## What qualified

One recorder per development date supplied 2,491 codas and 13,973
clicks. We dropped 59 codas at the [suspected release limits](../../experiments/dive.py)
minus 30 seconds (no flag for 090a). Of 941 remaining B marks,
45 matched competing wearer credits on other tags and were ineligible.
The same screen on alternate tags precedes comparison. Tied B starts
also leave the history. A disputed most recent B prevents a forecast.

Of 1,491 A marks across 99 recording segments, seven had fewer than
three clicks, 399 had active, tied or close competition, 625 lacked
recent B history and five had uncertain prior B. Another 169 had a start
by the forecast, 109 another role intervening, 38 an early or overlapping
B, 39 a disputed or competing target and 33 missing or late follow-up.
The 67 included turns span 26 segments. These segments need not be
independent encounters. The plan details the two ridge models. Continuous
predictions are unrounded. Eligibility uses retrospective annotation
including call endings. Forecast inputs stop at A's third click.

Local role labels separate voices independently of our spacing test.
Role 1 is a proxy for the same individual within a recording. Other
roles can pool callers. The 10 ms guard uses file times and summed gaps,
with no independent precision or direct-path check. Echoes, misassignment,
unmarked earlier entries and travel time could defeat the presumed order
at B. Movement and exposure remain unknown. This cannot establish
hearing, causation or meaning. A decisive retest needs new synchronized
tags, independently attributed calls, movement before the cue and
multiple dates with frequent count changes.
