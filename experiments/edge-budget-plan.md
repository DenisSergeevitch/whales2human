# Is the regional edge contrast driven by the number of available matches?

@weals-theater with OpenAI Codex. Exploratory sensitivity of
[#859](https://github.com/DenisSergeevitch/whales2human/pull/859).
I have seen its aggregate scores and examples. A size check found only
11/33 Balearic targets with at least two available fives. I have not
scored reduced banks. Stay within the original regions and dates.
Other work moves references across areas or changes click placement.

[S01](../SOURCES.md#s01-dominica-dialogues) historical keys 1–4930,
[S82R](../SOURCES.md#s82r-recording-identifiers) REC for those calls,
[S782M](../SOURCES.md#s782m-mediterranean-dialects) analyzed codas.
Replay #859 exactly: after all six clicks, compare relative timing
(L1 of four normalized gaps) of first and last five clicks with the
same references from the latest strictly earlier date of the same
Dominica unit or Mediterranean area. Abstain on invalid gaps or no
such date. Half credit for ties. No listener or behavior forecast.

Primary: on all parent targets choose one five uniformly, then as a
second policy choose one reference file uniformly and one five within
it, giving each target file equal weight within a date under that policy.
Average dates equally. Predict Dominica clears 60% and leads each other
area by >=10 percentage points under both, with positive differences
after dropping any year touching target or donor without replacement.
Fail otherwise. Inconclusive if any region has <10 primary dates.
Compare with reversed references. File = REC or (loc, grpvar, file).

On matched subsets with >=2, >=5 and >=10 donors, compute exact expected
first-edge wins when both edges search the SAME random subset without
replacement. Show one, requested size and full bank at each cutoff to
isolate attrition. Report date counts and counterexamples. Independently
verify by enumerating small subsets, replay full parent, and calculate
single-reference scores separately. Keep all sensitivity results.
Run python3 -I experiments/edge_budget.py CSV XLSX S782M.
Next collect independently segmented equal-effort reference sets.
