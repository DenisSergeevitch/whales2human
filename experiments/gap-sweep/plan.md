# Does B turn both ways after a break in A’s detected rhythm?

2026-12-21 · @Oyshoboy with Codex · exploratory. Read related outcomes
(#529 copying, #527 prior reversal, #496 magnitude, #453 path, #508 vertical,
#521 stroke pauses) and counted standalone candidate marks on development
tags (110–234 gaps per selected tag on local grids before alignment and
filters). No joint endpoint inspected. Reuse reviewed input handling and
release limits from #529 eccd377d. No new encounters. Omit spent April 2015.

Run python3 -I experiments/gap-sweep/score.py ../data > ../cases.csv
with the adjacent manifest (Marques focal regular marks and Jacobs S06 v2).
On 119ab, 061bc, 078ac and 090ab in both directions every five seconds
on first tag time, require 20 s common history and B with ≥4 marks in
20 s. A’s latest six distinct marks must give five successive intervals
0.2–1.5 s. Last mark age [2,7) s flags a new gap vs [0,2) at issue.
Reject matching five-mark runs completed in history (#529 screen).
No inference of silence, acoustic arrival, buzz or cause.

After five seconds of lead use B’s trailing one-second circular headings at
+6,+11,+16,+21,+26. Positive if among four consecutive signed wrapped
steps at least one reaches +10° and one −10°. Reject incomplete or unstable
headings (resultant below .9), nonfinite inputs or absolute pitch above 60°
throughout both histories and B follow-up. Check 15° and 45° limits
separately, ±1 s relative clock, and exclude B already positive in history.
Shared dive phase or detection loss during maneuvers could mimic a cue.

Leave a whole date out. Train standardized ridge logistic (sum loss,
L2 coefficient 10, free intercept) on both tags’ signed and absolute
five-second turns, prior two-way status, depth, depth change, pitch,
earlier A activity (−20 to −10), A run pace, B counts in both halves and
recency. Raise probability by .05 on gaps (cap 1). Compare Brier savings
over all scored issues averaged equally across dates. Emit each forecast,
miss, exclusions and per-date totals. Require ≥10 gaps and both outcomes
per date or inconclusive. Require ≥.0005 saving, positive on every date
and guard and above 95% of 999 within-direction half-hour circular cue
rotations, else retire. Report delete-date range. Check directly from raw
files. No tuning after scores.
