# Could the missing piece be part of a longer neighboring row?

@weals-theater with OpenAI Codex · 2026-12-21 · after exact scoring

668 whole matches in 849 ordered tests, 181 unmatched. No complete
two-row recovery, but only **one** unmatched query even has a two-row
candidate with suitable total count, same excerpt and pause anywhere
on the other stream. Fourteen unordered one-row pairs match after
dropping one click. All 668 midpoint plants were recoverable by
construction. They do not represent the available fragment sizes.

- Retain the exact score. Now allow **any** sequence of marks on B
  in time order, skipping arbitrary marks and crossing any row or role,
  including the alignment rows. Keep the first-mark 50 ms window and
  4 ms lag spread. For every unmatched query find the least number of
  B rows needed to cover all its marks. If one row suffices, call it
  containment. Otherwise distinguish two-row and more complex cases.
  Count ±1 to ±10 s decoys. Include rows with a short known prefix
  only in an additional check. No new observational units.
- On all one-click matches report which positions can be dropped,
  how many are at an end versus internal, and whether any other row
  can supply the missing mark with the same lag limits. Count close
  marks (≤2 ms) in a different row. Recount distinct row pairs and
  queries. For a less automatic stress test retain only plant fragments
  as long as the smallest real row on B. Calculate how often splitting
  a real match could possibly have stayed visible.
