# Does an exchanged continuation trigger alarms within a minute?

Follow the [parent protocol](plan.md) and [#3570 data loader](../spectrum-export/audit.py) on the same Dominica rows. A tag, role or recording-context difference might make exchanges too easy. No caller inference.

First reproduce date and exact string length pairing. Also retain only its pairs with identical Tag and numeric Focal and absolute TsTo onset difference ≤60 s in time.csv. For the main local challenge regroup eligible rows by date, length, Tag and Focal, requiring finite onset. Sort by first two gaps summed then numeric row ID. Compare adjacent rows. Take both if the larger sum is ≤1.10 times the smaller and onsets differ by ≤60 s. Otherwise advance by one. Do not reuse rows within a panel. Use decimal comparisons of exported timing values.

For intact and exchanged joins in both directions count the parent majority and boundary alarms. Report coverage, equal-date rates, swapped minus intact and date omissions. Check whether the majority rule still meets the parent Dominica thresholds of ≥100 pairs, ≥5 dates, ≥25% sensitivity, ≤5% false alarms and positive difference through every date omission. This is exploratory reuse of selected exports.
