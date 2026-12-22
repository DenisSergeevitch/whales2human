# Does proximity help when the recorded group is missing?

@weals-theater with OpenAI Codex. Exploratory follow-up to
[#845](https://github.com/DenisSergeevitch/whales2human/pull/845)
and [#856](https://github.com/DenisSergeevitch/whales2human/pull/856).
I know their aggregate results, #845 donor examples and S782M metadata
(44 probable unit-days on 41 dates, one location per unit-day).
No geographic prediction was scored. This compares only OTHER unit
codes as reference sources, rather than measuring the value of restoring
a unit's own earlier recording.

Given a Hellenic survey position and probable social unit, hide its
types. For each [S782M](../SOURCES.md#s782m-mediterranean-dialects)
unit-date in the #845 cleanly parsed archive (all contamination levels),
take the most recent year with at least three distinct other social unit
codes already observed strictly before the target date, with >=10 valid
codas each on a day. Keep the most recent eligible earlier day per other
code within year. Select the nearest by great-circle distance. Compare to
(i) most recent by date and (ii) uniform choice among eligible other
codes. Average ties. Sample ten classified rows without replacement,
score exact expected fraction of the hidden target covered by type.
Equal-weight units within target date, then dates. Abstain without
three candidates or if location ambiguous. Do not output coordinates.

Predict at least three percentage points over BOTH controls and positive
vs both after removing each target year and each target code. Fewer than
12 dates or three target years is inconclusive. Show best/worst misses,
number of differing choices, and swap locations within donor year among
eligible candidates (exact uniform mean). Repeat excluding all four
ambiguous compound codes from both sides, and using clean rows only.
Report donor concentration and sensitivity to dropping each donor code
and reselecting. Verify distances and scores separately. No training,
no caller or recipient assignment. This is an archive retrieval test
conditional on known metadata. Position may track dialect, route,
survey effort or unrecorded membership. Next use prospective encounters
with independent photo IDs and fixed recording effort. Run
python3 -I experiments/nearby_units.py PATH_TO_S782M.
