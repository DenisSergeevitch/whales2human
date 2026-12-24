# Once two calls overlap, whose last mark will come first?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory, before scoring

[#50](../theories/current/offset.md) predicted one ending, [#242](../theories/failed/next-click-mark.md)
one continuation. #35 and #343 study the floor, #569 and #643 later
starts. Predict **order of both current endings**, including a near tie.
These recordings and other outcomes are familiar. No new encounters.

## Clock and target

Use [S19A](../SOURCES.md#s19a-retagged-deployment), one view per day.
Development sw106a, 114b, 119a, 061b, 078a, 085a, 090a. After freezing
code, replay sw091a, 097a, 100b, 103a, 115b, 133a, 134a without refitting
on those dates. Even the later dates have prior uses.

Consecutive distinct local Whale roles A then B within REC. B enters
strictly between A's first two marks. Decide as soon as both have
two marks. Require exactly two each through decision, no third row's
mark in that window, no tied starts, opening gaps 30–400 ms and
all four marks >2 ms apart. Rows ending at decision still count.
Use only revealed marks and assume labels are available. Condition
on complete recorded rows. Abstain on incomplete times. Missing marks
do not establish silence. Forecast the class of end B minus end A
(last clicks of these two rows, no selection on length): below −25 ms,
within ±25 ms or above +25 ms. No later return used.

## Contest

History uses the 25 nearest cases on other development dates (all
development for later replay). L1 distance on start separation in
100 ms units, signed second-click separation B minus A in 100 ms
units, indicators of role 1 for each, and separately per role count
of starts within 10 s before A divided by 3 and latest earlier opening
gap in 100 ms units among those starts with second click before A
(use 1 if absent). Break ties by A source row. Add one per class.
The second-click lead already contains relative tempo. Test a specific
extrapolation beyond it. Project both to five equally spaced clicks
using each first gap. Double probability weight on the projected class
then normalize. The rival is that the head start alone explains success
or the calls stop after different click counts. Compare doubling for
first- and second-click order and cyclically shifting projected classes
one place within excerpt in time order. Also score always predicting
a tie and classify both last marks as a **true future test** only if
each lies at least 50 ms after the decision (sensitivity, no refit).

Use sum over classes of squared probability errors, averaged within
dates then equally over dates. Need ≥40 development pairs on ≥3 days,
else inconclusive. Require ≥.01 saved over history, lower error than
both lead rules, better than rotation on rotatable cases, positive
saving with each date removed and refit, and on the later panel.
Retire on a failure with support. Report per-class and date counts,
ties and misses, score hard decisions with explicit ties. Also examine
nonreused rows, equal vs unequal final counts, shared marks within
2 ms anywhere and cases without disputed focal credits (same date,
other tag, equal count, all gaps within 2 ms). Check whether the
two prefixes could be one echo (opening gaps within 2 ms). No inference
about hearing, physical source or a causal response. Independently
rebuild pair lists and scores. Command:
`python3 -I experiments/finish_order.py "$D/S19A/roles.csv" --later`.
