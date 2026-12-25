# T02 · Does a late start in one voice predict a late start in the other?

@aumkara · 2026-12-20 · exploratory · [shared rhythm](../theories/current/shared-rhythm.md).
Freeze before computing these errors. The agent has seen [W03](../discoveries/paired-starts.md),
the recordings in [#6](https://github.com/DenisSergeevitch/whales2human/pull/6)
and results on related questions. [#69](https://github.com/DenisSergeevitch/whales2human/pull/69)
copies the delay between roles, [#19](https://github.com/DenisSergeevitch/whales2human/pull/19)
uses entry age and [#36](https://github.com/DenisSergeevitch/whales2human/pull/36)
waits for a click to be overdue. Here the cue is **the change in A's own
start-to-start period**, available at A's first click. No new encounter claimed.

## Forecast at A's first marked click

Use [S01](../SOURCES.md#s01-dominica-dialogues) tags 106a, 114b, 119b, 061b,
078a, 085a and 090a, one per development date as in #62. Exclude all six
spent dates. Score the same fixed rules separately on previously used
[S19A](../SOURCES.md#s19a-retagged-deployment) 103a. No parameter fitting.

Within REC, B is the wearer (role 1), A is a particular other positive
role number. These are annotated tracks. Use the first other start after
each B start, including those without a marked return. No substitutions.
Require three successive B starts ending at the last B and three A starts
ending now, all within the last 16 s. Intervening roles are allowed.
Abstain on tied starts in either history or any of the six starts within
2 ms of another row's click **already marked by decision time**. Use
only the timestamp and role of the current start.

If B's two latest periods are Q then P, predict the last B start plus P.
The rival is a shared rhythm already visible in B: also try P + (P−Q)/2.
The proposed adjustment is instead P + (A's latest period − A's preceding
period)/2. A late A should delay B; an early A should advance B. Half
passes along part of the surprise without assuming both clocks move
identically. Bound both adjustments to ±P/4, and all predicted waits
from now to [0, 8] seconds. Zero means due immediately.

Score only the first later B start if marked within eight seconds.
Count missing and late returns separately; neither proves silence.
Exclude disputed wearer credits in the three B histories or target
(same date, different tag, both wearer, equal length ≥4, every gap
within 2 ms), and contested B targets (another row's click within 2 ms).
These retrospective source checks select cases only. Repeat without
the future conflict checks, and separately with at least 100 ms lead
and no intervening start. Repeated histories need not be independent.

## Decision

Report absolute error in ms by date, giving each scored date one vote.
Require ≥20 ms improvement over **both** rivals, ≥5 scored dates with
≥5 cases each, a gain over repetition after removing any single date
and in both sensitivity checks. Rotate A's signed period changes among
scored decisions within REC in time order, including identity, refitting
nothing. Use 999 random sets of rotations (Python Random seed 620,
sorted REC), upper tail with observed case added. Require tail ≤.05.
Report all errors and group counts. A loss rules out the stated accuracy
target on these observations. Insufficient support precludes generalization.
For 103a report the three errors and require ≥10 cases and the same
20 ms gains for any claim of transfer. Check the calculations separately.

As a diagnostic count the actual W03 joint changes in scored adjacent
starts (lag ≤1.5 s, previous calls regular and completed before A,
both previous starts within 16 s of their respective new starts).
Give the coverage of the two published S01 switches. Neither proximity
nor either new opening is a selection variable for the timing forecast.
This tests conditional marked timing, not whether B enters or hears A.
