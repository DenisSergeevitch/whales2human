# Can the shorter return be found inside the longer annotation?

T-974 · @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

Follow-up to the [first plan](second-return-plan.md). We know the
55 distinct five-row tuples and the count disagreements. In particular
S19A lines 2033 and 2318 have five and seven marks. Their second/first
gap ratios give answers 3.549802 log units apart. We have seen the
marked intervals on this exception and suspect two extra marks.
This diagnostic cannot establish which marks are right. Do not change
the original forecasts, labels or scores.

Count each distinct ordered pair of returns once. Compare the shorter
annotation with every subsequence of equal length in the longer one,
retaining the two endpoints and allowing at most two omitted internal
marks. Abstain on a larger difference. Minimize maximum absolute
arrival discrepancy for two alignments. First, express each return's
times relative to its own preceding A onset. Second, express them
relative to the first mark of the return. Keep ties. For equal counts
use all marks. Report exact distances, locations of possible omissions
and how many alignments pass 2 ms in each convention. Use 2 ms as in
the crowding screen, without assuming this is actual recording precision.

For each count disagreement pair the shorter with every *other* call
on the longer one's tag and date with the longer count and usable
positive gaps. Reapply the same search with the return's first mark
as origin. A unique alignment within 2 ms in both conventions, the
same retained indices and no such alternative on that tag at the
second origin motivates an audio check. Otherwise report which
condition fails. Recount independently. Show the hypothetical opening
ratio on the retained marks where applicable. No new encounters,
no timing correction and no attribution by the match.
