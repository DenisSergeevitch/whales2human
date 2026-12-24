# Which forms are lost if both files come from one day?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory before scoring

Use [S782M](../SOURCES.md#s782m-mediterranean-dialects), Hersh et
al., Mediterranean. The screen found 83 location-date-repertoire
pools with multiple files. No new outcomes scored.
[#828](https://github.com/DenisSergeevitch/whales2human/pull/828)
studied later type coverage. Here fix two files and exactly one
four-click call per file. Which forms benefit from different days?
Two controls assess how variable file size and pairwise selection
can mislead the interpretation. No identities or behaviours inferred.

Use four-click rows with supplied type and location, complete dates,
positive gaps. Keep all records as the survey distribution.
Use (area, date, grpvar, file) as the file unit. Repeat dropping later
copies within strictly 2 ms on all gaps of an earlier retained row
on the same date. Use only previous calendar years to rank forms.

For every area-year with ≥2 days, a same-day file pair and at least
two earlier files, retain labels present in ≥2 earlier files.
Split them at the median of the earlier population variances of
file proportions (include zeroes). High concentration means strictly
above the median. Require both classes. For every unordered pair of
files compute the chance of missing the label, (1−p)(1−q), using
its shares p and q. Average file pairs equally within same-day and
different-day sets. Predict larger same-day minus different-day miss
rate for concentrated labels than for the others. Permuting date
slots among whole files gives exact zero expected difference. Score
each label, average labels within class, areas within year and years
equally. Require a positive high-class rate difference and positive
contrast vs the rest, both stable after removing any single year.
Report a sensitivity requiring the label on another date than either
sampled file (per eligible pair). Keep area-years with both classes still comparable. This restriction changes the null.

**File weight challenge.** Within area, date and grpvar for ≥2 files
predict disagreement of the leading type under equal-file vs pooled
weights (ties smaller numeric label). Forecast the disagreement
indicator from the historical winner by each weighting scheme
using all older files in the area. This captures the covariance
between file size and type share. Compare Brier loss to the probability of disagreement over all cyclic
shifts of historical sizes among the earlier file proportions
(date, numeric grpvar and numeric file order). Also use the
no-disagreement prediction given identical file sizes. Also
compare the historical equal-file margin rule (forecast disagreement
if the top-two share gap is ≤.10). Require improvement over all three.
Require two earlier files and two earlier types for this challenge.
Average pools within year then years equally.

**Triple challenge.** Extend [#1118](https://github.com/DenisSergeevitch/whales2human/pull/1118)
to the three earlier area leaders by pooled counts in pools of
4–10 files on a single date and grpvar. Require three earlier
types. Break ties by smaller numeric label. For each pool use the
uniform binary file-by-type presence tables preserving every row
and column sum and all three pair intersections among those leaders.
Check whether three-way overlap can vary, and only if so compare
observed minus exact expected files with all three labels. Predict
positive excess, averaging pools then years equally.

Each question needs ≥5 test years and ≥10 eligible area-years
(primary) or pools (challenges, nonconstant support for triples).
Require all gains positive after each year omission. Low coverage
is unresolved. A supported miss retires that rule. Give paired
uncertainty, dates, counterexamples and a second calculation.
The two challenges cannot rescue a primary failure. Unequal file
duration, repeated sources and recording conditions can drive all
three comparisons.
