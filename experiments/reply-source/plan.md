# Can both speakers be traced through a possible clarification?

Exploratory transfer by @ildarshidullin-png and OpenAI Codex. Freeze before
looking at the return outcomes. Keep [T-357's rule](../clarification-repeat/plan.md)
and [scorer](../clarification-repeat/repair.py). The original 2014–16
annotations and birth are spent. [S04](../../SOURCES.md#s04-may-recordings)
is new to this test, already used in other analyses. We know
[#202](https://github.com/DenisSergeevitch/whales2human/pull/202)
reported 22 linked codas with only 11 complementary focal labels.
No training or reserved dates. Keep 20 and 23 May 2018 separate, all
views of each day together. This cannot clear the four-date floor.

## Source test first

1. Reproduce [T-202](../sensor_shape.py) on all seven paired-view sheets
   and FLACs in [its manifest](../sensor-shape.sha256), one May date.
   Unique full gap matches (at least four clicks, 2 ms per gap on a
   60 kHz grid), at least four anchors per clip pair, onset within
   15 ms of the other anchors' median offset, ±1 s decoys. Check the
   first three clicks on both receivers for peak/background ≥3 within
   ±2 ms, clipping and +30 ms decoys. Timing links the recordings.
   It cannot tell who spoke.
2. Count a paired candidate only with exactly one wearer credit on
   **each** event, alternating, same uninterrupted order on both sheets,
   all original timing and quality gates on both views. Count once, on
   the initiating wearer's clock, trying each wearer as initiator.
   Report the funnel before requiring local signal support (at least
   two of the three positions supported on both tags without clipping).
   A conflict, missing link or intervening mark blocks a chain.
   Even this is a source proxy unless direct paths and distinct emitters
   are independently established. Missing marks never establish silence.
3. Separately replay on the [27 launch sheets](../inputs.sha256).
   A is focal, B any nonfocal emission, not a known individual.
   Keep every row as an adjacency barrier, including unknowns. Check
   pulse collisions within the clip and disputed wearer credit across
   tags using all 30 sheets. Repeat without sw140b_27 and sw143a_8
   (disputed assignments in [T-493](../may_join.py)). No joining clip
   clocks or using time gaps to invent speakers.

## Forecast and failure

At B0's annotated end after A0, does fewer clicks than A0 predict
a slower same-form A1 more often than equal clicks? Conditional on
a marked return. Require consecutive starts with ≥3 clicks and positive
intervals, 0.1–10 s end-to-start throughout. Reject shared pulses and
opposite-role copies at 2 ms. Repeat means equal count and normalized
gap total variation ≤0.10. Slow requires duration ≥1.10 times A0 and
no shorter minimum gap. Only after a short B0 and slow A1, test if a
form match at B1's end predicts a switch at A2 versus a nonmatch.
Record failures and all observed fifth turns. No inference of intent.

Ordinary repetition and prior pace can mimic repair. Use T-357's
nearest unused equal-count control within clip, initiator and prior
A count, A durations within a factor 1.20, decision times within
60 s and no shared rows per pair. Score date-mean paired risk difference
and show date omissions, ≥250 ms lead, disjoint windows, cue rotation,
speedups, any repeat and longer replies. Retain the original decision
rule, including ≥20 pairs, ≥4 dates and ≥5 discordances per step.
Insufficient support means inconclusive, never zero risk. Recount
independently from the worksheets. Report coverage by cue and row.

Run from the root with the 30 worksheets and seven audio files under
`$D/S04` outside Git. Save inputs by their original names.

```sh
python3 -I experiments/reply-source/transfer.py "$D" --details
```
