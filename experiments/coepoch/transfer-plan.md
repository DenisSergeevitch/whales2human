# Does a shared match survive a second track extraction?

Follow-up after [synchronized windows](README.md), before counting overlaps with
[#2986](../../tools/whale-minutes.md). The same recordings and related
algorithms make this a reproducibility check. Neither the association with
a lone hunter nor an animal's identity is known. No behavior, listener or
future event is evaluated. A competing explanation is that windows coincide
for unrelated tracks and similar click streams are recycled.

Take all 407 test links and 21 shared-control cases from the [original
plan](plan.md), 196 and 29 development separately. Use the same groups,
time, pulse and collision rules from #3130. Read #2986 recorders, recordings,
days, whales and minutes at a22abeee7232d81ccc30833fad54fabc93708b8d.
Match by exact device prefix before the dot and UTC recording stamp after
it. Require a unique recording, fit >=70 and kind other than other, retaining
unknown days separately. No assumption of missing-at-random deployment
coverage.

After the recording, align each old pace row against every new whale by
intersection length divided by union length of [start-30,end+30] versus
[first-30,last+30] in seconds. Use all pace rows for reverse choice, including
unclear peaks. Require mutual unique maximum >=0.80. Missing times or ties
abstain. Use neither angles, track IDs across readers nor pulse spacing
to choose. Require distinct mapped company rows and a single new track
in the lone recording. Only after mapping, compare new pulses in decimal
milliseconds using strict absolute gap <0.1. For a shared case require
both links, plus at least one common minute of the mapped company pair
with circular bearing gap >=15 degrees. No interpolation. Report retrieval,
pulse availability and compatible counts separately by group, with
uncovered cases kept. Also count distinct original pairs and matched
group-dates. Expect a majority of 21 shared cases to survive on at least
two test deployments. Otherwise withhold generalization and separate
missing coverage from contradictory measurements. Do not select a more
favorable threshold.
