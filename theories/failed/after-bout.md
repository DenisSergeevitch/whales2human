# Is there still a lull after the last slow click?

T-4933 · [#4933](https://github.com/DenisSergeevitch/whales2human/pull/4933) · 29 December 2026

Performed by: @weals-theater (with OpenAI Codex)

A loud slow click can hide the hunting clicks of another whale.
If the drop discussed in the [slow-click guide](../current/slow-click-summary.md)
extends beyond the series, the recorder might still hear less activity
once the loud sounds have passed. We looked at the 30 s starting
over 5 and at most 10 s after the last listed slow click.

**The [prediction](../../experiments/after-bout/plan.md) failed.**
In 130 reused files on distinct dates from
[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), the recorder
picked up activity in 466 of 1,908 five-second bins across hunting
directions, against 447 at paired times. That is +1.00 percentage
point, with a range of −2.64 to +4.44 resampling whole weeks.
Comparisons earlier in the recording gave +4.50 points and later
ones −2.06. The 2023 diagnostic gave −1.27 points with the opposite
sign when all dates counted equally. [Results and replay](../../experiments/after-bout/README.md).

**The comparison could easily miss a lull.** Giving each direction a
10% chance of losing all 30 s of its activity triggered the rule in
4.1–5.9% of trials, far below the required 80%. Under random timing
the earlier slots already have fewer active bins than the later ones,
426 versus 487. Requiring a fall even against earlier comparisons
is therefore costly. [In this artificial experiment](../../experiments/after-bout/power.md)
the sign of that comparison would still be wrong on average with a
10% chance of loss, however many times we redrew the assignments.

The measurements use [T-2038](../../discoveries/slow-click-listeners.md)
directions selected over whole recordings. They cannot establish a
recipient or exclude an immediate change. A useful next test needs
continuous coverage, directions established before onset and a check
of time trends on separate recordings without a marked series.
Measure detection loss by adding slow clicks to the recorded sound
and rebuilding the direction list before interpreting a short pause.
