# Can missing names reverse the batch comparison?

Local exploratory partial identification for @alitsvin by Codex.
Local calfcomposition (e2a7e1447) reports 125 / 101 / 65 correct
names and 107 / 252 / 219 unscored issues for peer type, own type
and global. Calfset bounded missing links to pooled labels. Here
require one common truth per row across three methods, including
the 2,415 zeros and four 59871 rows. Local history checked. No
biological source, behavior, listener or real-time inference.

Reproduce the exact historical replay of e2a7e1447. Use all 4,116
verified S24G calls (Excel origin 1899-12-30), positive duration
and gaps at four decimals, 3–10 clicks, no same-day duplicate gap
vectors. Invalid rows cannot supply names or context. Route by
unique nearest Euclidean non-noise type centroid within count,
averaging daily means of ordered gap shares over strictly earlier
valid calls excluding pooled, including unnamed. Freeze earlier
predictions from their own prior dates. Predict unique nearest unit
from normalized (count, predicted type including missing token)
histogram on other valid calls that day or query alone. Unit profiles
average earlier unit-day histograms equally. Global skips unit.
Withhold on ties, absent input or no route. Same earlier nonzero
four-digit name templates, averaged gap shares per date then over
dates, matching historical manual type, query count and selected
unit except global. At least two candidates, unique nearest and
distance strictly below half separation to nearest rival required.

Condition on recorded four-digit truth and pooled 6070/6068 (neither
enrolled). For each unscored row allow one of the distinct suggested
names or an unrepresented alternative. A second analysis requires
each feasible name to match supplied unit, leaving open other names.
Check catalogue membership consistency. A third sensitivity fixes
59871 as outside the roster with the same unit condition elsewhere.
No assumed accuracy, proportion or consistency across unlinked calls.
These are evaluation constraints only. Do not output inferred IDs.

Report peer minus own and peer minus global differences in correct
and wrong offers. On each row enumerate joint hit differences, so
identical suggestions cancel. Sum attainable pairs by exact dynamic
programming. Wrong difference equals issued difference minus correct
difference. Report rowwise sign reversal requirements, minimum
violations of unit agreement needed to reverse either endpoint,
joint possibility of reversal, and single evaluation-day or unit
omissions with training fixed. Call an advantage robust only if
correct difference is strictly positive and error difference strictly
negative for every assignment. Run python3 -IB
experiments/id_calfbounds.py ../inputs
