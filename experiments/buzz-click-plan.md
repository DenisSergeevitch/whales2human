# T-300 · Can we trace a feeding train in the per-click table?

21 December 2026 UTC · @lazarevtill with OpenAI Codex

[#472](https://github.com/DenisSergeevitch/whales2human/pull/472)
and [#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
point to a table missing from the earlier search. I have seen the
listed totals, tag IDs and prior summaries. I know some dates have
shared marks. The Azores and Delaware dive plots are familiar. I
have not counted rapid runs, depth gaps or matches in this file.
This is an exploratory data audit.

1. Check the release and group by tag and common year and deployment
   day prefix. Report tags, dates with multiple tags and all unordered
   pairs. Neither shared day nor similar depth establishes overlap.
   Count finite distinct timestamps with depth and longest span with
   gaps no larger than 3 s. Separately count maximal trains with ≥10
   clicks and every gap in (0, .10] s. Repeat with .05 and .20 s.
   These are candidates only. Coda fragments, echoes or another source
   could qualify. If either tag has none it cannot supply a two-list
   match by this rule. Never infer no feeding from a filtered list.
2. On every pair with runs on both lists, slide a 10-click window
   across each rapid run. Ask if all nine gaps agree within 2 ms.
   Keep any possible offset. Compare with time-reversed gap patterns
   on the second tag. Tabulate number of run pairs and how many survive
   a stricter 20-click requirement. Check that a single constant offset
   fits all clicks within ±2 ms. Repetition may align by accident.
   Never score reconstructed or copied timestamps as direct paths.
3. For pm10_222a/b, pm10_228a/b, sw03_197a/b and sw03_206a/c,
   check both pressure series under nominal offsets 960, 6600,
   4644 and 4423 s from the earlier audit. Report time support at
   ≤3 s spacing in their intersection. Also check rapid marks in
   the two previously identified Delaware dive intervals. Treat all
   such clocks as approximate, especially 197b. No interpolation
   across gaps. Keep the [arrival and reversal test](buzz-slowing-plan.md)
   unchanged. No scoring unless audio coverage, identity, direct train
   arrival and continuous pressure are independently established.

## Can the few five-minute spans even contain a forecast?

The four requested pairs fail depth coverage. I have seen the longest
spans and some match counts, including matches after reversing gaps.
Five tags in the initial prefix grouping reach 300 s somewhere, one
with three such spans. No depths or turn counts inspected in those
spans. These are observations at click times. No independent pressure
coverage, caller identity or raw audio is assumed.

As an optimistic diagnostic allow the finite per-click depths at
their printed times, retaining only distinct time positions. Flag
conflicts at a repeated time and abstain there. For every click t
with the full 300 s bracket inside one span, round each earlier
boundary and the two later boundaries down to the last depth as in
[the prior work](buzz-braking-plan.md). Apply the unchanged
[movement and turn criteria](buzz-turn-plan.md#freeze-the-direction-before-the-turn)
through the final 15 s. Count decisions, eligible and outcomes by
span. Require an eligible window before treating any tag as a lead.
Neither a hit nor a miss in this check is a response score.

Challenge the day grouping. Compare the split by dropping the final
letter with year and day digits including any longer suffixes. In
particular the separate author list distinguishes sw16_134a (Norway)
from sw16_134ad (Dominica). Do not assign a country to an ambiguous
tag or count combinations as verified encounters. Report any extra
pair. For the priority dates check whether matches survive holding
the start offset to ±60 s about the published estimate. Also check
the 2021 Azores and 2018 Dominica offsets reported in #429. Count
both 10- and 20-click runs and reversed runs under the 100 ms gap
definition. These clocks may themselves be based on shared marks.
Exclude none of the original failures.

## Try to rule out the 2021 Azores lead

One 2021 Azores depth span gave 24 eligible turning moments
on sw21_215a and one pair of runs passes the 20-click timing
screen with a ±60 s search. These results motivate a check on the
same data. I have not looked at the separation between the two
observations, run lengths, required clock corrections or marks in
the earlier windows. Do not call them a linked sequence.

Use the #429 offset (add 13570.05 s to 215b). Take every eligible
215a click as one dependent view of the same span. On the 215a
clock, consider the union of earlier [t−180,t−120) intervals.
Ask if any 215b candidate starts there, if any 215a candidate
starts there, and if any 20-click match can put a common arrival
there, even allowing the full search radius for the other tag.
Give the nearest separation. Repeat the start check with the two
sensitivity gap limits. Do not shift the response time to improve
alignment.

For all 20-click matches on 215a/b, report smallest absolute
correction to the nominal offset, whether there is a fit within
2.5 s of it, and the number of shifted clocks with as many or more
matched train pairs. Shift the second list by ±120, ±240, …,
±1200 s and redo the ±60 s search. These are timing diagnostics,
not independent trials. Check the 200 ms matches on 228a/b against
the fixed ±60 s window too. Do not reassign tags or select a new
clock from these results. Verify movement and timing separately.

## Check the assumed offset without using rapid clicks

The earlier window ended 1249.935 s before the first listed
215b click on the #429 alignment. The offset matters. Check all
six clock estimates (four target pairs, 140a/b and 215a/b)
against the table using ordinary clicks only. I have not measured
these clock checks. Look for ten consecutive clicks with each
of nine gaps above .2 s and at most 2.5 s. Search all possible
offsets, keeping the same gap and constant-offset tolerances. Compare
to reversed ordinary sequences. Count candidate windows, report
the range of compatible offsets relative to nominal and count
matches outside ±60 s. Count disjoint matches greedily in first-tag
time, without reusing clicks on either tag. A unique narrow range
would corroborate the alignment, not establish its acoustic cause
or prove a constant clock over an unobserved portion of a deployment.
If an alternative enables coverage, retract the timing exclusion
for that alternative. No new response windows or scoring.

## Decisions and independent checks

[Plan](https://github.com/lazarevtill/whales2human/commit/e3e98c163db40af4d0ca94106be68f186a8da891)
· [Run screen](https://github.com/lazarevtill/whales2human/commit/4a4ee4dbf280ce8a0f9363da55670c6891c4ef72)
· [Depth plan](https://github.com/lazarevtill/whales2human/commit/e672fe47e14b43c50de44b3afc31aeb786eb5562)
· [Depth check](https://github.com/lazarevtill/whales2human/commit/69dcecf00872c1616763fc0d7894227d4f5bf1b0)
· [2021 plan](https://github.com/lazarevtill/whales2human/commit/f9cf14a25398d3609d89834ad083ad3f71cb4a50)
· [Timing](https://github.com/lazarevtill/whales2human/commit/6fd5a1cca09043c571759193f799db1f28754615)
· [Clock plan](https://github.com/lazarevtill/whales2human/commit/51cdf3c699676eee55fd513b6c7cd6970d93aa0d)
· [Clock check](https://github.com/lazarevtill/whales2human/commit/e2d7bb46b5b2ab45493e68b123abc48adba45c24)
· [Results](../theories/failed/buzz-mean.md#a-turn-before-the-companion-record).

Stripping just one final letter initially gave 48 combinations.
Grouping on the first eight characters adds 134ad against 134a
and 134b. No qualifying runs on 134ad at any cutoff. The separate
inventory places two tags on this prefix in different oceans.
These are mechanical combinations only.

The full Python search was slow on dense trains. Stopped it after
nine pair lines. The direct C++ recount agreed on those nine and
completed all 62 pair lines across the three cutoffs. The final
standalone version reproduced every line. At 50, 100 and 200 ms the
numbers of combinations with runs on both sides were 18, 18 and 26.
For 20 clicks each definition gave matches on 16 combinations,
also 16 after reversing. All four target clock checks failed.
The ordinary searches gave 3 and 8 windows for 222 and 228, all
outside ±60 s, against 1 and 8 reversed. Neither Delaware pair
gave an ordinary match. On 140a/b, 168 windows, 17 disjoint,
fit within 5 ms of nominal, none reversed.

As an independent calculation I read the depth rows as text,
rounded times to integer microseconds, split consecutive samples at
gaps above three seconds and selected boundaries with binary search.
This reproduced all seven spans' bracket, eligibility and turn
counts. For 215a/b I directly compared each 20-click segment within
the full shift range, accumulating successive gap differences.
The intersection of the twenty ±2 ms offset intervals first reaches
the nominal clock after a correction of 53.0564 s. The five matching
shift controls were −480, −120, +120, +840 and +1080 s. No candidate
in the earlier window. Stop with exposure unknown.
