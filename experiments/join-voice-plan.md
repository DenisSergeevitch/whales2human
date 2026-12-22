# Does the prior-band breakdown depend on pooling voices?

T-552, @weals-theater with OpenAI Codex. Exploratory response to
the [voice-clock review of #548](https://github.com/DenisSergeevitch/whales2human/pull/548#discussion_r4999441574).
The original event list, tag baseline, 38 paired comparisons and
stereo results are known. I have read the synthetic example, not
scored these alternative expectations. The primary decision stands.
The parent study owns any model refit. Here test the **prior-band
counts** in this PR. No fitted coefficients or behavioral forecasts.

Predict that the descriptive excess of cued starts after near prior
calls (120 vs 53.21) and after far ones (151 vs 101.57) will shrink
but remain positive when compared with the same local voice and
prior band at the same elapsed time. Different voices and history
could account for the entire gap. Use the original 1,774 intervals
including censors, same 1,617 events, no splicing, same 1 s cue and
whole-tag references as in the [first plan](before-joining-plan.md).
For each event use all intervals with at least that much follow-up.
Recompute the fraction exposed at that wait by (1) tag, (2) exact
(Tag, REC, Whale), (3) same voice and same prior N/F/unknown band.
Do not condition comparison intervals on the future target or
whether any event followed. A singleton or constant exposure risk
set contributes exactly zero excess. Count these separately.

For each prior band give observed and expected, excess by date for
(3), number of informative starts (both exposed and unexposed in
the risk set), effect of dropping one date. Show the near vs far
**target** breakdown under (3) for comparison only. Call the
two-band prediction unsuccessful if either aggregate excess under
(3) does not lie strictly between zero and the original excess, or
falls to zero or below after dropping one date. Abstain for fewer
than three informative dates per band. Also restrict all risk pools
and events in (3) to clean origins (complete, disjoint from all
wearer spans, ≥2 readings, known band), evaluating only waits >1 s.
This guard uses no return pulse or target selection beyond #548's
original exclusions. Recompute the counts from scratch independently.
No significance claim, independent replication or test of a hazard
coefficient. Same files, units and limits as in the first plan.

## Disjoint alternatives on common support

Additional guard after seeing the third pool (275 vs 195.86,
144 singletons) and clean origins (near 27 vs 19.52, far 45 vs
45.84). Smaller risk sets can move the expectation toward the
observation mechanically, since it counts itself. A row can
also be the end of one transition and the start of the next.
Check this before interpreting any apparent attenuation.

Keep the same events and exposure rules. At each wait u remove
from each risk set the event's own interval and any other interval
whose closed span from prior onset through E + u intersects that
of the event on that tag. Hold the events fixed to those with at
least one remaining same-voice same-prior alternative. Include
constant exposure sets. Compare tag, voice and voice-plus-prior
expectations after these exclusions on exactly that support.
Repeat for the clean panel using only its eligible pools. Report
dropped events and observed counts, sizes, by-band and date
contributions. Predict smaller positive excess in both known prior
bands in the full panel with voice-plus-prior than tag alone, on
common support, robust in sign to dropping any one date. Require
at least three dates with a donor per band or abstain. Otherwise
fail this robustness prediction. Descriptive follow-up only.
Overlapping use across different comparisons can still occur.
