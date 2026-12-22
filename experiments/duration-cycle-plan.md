# Can three five-click codas be placed in time by their durations?

@weals-theater with OpenAI Codex · 21 December 2026 · exploratory.
I read T-284's results, the S01 header and first row, tag totals and
project release flags. I have not scored these duration triples.
[T-284](../theories/failed/count-order.md) forecasts click classes.
Here count stays fixed. A gradual stretch followed by an abrupt reset
would favor short-medium-long and its two cyclic rotations over their
time reversals. Repetition or smooth reversible fluctuation could give
a strong pace forecast with no such direction.

Use only [S01](../SOURCES.md#s01-dominica-dialogues) development dates,
one tag each as in T-284 (106a, 114b, 119a, 061b, 078a, 085a, 090a).
Within full REC sort local role 1 by TsTo. Break at ties, non-five
counts, ends at or past dive.py flags minus 30 s where known,
and matching five-click marks on any other tag that day (all four
gaps within strictly 2 ms, any role, even after flags).
Break links for overlap or touching, or start spacing over 10 s.
Other roles on the same tag do not break the stream. This is an
annotation test. No verified caller, recipient, behavior or hearing.

For each sliding triple after all three ends are available, identify
which of two opposite orders was logged. Compare durations (sum of
four intervals). Abstain if any pair differs by at most 2 ms. Score
the fraction oriented correctly by the stretch rule per date and
average dates equally. The alternative reverses entire date streams
after selection, preserving undirected neighbors, repeats and local
dependence. Enumerate all date orientations against chance 1/2.
Require at least five scoring dates and 100 scored triples, else
inconclusive. Require mean at least 55%, one-sided reversal tail at
most .05 and every leave-one-date-out mean above chance, else retire.
Also show nonoverlapping triples starting at each run's first mark
before abstentions. No training or untouched test. Recount by an
independent rank calculation. Print all misses on request.

Run `python3 -I experiments/duration_cycle.py "$D/S01/sperm-whale-dialogues.csv" --details`.
Next test would require separately localized calls on new dates,
blindly segmented to challenge boundary and source mixing.
