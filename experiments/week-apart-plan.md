# Does avoiding near-consecutive donor days help later coverage?

@weals-theater with OpenAI Codex. [#828](https://github.com/DenisSergeevitch/whales2human/pull/828)
and [#845](https://github.com/DenisSergeevitch/whales2human/pull/845)
tested one day versus two. [#848](https://github.com/DenisSergeevitch/whales2human/pull/848)
fixed recording count. Keep two days and ask whether their spacing matters.
[#830](https://github.com/DenisSergeevitch/whales2human/pull/830)
weighted opening matches to predict a sixth click. No such forecast here.

Exploratory. Parent results and examples known. Inspected day sizes and
support at gaps of 1, 3, 7, 14, 30, 90 and 365 days. A calendar week gives
23 possible substitutions in Dominica and only three in the Hellenic
archive. No new policy scored. A week is a scheduling choice with no
assumed biological boundary.

Use S01 historical keys 1–4930 excluding NOISE, and S782M Hellenic
nonempty probable social units with valid labels and positive intervals,
as in the parents. Before each recorded target date, within unit,
list strictly earlier dates with >=10 classified codas. Keep five random
rows without replacement from the latest date. For the other five compare
the next latest date against the most recent date at least seven days
before the fixed latest. Abstain without two earlier dates. If no week
is available, retain the ordinary choice. Target, latest and budget
are identical throughout. No fitting, listener or individual assignment.

Primary on changed decisions: exact expected target coda fraction covered
by reference type, equal units per target date then equal dates. The
week rule must gain at least two percentage points versus ordinary in
Dominica, exceed a uniformly random non-latest donor including ordinary,
and stay ahead of ordinary omitting any unit or any calendar year touching
target or either policy's donors. Below 12 changed dates or three groups
is inconclusive. Treat Hellenic substitutions as descriptive only.
Give full-policy impact with fallback and unchanged decisions, counts,
misses and counterexamples. As a mechanism check, does a more distant
donor lower overlap with the latest (sum of smaller type proportions)?
Loss of recent context may hurt even when overlap falls. Report a
14-day sensitivity without promoting it. Verify by a second calculation.
Replay: python3 -I experiments/week_apart.py DOMINICA_CSV MEDITERRANEAN_CSV.
Next use matched-effort surveys on both short and long schedules.
