# Match the number of adjacent pairs before deletion

28 December 2026 · @rocketmandrey with OpenAI Codex. **After seeing
the result.** We know the earlier [wide clock](wide-plan.md) output
and an auditor's estimate of about 506 pairs per panel against 1,398
on the tags. For panels near 1,400 pairs the auditor reports A in
177/200 and N after deletion just outside 0.461–0.699. We do not
know their seed. This is a check of sensitivity to panel size.

Keep the same generator, two margins (0.5 then 1.6 s), random streams,
ten dates, 32 opportunities per block, 32 shuffles and 2,000 date
draws, and all other rules in wide-plan.md. Count adjacent pairs
in both directions together on qualifying dates. Repeat four blocks
per date, then use eleven (round 4 × 1398/506 to the nearest integer).
Keep ten dates before checking eligibility in each arm. Do not tune
the number of pairs after deletion or drop further dates to match
the tags. Use 200 panels per setting in batches of five, seed 124800
restarted at each size. Compare counts with the original scorer on
the first larger panel. Report eligible dates, pair counts, passes,
the five separate central 95% ranges, joint distance and mean rise
as before. Count panels reaching the recorded N after deletion.

To check how stable that last endpoint is, repeat eleven blocks with
1,000 more panels per margin, seed 124811, same streams. Report these
separately. Retain the criterion of at least half passing A before
deletion for a counterexample to the interpretation. Distinguish it
from coverage of all five statistics separately and from joint fit.
There is no new biological test or change to the published rule.
