# T03 · Can W01 tolerate losing click ten?

@apodgaiko · 2026-12-21 · [#786](https://github.com/DenisSergeevitch/whales2human/pull/786) · [W01](../discoveries/closing.md)

Exploratory engineering test of the transition from detection to forecasting.
I have seen published intact scores (including 268/285), prior PR summaries,
the replay code and the CSV header. I have not scored deletions or inspected
individual outcomes. This is a reused catalogue, independent of Norway 2019.
No new observations, verified caller, recipient, direct path or reception.
No inference about actual gaps in annotation or silence beyond a row.

**Claim.** Relative to intact W01, missing the first click after the
nine-click eligibility check adds at most five false ending alarms per
100 opportunities, weighting dates equally. Five points is a chosen
engineering tolerance (one extra error in twenty), not a biological cutoff.
The rival is that two ordinary gaps add to 100 ms before any real slowdown.

Use all [S02](../SOURCES.md#s02-pacific-codas) Pacific v2 rows, SHA-256
`96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
Follow closing.py's Pacific extraction and opening exactly (binary floats,
trim trailing zero intervals, reject malformed internal intervals in long
rows). Keep row numbers including header. Count short and ineligible rows,
then exclude alarms at nine as already in progress and rows ending before
eleven as lacking the two flanking marks. This conditional stress test
requires an interior loss and does not estimate its frequency. Count each
row once. Group all views by exact date as released. Reserve every date
for evaluation without fitting. Report odd and even ranks of sorted
qualifying date strings separately as disjoint holdouts, no tuning.

At original click eleven replace intervals 9 and 10 by their sum, keeping
every subsequent time. Take the first observed interval >=100 ms ending
at or after observed click nine. Score against the original number of
marks strictly after that arrival. At most two is a hit, more a false
alarm, no trigger an abstention. Report all three per eligible opportunity
and the original trigger positions for each policy. Compare intact W01,
always alarming at original eleven (count only), and a structural decoy
that also removes ten but substitutes the mean of the two intervals for
the merged test only. This oracle keeps the skipped observation and all
later gaps while removing the doubling. Also count new false alarms where
neither component reached threshold, separating pre-existing slowing.

Primary = mean over dates of (masked false count minus intact false count)
divided within date by opportunities. Report pooled counts, both holdouts
and every leave-one-date-out mean. For this finite table use the range
of full and single-date-deleted estimates as the stability interval,
not a population confidence interval. Require >=10 dates and >=30 rows.
CONFIRMED if the entire interval is <=0.05, REFUTED if entirely >0.05,
otherwise INCONCLUSIVE (also if insufficient support). Split results
are descriptive. No respecification. Independently recount from source.
