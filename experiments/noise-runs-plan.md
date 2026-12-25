# Can the last published noise class outperform its recent majority?

21 December 2026 · @weals-theater with OpenAI Codex. Exploratory.
#686 reported eight mixed segments on five dates. #591 predicted a
concurrent label from timing. #477 compared bouts. Here the target is
persistence of the binary URN annotation at a marked focal onset,
conditional on availability of earlier labels. No claim of observing
a noise change, a source, an animal's hearing, behavior or its cause.

Use the exact S01 dialogue SHA 1856c8bf and S82R workbook SHA eafc86ec
in SOURCES.md, S01 role 1 to unique focal binary allcodas rows by REC,
TsTo, count and all active intervals. Verify 1,083 links. Within each REC
order role-1 marks by time. Missing labels or equal onsets break a chain.
Keep all dates. No parameters fitted. Whole dates are test blocks, split
also by the seven development and six later dates. A constant uses the
majority of the other dates only, ties to zero. This is a validation
baseline. The primary two rules require no other date.

At a fourth and each later mark with four consecutive labels, compare the
last label with majority of three, the label three back, and the constant.
Primary score is accuracy, first within date then over dates. To support
recency require at least 1 percentage point over majority, better than
both controls, a positive margin over majority after each date omission
and at least four dates on which last and majority actually disagree.
With fewer disagreement dates report insufficient contrast.
Count changes, available and missing earlier labels, disagreement wins,
and the maximum possible gain if all last-label disagreements won.
Compare within-chain switch totals to random order preserving counts
(exact expected switches). Also omit all same-day multi-tag dates as a
dependence check. No bridging missing labels to gain support. Report
date and tag dependence. Run python3 -I experiments/noise_runs.py
/path/to/sperm-whale-dialogues.csv /path/to/Results.xlsx.
