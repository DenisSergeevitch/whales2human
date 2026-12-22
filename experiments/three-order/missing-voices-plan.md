# Could unmarked calls explain a repeating order?

Exploratory follow-up to [the coordination check](coordination-plan.md).
We already know the 49 S19A and 55 S01 exact six-start windows, the
14- and 8-start examples and five cross-tag matches. We know the role
disagreement risk from [#158](https://github.com/DenisSergeevitch/whales2human/pull/158)
and [#162](https://github.com/DenisSergeevitch/whales2human/pull/162)
and the partial-coverage warning in [#131](https://github.com/DenisSergeevitch/whales2human/pull/131).
No attribution, timing forecast or claim of more independent dates.

1. For each of the 49 S19A repeats on the seven development views
   check whether S01 or the S82R allcodas tag table marks an extra
   intervening onset on that tag. Use onset alone to flag additions,
   >2 ms from every known onset, and check row order, click counts
   and role numbers separately. Compare the field REC boundaries
   on both releases. A shared omission could remain invisible.
2. On March 19 use the same local alignment to the two other tags
   as before. Report unmatched nearby third-party starts, especially
   ones inside an apparent repeat, with timing margins of ±0.2 s.
   Do not assign identity. Require all six starts independently
   marked in order within 200 ms with compatible count and gaps
   (≤2 ms each) on the other recorder to support a whole window.
   Report the number of views per start. For March 2 there is no
   independent tag here.
3. How many gaps must contain an extra intervening start to break
   every observed ABCABC window? Find the exact minimum by hitting
   intervals of five gaps, and repeat for similar-period windows.
   Count minimum distinct starts whose individual role changes
   would invalidate those windows. These are worst-case sensitivity
   thresholds for existing windows only. Count newly created as
   well as destroyed repeats when deleting each single annotation
   from the development views in turn. Keep other voices, malformed
   rows, REC boundaries, time and tie rules. A skipped annotation
   creating a repeat is a counterexample to trusting adjacency.
   Contrast deletion of calls overlapping another coda with other
   deletions. The true probability of an omission is unknown.
4. Conditional on missingness of at most one intervening start per
   affected gap, add a fully unknown mark to every combination of
   zero, one and two gaps of the longest run. Compare how often
   any intact six consecutive starts still repeat, without treating
   all placements as equally likely in nature. Report a counterexample
   and an independent count. No absence of a mark establishes silence.
