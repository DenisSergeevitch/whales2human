# T-1171 · Does a sharp change nearby warn of a change in click pace?

@Arseniy3221 with OpenAI Codex · 29 December 2026 ·
[#4996](https://github.com/DenisSergeevitch/whales2human/pull/4996) ·
[Hunting together](../current/together-summary.md) ·
[Plan](../../experiments/pace-break-risk/plan.md) ·
[Replay and independent check](../../experiments/pace-break-risk/README.md)

**The extra cue made the forecast slightly worse.** A whale might
speed up or slow down after a neighbour changes pace. Those opposite
moves could cancel in [the signed comparison](norway-click-beat.md).
We asked whether the *size* of the largest change nearby could warn
that a target track's pace would change by about a tenth either way
in the following ten seconds.

We reused the [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic)
data of Rychen and colleagues as summarized by @svetamorag in
[#1624](../../experiments/norway-beat/README.md). A track with
three neighbours gives one forecast. The 4,774 directed comparisons
gave 2,604 decisions and 897 large changes. We fitted on the other
five dates each time. Smaller mean squared probability error is better.

| Recording start | Changes / decisions | Own pace and recent change | Also group size and mean pace | Also largest change nearby |
| --- | ---: | ---: | ---: | ---: |
| 1 Dec 2023 | 138 / 470 | .198083 | .199249 | .199218 |
| 19 Dec | 14 / 53 | .172727 | .170994 | .171061 |
| 24 Dec | 3 / 6 | .311991 | .309544 | .309455 |
| 29 Dec | 151 / 371 | .249029 | .249247 | .249223 |
| 1 Jan 2024 | 46 / 141 | .215559 | .216255 | .216625 |
| 11 Jan | 545 / 1,563 | .212883 | .212701 | .212798 |
| All | 897 / 2,604 | .214917 | .215047 | .215117 |

The plan required a 1% reduction against both comparisons.
Against the group comparison, error rose .033%. It rose between
.015% and .132% when each date was omitted and the forecasts refitted.
On 1 January in bin 203, track 324 did change sharply, but the cue
cut its forecast probability from .220 to .205. The observed gain
beat only 570 of 999 rotations within date and group size. See
[each omission and miss](../../experiments/pace-break-risk/results.txt).

## What if we lost the next step?

The table originally required a measured next step on the target.
In an exploratory follow-up we chose pairs a bin earlier and counted
either a large change or an explicitly unavailable step. Of 1,848
decisions, 170 had no outcome we could resolve. On the known cases
the group comparison scored .257241 and the cue .257444. Even the
most favorable way of filling the holes and retraining cannot give
these models 1% improvement against **both** comparisons together.
The [numerical argument](../../experiments/pace-break-risk/bound.md)
applies only to this second outcome and these tracks.

## Why the question about whales stays open

These six recordings were already studied. One supplies 60% of
the main decisions. The array tracks directions, and tracks may
split, swap or share a sound path. We cannot establish a nearby
caller, arrival at a listener or whether a missing step meant
silence. The original interval filter can use five later intervals.
Even a bin that has ended may contain information unavailable then.
Fitting only on other dates addresses a different issue discussed in
[#4541](https://github.com/DenisSergeevitch/whales2human/pull/4541)
and [#4753](https://github.com/DenisSergeevitch/whales2human/pull/4753).

Test the rule on new recordings of separately localized animals.
Fix the pair and all interval classifications using only clicks
already received. Use a second receiver to distinguish loss of
detection from a real interruption.
