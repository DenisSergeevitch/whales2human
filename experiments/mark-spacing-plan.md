# When does the interval between marks flag disagreement?

2026-12-21 · @weals-theater with OpenAI Codex. Exploratory S120 reuse.
We saw the workbook layout, earlier coverage and results of #632, #772,
#773 and #839. This question has not been scored here. [Mevorach et al.](../SOURCES.md#s120-dominica-pulse-intervals)
supplied three estimates of pulse spacing inside a click. #632 used
disagreement to predict a later change in phase. Here we ask the reverse
operational question at a different horizon. Once a timestamp is available,
before consulting any of its three estimates, can close or isolated marks
help flag disagreement **on that mark**? Proximity could complicate
estimation. A competing account is persistent recording conditions.
This is a masked measurement check conditional on detection. No caller,
recipient, ground truth, response, or real-time independence of detection
and estimation is assumed.

Use the pinned S120 workbook (SHA-256 starts 8e54f3e2), all seven sheets.
Keep systematic recordings only. Trim names, drop every name appearing in
multiple sheet/date/protocol groups across the entire workbook. Exclude
groups with missing timestamps. Within group sort by time. Take every
six consecutive rows with strictly increasing times and all 18 positive
finite estimates. No bridging missing values. Split the full workbook's
calendar dates at floor(2N/3), earliest for training, remaining for test.
No updates. Dates are blocks. Sheets are a sensitivity grouping, not identities.

Outcome is max minus min above 0.10 ms on the sixth row. Bin gaps in
seconds as below 0.2, [0.2, 2), or at least 2. Fit on training rows only.

1. Overall training fraction p.
2. History h, grouped by the fifth row's outcome, sum of outcomes on
   rows 2–5 and gap bin 4→5. Use (hits + 20p)/(n + 20).
3. Add bin 5→6 to that grouping. Use (hits + 20h)/(n + 20).
4. Negative control, add bin 1→2 instead, with identical smoothing.

Average squared probability error within date, then equally over test
dates. Require at least 10 scored test dates, both classes in training
and test, otherwise inconclusive. Require at least 1% relative improvement
over history, lower error than the constant and old-gap control, and
a strictly positive gain over history after each test date deletion.
Report a paired 95% percentile date bootstrap for the absolute gain
(10,000 draws, seed 474), held-out sheet omissions with models fixed,
and nonoverlapping blocks starting at row one with fits unchanged.
Retire on a missed gate. No further choice of threshold or bins.
Report exclusions, date scores, a missed case and check independently.
Run python3 -I experiments/mark_spacing.py /path/to/IPI_dataset.xlsx.
