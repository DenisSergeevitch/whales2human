# Supplement after the first score, before examining repair positions

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Four positive blocks (4, 9, 28, 38) lose their minimum cost after
the best single deletion. Block 35 does not even fit two paths.
That raises a more specific question. Does alternation become feasible
because dropping one point **changes the phase**, or just because one
delay is exceptional? Keep these five blocks at V = 6 and E = 1.
For every position, separately try

* **Remove** the entire row, flipping parity of the suffix.
* **Mask** only its delay, keeping its position and all other parities.
* **One path** after the same removal. Phase is then irrelevant.

Report all successful source-line pairs for each operation. Also give
the minimum displacement of a single reported delay, with both the
midpoint and its position fixed, to make strict alternation possible
at the original error allowance. Intersect the intervals imposed on
the reported value by all other same-parity observations. If these
others already disagree no displacement can help. Give one smallest
repair, ties by earliest position. No change to any actual source data.
Contrast the number of rows to suppress with the number of hidden rows
to insert. Check removals and masks by direct path envelopes.
