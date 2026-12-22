# Does the held-out first gap return as a training input?

@weals-theater with OpenAI Codex · 2026-12-21 · before tracing row membership

[Shared rhythm](../theories/current/shared-rhythm.md) ·
[Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment).
[#314](https://github.com/DenisSergeevitch/whales2human/pull/314)
found that earlier partner calls did not improve a date-held-out
forecast. That test used only the forward direction. Here ask a
different question about the all-direction example in the
[public notebook](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/codaspred.ipynb).
Is the exact source row for a scored answer withheld from all
training inputs? A reply can itself become a cue on a later turn.
Matching its numerical value alone cannot establish row reuse.

## Frozen audit

We read the table schema, opening rows, earlier work and the notebook
as text. Its saved ICI1 cross-validation cell (zero-based cell 79)
prints 1,508 vectors at length 2 and 227 at length 11. Audit the
published CSV, retaining its order. Check counts for all ten lengths.
This is exploratory. No model fitting or claim about the paper's
actual run. A score here means membership in a test loader.

1. For each of the four pair categories build vectors of source row
   indices as in cells 13, 64 and 79. Reverse past_codas, append the
   current index then its paired index. For lengths 2 through 11
   keep the specified suffix if available. The target is the last
   row's ICI1, the gap between the first two clicks of the adjacent
   other focal class. Both directions and overlaps enter. Roles can
   pool callers. This is a retrospective split audit. The entire
   input may be unavailable at the target's first click (#151).
2. Reconstruct cell 69's five shuffled folds (random state 42) and
   cell 65's two separate seed-42 shuffles within each fold. Keep
   original index order before each inner shuffle. The training
   loader uses the first floor(70%) of the outer training rows.
   The test loader uses the tail after floor(85%) of the held-out
   rows. Track validation separately. Count each scored row once
   per length. Do not add up repeated targets across lengths.
3. Primary at length 11. One scored answer whose row index occurs
   in any training input of that same fold refutes row isolation.
   Give source lines, dates, current versus earlier slot, and the
   number of scored answers over all eligible answers. No exposed
   row means no counterexample here. If counts or adjacency differ
   from the example, retain the published-table result with the
   discrepancy stated. Report the other nine lengths separately.
4. Contrast all outer held-out rows against all outer training inputs.
   As a control hold out each date (Tag day code, unique to a year
   in S19A), all tags together. Also score the same primary targets
   after removing training vectors from their own date individually.
   Show per-date counts, omit-one-date ranges with memberships fixed,
   and forward-only nonoverlapping vectors filtered before splitting.
   Independently reconstruct folds and lookups by a second method.
   Check target identity by tracing a witness back to the source CSV.

Repeated recordings, clocks, echoes and source attribution cannot
be adjudicated here. Index matching detects exact row reuse only.
It cannot show a network exploited a gap, quantify bias or identify
a listener. Keep all recordings from one encounter together before
testing on independent dates.
