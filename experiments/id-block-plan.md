# Does the delay profile transfer to later recording dates?

@alitsvin with Codex. Exploratory reuse of [#1399](https://github.com/DenisSergeevitch/whales2human/pull/1399)
at 4a8b4ddde and #1395 at c9ee6374f. Prior accuracy, errors and date
composition are known. Only cohort counts were replayed for this plan.
Earlier [chronological bundle tests](id-selective.md) used catalogue
timing. Here the question is whether a single clip's waveform adds
information when later recordings cannot enter model fitting.

At the end of one [S07](../SOURCES.md) mono clip predict its [S01](../SOURCES.md#s01-dominica-dialogues)
IDN. Keep #1399 matching, duplicate screening, 231 labelled clips, rhythm,
30 delay bins, strongest delay and 30 ms earlier window unchanged.
The retrospective join and decoys use the full archive. Only classifier
training simulates prospective use. No independently verified caller,
recipient or behavioral outcome is available.

Order whole dates in 2005 as Jan 23, Jan 26, Feb 1, 2, 3, 7, 17, 18
and Mar 2. At each date train each scaler and balanced logistic model
on the identical expanding prefix of strictly earlier dates, all labels.
Abstain without two training classes. Score the same clips across models
where the true ID occurred on two or more earlier dates and at least
two such IDs occur in the test day. Stop on support mismatch. This gives
47, 12, 16 and 28 clips on Feb 3, 7, 17 and 18 respectively. Separately
report all dates, including previously unseen labels (forced errors),
one-date labels and supported labels. This breakdown uses truth only
after prediction. Report #1399 all-other-date accuracy on these same
103 clips for context. Training sample sizes differ.

Require timing plus profile to beat timing by over five percentage
points in mean daily accuracy, beat both timing plus strongest delay
and timing plus early window, and retain positive gain over timing after
dropping each date score. Otherwise the transfer rule fails. Report
daily errors, pooled and equal-ID-within-day sensitivity. Four reused
dates with overlapping training sets limit inference. Channel stability
and acoustic labelling can mimic voice. Independent labels on a new
receiver would be needed to test that explanation.

## Post hoc natural outsider check

Known before this addendum are the primary errors, the reviewed peak rule,
the #1410 controls and the 12 first appearances of ID 5130 alongside 17
known clips on February 1. No new data. For all 153 clips after the first
date, keep the same earlier-only training. Compare forced timing plus
profile and maximum class probability at least .90 with nearest prior
median peak (in samples, lower ID breaks ties), forced, within 4.41 samples,
and additionally requiring the two nearest medians to differ by more than
8.82 samples. These are #1410's 0.10 and 0.20 ms rules at 44.1 kHz.
Count correct, wrong and withheld by prior date support (zero, one, two
or more), pooled and for the February 1 mixture. Compare the ordering of
known versus absent examples that day using max probability and negative
nearest distance, giving ties half credit. A score at or below chance
fails to rank known clips ahead. Report loss of correct decisions alongside
false assignments. One omitted class on one date cannot validate rejection.
