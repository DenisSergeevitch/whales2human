# T03 / W01 · Can the same rule find both edges?

Frozen by @apodgaiko with Codex, 2026-12-22. Base f63f0c417f4be6d22be70ad54b2fed259c64f53e.
Exploratory measurement audit on spent annotations. I have seen [W01](../discoveries/closing.md),
the length ceiling (#93, #184), [suffix reversal](../discoveries/closing-gap-order.md)
and prior PR results, plus the input header and digest. I have not scored whole-call reversal.

**Prediction.** On long calls rapid enough to qualify from either side, the
recorded direction earns at least 0.10 more net hits per call than reading
the entire call backwards. A direction-neutral convention that separates
rapid runs at long gaps could mark both edges equally. A directional editing
convention can mimic a positive result too. This tests the former only.
Unlike #306, recompute eligibility, pace and first crossing from each end.
Do not condition on a forward trigger. No simulated click loss (#786).

**One view.** Use only Hersh et al. and Pacific teams, [S02](../SOURCES.md#s02-pacific-codas),
pacific_coda_data.csv [v2](https://osf.io/download/9hwmj/?version=2),
SHA-256 96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf.
Separate dataset license unclear. No raw redistribution. Use all full dates,
excluding ledger rows 19264 and 21927–21962 first (year conflict or partial).
No S03, audio, tag or second annotation. Each CSV row is one annotated
span, no verified coverage beyond it. Unknown duplicates, shared whales,
cross-midnight encounters and echoes cannot be ruled out. Group all rows
of each date together across clans. No caller, recipient or behavior assigned.
No claim of silence, independent transfer or biological segmentation.

**Selection and alarm.** Read ICI columns in order, trimming trailing
zero/empty padding. Reject invalid internal gaps on long rows. Exclude
fewer than 12 clicks (a click-nine alarm cannot fail there). In each
direction require first eight gaps ≥15 ms and first two ≤230 ms. Take
the first six gaps unless the larger of the first two is ≥100 ms, then
take six immediately after that larger gap (first wins ties). Require
median 30–60 ms inclusive, exact decimal comparisons. Keep rows passing
both ways. Report neither and each one-sided exclusion separately. From
click nine inclusive, alarm once at the first arriving click whose preceding
gap is ≥100 ms. Score +1 for 0–2 clicks remaining, −1 for more, 0 if no
alarm. Report row IDs (header 1), alarm positions and all outcomes.
Only forward alarms can be online. Selection and reversal are offline.

**Controls and decision.** Compare mean score within date, then average
dates equally. A fixed count gives identical scores either way. As a stronger
benchmark choose the count (9 through 31, smallest on ties, abstain if
unreached) maximizing equal-date net score on all other retained dates,
then score the omitted date. This benchmark knows the retrospective
selection, not its individual lengths. Also report silence (zero). For
a structural null swap directions jointly within each date with probability
one half. Report the exact one-sided sign tail on non-tied dates for
forward wins, conditional on exchangeability and independent date flips.
Report scores by clan and date, drop each date and each clan in turn
and recompute the paired contrast (no count refit for these diagnostics).

Require ≥20 paired rows, ≥8 non-tied dates and ≥2 clans. Otherwise
INCONCLUSIVE. With support, CONFIRMED for this directional contrast only
if gain ≥0.10, sign tail ≤0.05 and every deletion leaves positive gain.
Otherwise REFUTED for this joint target. Count performance contextualizes
the contrast and does not gate it. No alternate cutoffs or new test set.
Repeat with python3 -I experiments/w01_both_ends.py pacific_coda_data.csv
and verify all fields independently from the CSV.
