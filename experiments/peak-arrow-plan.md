# Do earlier peaks beat later peaks?

@TeaOwl with Codex. Exploratory challenge to [T-119](../theories/failed/buzz-peaks.md).
Both Norwegian test dates and the parent results including its favorable
30 s history buffer are known. No new score examined. Shared prey conditions
could make a later, impossible cue just as useful.

Use the unchanged T-119 reader, clocks, eligibility, ridge fits (2005 only),
clipping and equal weights per date then recipient tag. At each B buzz start
on July 1 and 5 of 2017 use the immediately previous B buzz ending 30 to 600 s
earlier and the latest A buzz ending 30 to 600 s earlier on the other tag.
Require B to finish by the common cutoff. Predict square root pitch variance
during B from context (20 columns) or context plus log(1 + A rate peaks).
Retain the learned slope even though it was negative. Compare repeat and
own history too. These are tag assignments from classified feeding records,
without independent acoustic localization or evidence of receipt.

For the diagnostic only, require the first A start 30 to 600 s after B ends,
breaking ties by key. Require a valid classified buzz ending by cutoff,
without searching past a failed candidate. Swap only the peak count for
that later count in the trained full model. This uses hindsight to select
a common evaluation set. It cannot be deployed. A later buzz might itself
follow B. Duration and time separation can differ. Repeat with both delays
and both A durations within a factor of two respectively.

Require 20 bracketed B events and five distinct earlier and five distinct
later cues per date or call support inconclusive. Earlier must beat both
context and substitution by at least 2% of context MSE on each date
(parent scale), else fail. Report each date, deleting each recipient,
and deleting all uses of each single A event in either position. Check
identical counts separately. No event-level independence or population
interval. A win cannot establish communication or remove shared habitat.

Run python -I experiments/peak_arrow.py buzz.zip --rows on the S101B
Data Sheet 1 release pinned by buzz_peaks.py. Print exclusions, keys,
losses and counterexamples. Independently reconstruct comparisons.
