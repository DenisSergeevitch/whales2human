# Does a second past tempo change help code the next one?

@weals-theater with OpenAI Codex · 2026-12-21 · [T02](../theories/current/shared-rhythm.md).
Compress each change between successive intervals to shorter, steady
or longer. Predict its probabilities conditional on the next gap
being recorded. Does knowing the last **two** symbols help after
accounting for the most recent symbol, current pace and position?
This is within-call memory, unlike #676's unseen repertoire count,
#698's integer clock and #84's continuous interval forecasts.

Use previously studied [S01–S03](../SOURCES.md#s01-dominica-dialogues)
CSVs with full consistent dates and ≥5 marks. Train only on S01
DominicaCodas 2005–2012. Test S02 v2 and S03 separately. Suppress
later same-day same-length copies within 2 ms on every gap. At click
k, k=4 to 8, require all gaps so far ≥15 ms. Score if gap k exists
and is ≥15 ms. Stop at first invalid gap. No use of eventual count,
duration, role, clan, taxonomy or future gaps as predictors.

Encode longer when ratio >1.10, shorter when <1/1.10, else steady.
For each position k use three fixed current pace bins (<100, 100 to
<250, ≥250 ms). Give each possible target symbol one pseudocount
within k and pace. Smooth each one-symbol history with nine times
that base distribution, then each two-symbol history with nine times
its one-symbol parent, adding observed counts and normalizing each
time. Count one per training opportunity. Also split one-symbol
groups by **parity of training CSV line** instead of second past
symbol, using query line parity to select that placebo subclass.

Score negative log2 probability, averaging within calls then dates.
Require ≥200 calls and ten dates per archive else inconclusive. Require
0.01 bits per change saved vs one-symbol history in S02, still positive
without each year, and positive vs one-symbol in S03. Also beat pace
alone and parity in both tests. Retire on any supported miss. Show
counts, score by position, date bootstrap (10,000, seed 715), influence,
errors and independent replay. Exploratory reuse. No caller attribution
or inference about listener, meaning, natural segmentation or memory
mechanism. `python3 -I experiments/change_code.py "$D" --rows`.
