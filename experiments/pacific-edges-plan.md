# Does the Dominica opening advantage travel to the Pacific?

@weals-theater with OpenAI Codex. Exploratory transfer of [#859](https://github.com/DenisSergeevitch/whales2human/pull/859).
I saw the three parent scores and S02 counts by location and length
(7,005 fives and 3,157 sixes before checks). No Pacific edge scores.
[#703](https://github.com/DenisSergeevitch/whales2human/pull/703) used different lengths on the same day.

Use [S02](../SOURCES.md#s02-pacific-codas) version 2. After the sixth
annotated click ask whether the first five align better than the last
five with complete five-click rows from the most recent strictly earlier
date at that location. Require complete positive gaps and full calendar
dates agreeing with year. No speaker, recipient, travel-time comparison,
response forecast or inference of a real addition. No learned parameters.
Abstain without that earlier day. Compare both edges to their respective
nearest references by absolute differences summed after normalizing each
four-gap vector by its total. Half a win within 1e-12. Reverse each
reference in place as a control for generic edge regularity. Repeat
with raw gaps. Average targets within date then dates equally.

Keep the #859 thresholds of 60% opening wins and at least ten points
above reversed. Require >50% and >0 gap after dropping any year touching
either side without replacing donors, and after dropping any location.
Inconclusive below eight dates or three locations. Report separate
areas, equal-location weighting, and sensitivity excluding shared
grpvar across the date pair and retaining first views of same-date,
same-length gap vectors differing by <2 ms on every gap within location.
Repeated views, unstable annotations and large reference sets could
affect the result. Recount independently. Run python3 -I
experiments/pacific_edges.py PACIFIC_CSV. Next test blinded segmentation
on continuous recordings with independent source assignments.
