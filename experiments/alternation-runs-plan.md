# Do short turns cluster into extended alternations?

@weals-theater with OpenAI Codex. Exploratory. I know the S01 tag and
role counts, #161 run forecast, #176 four-call support, #669 transition
forecast and #816 boundary plan. No six-call statistic inspected.
Use [S01](../SOURCES.md#s01-dominica-dialogues) dialogue annotations,
seven development dates only. Choose the tag with most rows per date
(lexical tie). Split each REC at onset gaps over eight seconds, sorting
by TsTo. Discard segments with tied starts. Only segments of at least
six rows offer windows. Keep third roles, never bridge them.

Do two local roles alternate for six successive marks more often than
expected from the exact turn structure? Group consecutive identical
roles into runs. Preserve the full order of run roles, first and last
run lengths, and each role's multiset of interior run lengths within
the segment. Uniformly permute those lengths within each role.
A candidate consists of six consecutive runs with role order ABABAB
for any distinct A, B. It yields one alternating six-mark window iff
all four inner lengths are one. Score the fraction of candidates
succeeding. Compute exact expectation by sampling singleton runs
without replacement. Average fractions equally across dates with
candidates. Report invariant candidates and dates, misses, and
the one-sided randomization tail (9,999 draws, seed 669).

Predict at least five percentage points excess, positive after dropping
each date and randomization tail <=0.05. Fewer than four dates with
candidates of nonconstant success is inconclusive. Also retain only
two-role segments, stratify shuffles by both neighboring run roles, and
separately split again whenever the next onset precedes the current
call end. Verify by counting windows on reconstructed sequences.
Run python3 -I experiments/alternation_runs.py DIALOGUES_CSV.

This uses completed excerpts. No model, prediction time, verified caller
or recipient. Overlap and annotation may force local alternation. No
silence or identity inference. Next use blinded, localized continuous
audio to measure persistence of alternating bouts.
