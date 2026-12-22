# Can pulse mismatch flag a mark outside both recent tracks at similar elapsed times?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory plan before scoring

Test rejection of both recent worksheet rows, with no access to their
eventual endings. Compare pulse mismatch against recency, rhythm and level
inside 100 ms age bands. [#636](https://github.com/DenisSergeevitch/whales2human/pull/636) and [#652](https://github.com/DenisSergeevitch/whales2human/pull/652) charged outside rows as errors in
forced choices, while [#589](https://github.com/DenisSergeevitch/whales2human/pull/589) asked about focal status.

Reuse [S04](../SOURCES.md#s04-may-recordings), including previously inspected
timings and sound. Use the 27 launch clips of 20 and 23 May, scoring dates
separately. Use first-sheet rows as anonymous tracks and round marks to 60
kHz samples. No fitting. Repeated clicks, paths and clips on one date cannot
supply independent encounters. This tests measurement. There is no secure
individual or recipient assignment, hearing test or behavior forecast.

Before each mark keep the two rows with most recent past marks among those
with at least two past marks, last seen within three seconds. Resolve recency
ties by sheet order. Use the last two pulses of each. Exclude a target or
reference ≤6 ms from another mark, or missing any nonzero window. Condition
on those quality checks retrospectively. Score at target +3 ms, with no
target label, Focal or row length. Outside means belonging to neither row,
including a return to an older row. A new row may still be the same whale.

Locate the first largest absolute deviation from the mean over ±2 ms. Demean
and normalize ±1 ms around that peak. Suspicion of an outside row is one
minus the better of the two mean absolute correlations against that row's
pulses, maximizing each over ±15 samples with zero padding. Rivals use lower
of two mean absolute dB distances, lower absolute log ratio of elapsed to
last row gap, or elapsed time from the more recent row. A changed path might
mimic departure. A long gap alone might do as well.

Pair each outside event with every inside event in the same clip and same 100
ms bin of elapsed time from the latest reference (floor). Count higher
outside score as a win, ties within 1e-9 half. Average wins per outside event
then equally across matched outside events. Require at least 20 matched
outside events per date or inconclusive. Seek >65% and a lead over all three
alternatives on each date and pooled deleting each recorder, else retire.
Also check only outside events starting rows, only elapsed times <500 ms and
pairs with no shared reference or target mark. These dependent comparisons
measure ranking, not calibrated rejection rates.

Report losses, exclusions, file dependence and examples. Recount the primary
comparison separately with another decoder. Require new recordings before
generalizing.
