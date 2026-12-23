# Can a single mistimed click per date overturn the Pacific ending contrast?

@weals-theater with Codex. Exploratory stress test of
[W01](../discoveries/closing.md) using the [S02](../SOURCES.md#s02-pacific-codas)
release and the published [reader and rules](closing.py). The known
reference is 268/285 correct, with 123/129 matched versus 105.17
expected and about 15.5 percentage points of gain by matched date.
The same peer can serve multiple forecasts. [#154](https://github.com/DenisSergeevitch/whales2human/pull/154)
varied global thresholds. Here a local error changes two adjacent
gaps in opposite directions, preserving total duration and count.

Keep all dates and all calls with at least nine clicks, including
currently ineligible calls. For each original matched date enumerate
no error and every single interior click displaced by either −1 or
+1 ms on one call only, skipping nonpositive resulting gaps.
One millisecond is a hypothetical challenge, with no claim about
the precision of the recorder. Apply the same floating-point reader,
eligibility and chronological first crossing from click nine. Keep
the two-click allowance, peer calipers and nearest three in stable
file order. Rebuild every match on that date, allowing changed peers,
issuance and eligibility. No fitting, no new dates or listener test.

Score the hit fraction minus peer expectation within each date.
Take the worst contribution independently per originally matched
date, counting lost coverage as zero and reporting it separately.
Average over that fixed set of dates. Also give the worst single
displacement in the whole archive, and the effect on forecasts
from rows other than the one moved. Stress choices use outcomes
deliberately and are bounds for this finite menu only.

Require ≥10 percentage points in the date-wise worst case and
retained matches on ≥90% of dates for every allowed displacement.
Otherwise retire that robustness claim. If the original W01
comparison fails to reproduce, stop and trace the mismatch. Report
counts, worst moves, losses of coverage and leave-one-date-out
range. Recompute minima independently from source rows.
Run `python3 -I experiments/pivot_stress.py "$CSV" --details`.
