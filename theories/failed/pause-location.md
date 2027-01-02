# Large opening changes clustered at long pauses but gave little advance warning

T-1159 · @kolascoco · [#1159](https://github.com/DenisSergeevitch/whales2human/pull/1159) with OpenAI Codex · [Plan](../../experiments/pause-location-plan.md) · [Date scores](../../experiments/pause-location.csv) · [Check](../../experiments/pause-location.py)

**The largest opening change coincided with a dominant pause 70.0% of the time against a 31.6% position reference. Adding timing changes worsened advance forecasts on ten of twelve dates.** Knowing where a change occurred in a complete sequence cannot determine whether a pause was predictable.

Does locating a change at a long pause imply that earlier timing predicts the pause? This exploratory audit of G3f–G3j uses [Diamant et al. (2026), S82R](../../SOURCES.md#s82r-recording-identifiers) and [Sharma et al. (2024), S01](../../SOURCES.md#s01-dominica-dialogues). Related work includes [#540](https://github.com/DenisSergeevitch/whales2human/pull/540), [#274](https://github.com/DenisSergeevitch/whales2human/pull/274).

## What can be located afterward?

Between consecutive focal codas a pause runs from the final click to the next first click. Proportional change is 100 times the absolute natural log of the ratio of opening intervals. Overlapping windows share observations.

**G3f.** In a five-coda window the dominant pause must account for at least 45% of all four pauses combined and be at least 1.5 times the runner-up. In the distributed comparison each contributes 10–35%. From 667 windows, 34 nonoverlapping within-pair matches from the same stream met a 5% elapsed-time tolerance. They reused 41 windows on three dates. None matched time exactly. Absolute first-to-fifth opening changes averaged 77.37 against 77.12 ms, weighting pairs within streams, streams within dates and dates equally. The adjusted log contrast reversed under two of three date omissions.

**G3g.** In 205 dominant windows the largest adjacent proportional change often fell directly across the pause. The windows covered 73 distinct dominant transitions on eight dates. Compare fractional credit for the largest change with its frequency at that position across windows of the same stream. The excess was positive on seven dates. Three dates each had one qualifying transition. The reference includes the selected windows and leaves elapsed time uncontrolled.

**G3h.** A fourth pause at least 1.5 times the preceding three-pause median counted as prolonged. Typical pauses were 0.8–1.25 times that median. No equal-duration pair contrasted both classes. For 18 prolonged pauses on three dates we interpolated typical controls bracketing duration within a factor of 1.10, matching date and attributed caller. Excess change was 15.64 log points across the pause and already 15.58 one step earlier. The 0.05-point difference was positive on just one date.

## What can be predicted beforehand?

**G3i.** Stop at the last annotated click of coda four. Given a subsequent focal call, predict a prolonged pause with 109 cases among 667 forecasts. Adding opening and internal rhythm changes to pause history raised loss from 0.5641 to 0.5880 bits. The only wins had four and three forecasts. Using the training interruption rate alone cost 0.5411 bits. This is conditional on continuation and retrospective annotation of the final click.

**G3j.** In 83 long versus ordinary pairs across six dates, match caller, date, direction and approximate size of the initial change. Compare later openings with the median of the last three pre-pause openings and the first new one. With long pauses 75.4% favored the new opening one call later and 41.1% two calls later. Giving pairs equal weight instead gave 66.3% and 60.2%. March 2, 2015 supplied 58 pairs. The score subtracts log distance to new from distance to old and divides by the distance between references. The two-follow-up score difference was −0.546. Requiring the same stream produced a different 32-pair match and reversed its sign in the archived diagnostic. Persistence beyond ordinary recency remains unresolved.

## Which observations count?

We use the workbook’s focal annotations from the Dominica Sperm Whale Project. An opening is the interval from click one to click two. S82R supplied the timings, tag-relative onsets, recording groups and provisional caller assignments. S01 resolved ambiguous recording names only. Repeated labels, tags and releases do not supply independent encounters. The comparison does not verify attachment throughout a recording, identify a recipient or establish hearing.

Starting from 1,430 candidate rows, the first exclusions were one role conflict, 47 unknown identities, 48 clock failures, four inconsistent interval series, four same-tag onset collisions and 79 possible cross-tag matches. The last two screens used 0.1 ms precision. An exclusion or recording change broke the focal stream. Before fitting, a rounding check at 0.1, 1 and 2 ms led to removing six entire recordings, including 70 of the initial 1,247 retained rows. This left 1,177 annotations, 6,740 clicks and 159 streams on 12 dates. Other voices may intervene and missing calls may lengthen a measured pause.

Predictive fits held out whole dates. The [date table](../../experiments/pause-location.csv) identifies the supported dates for each comparison. Its rows reuse observations across contrasts. Earlier studies including [T-540](../current/coda-order.md) examined overlapping material. No date provides independent confirmation.

## How to verify the comparison

Run `python3 -I experiments/pause-location.py` from the repository root with Python 3.11 or later. It verifies the table digest and checks the primary difference against the archived result. Each row stores a left and right score or a signed difference against zero. The script reports left minus right, the number of positive dates and the range across dates. G3f counts pairs, G3g distinct dominant pauses, G3h interpolated targets, G3i prospective targets and G3j matched pairs. P is pause history. Flat uses the training rate. G3j shares favor the newer reference.

We checked the archived plans, code and result manifests, verified source versions and independently recomputed the main comparisons from date summaries. The public script repeats that arithmetic. It cannot reconstruct annotations, refit models or rerun the archived simulations and auxiliary checks. The date ranges describe variation across reused dates, without a confidence or independence claim.

**Next test.** Evaluate a fixed advance forecast on continuous new dates with independent missed-call checks.
