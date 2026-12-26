# How many correct assignments can any monotone abstention rule preserve?

Exploratory audit of #2213 and #2198 using exactly their 2005
S01/S07 chronological queries. The margin swapped error types on
February 1. Is this just a poor quota or does confidence ordering
itself make errors unavoidable? This asks for an exact in-sample
ceiling even with outcomes known. No new classifier, prospective
threshold, caller inference or listener outcome.

## Fixed scores and sample

Reproduce the original past-only shared verifier, #2198 maximum,
#2213 runner-up gap and all issued labels. Retain the unique winner
even below .80 for oracle evaluation. A tied maximum cannot issue.
Evaluate the natural chronology (132 known, 12 absent), complete
masked schedule (161 known, 132 hidden and 12 incidentally absent)
and the prior-calibration-supported masked subset (126 known, 81
hidden) separately. The historical results are familiar. No oracle
scores seen. No queries pooled across schedules.

## Oracle classes and controls

For each schedule compare a single inclusive score cutoff, a single
inclusive gap cutoff, their conjunction and any nondecreasing binary
decision surface on both scores. In the last class issuing on one
point forces issuance on all points at least as high on both axes.
Use one common rule across dates, labels and omissions per schedule.
Equal score pairs are inseparable. Include universal abstention.

Maximize known hits with **zero** issues on any absent query and
zero wrong names on enrolled queries. Separately repeat under #1538
limits of at most 10% false issues among all absences (hidden and
incidental in the masked schedule), and at most 10% wrong among
issued enrolled names. Zero issues satisfy both inequalities but
give undefined precision. Break objective ties by fewer total errors,
then fewer absent issues. Solve the general frontier exactly with
dynamic programming, verify against exhaustive small examples and
independently count error-dominated hits at zero tolerance.

Report maximum hits and coverage, both error counts, hidden and
natural items separately. List nondominated errors (no other error
at least as high on both axes and strictly higher on one), by date,
and correct trials blocked by such errors. Recompute the oracle
after dropping each query date from scoring, keeping model outputs
fixed. Report dates without absent examples. Compare 25% known
coverage overall and on each omission as an optimistic feasibility
screen. Failure even under oracle selection rules out a general
threshold fix on these trials. Success does not establish a usable
policy. Shared clips, repeated masks and one natural arrival date
preclude independent validation.
