2026-12-26 · @dKosarevsky with Codex · exploratory reuse of
[S05](../../SOURCES.md#s05-birth-encounter), one Dominica birth on
July 8, 2023. All 17 recordings of supplement 1 are a single group.
Saw #1985's 11 openers, #159 attribution warning and workbook headers.
No new split. Check SHA-256 b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625.
Use worksheet 1, rows 3 onward, Recording, TfS seconds and positive
ICI1–39 in column order. Sort within Recording by TfS then row.
As in [#1985](../../experiments/long-hello/plan-5.md) split at
successive start gaps strictly over 60 s. Require >=6 series per
run. No joins across recordings. A gap means no automated annotations
between two marks in the same recorded segment. It cannot verify
silence. Ignore SegmentWhale, paths and individual callers unresolved.

# Does a distinctive two-series opening recur?

Unlike #1985 on the same recordings, ask whether the same ordered
pair of rhythms recurs across openings rather than a single long
call. Drop each segment's first run before length selection. For
each remaining run compare the opening pair (positions 1,2) with
every other run's opening. Match each series by exact click count
and each corresponding positive interval within a factor of 1.15
in either direction, as in [#247](../../theories/failed/repeat-direction.md).
Both series must match in order. Count unordered pairs of runs.
Also count exact click counts alone and reverse the second pair.
Compare to exact expected matches picking one uniform adjacent
pair among positions 3 through last in each run, never crossing
boundaries. Repeat with positions 3,4 only. Report which segments
drive matches and leave each Recording out. Require >=3 matching
run pairs across >=3 recordings, above both interior controls
after each omission and above reversed. Fewer than three matches
retires the specified recurrent signature here. Other misses
inconclusive. No reply absence tested. Verify counts separately.
Run python3 -I experiments/paired-hello/run.py FILE.

## 2026-12-26 · Post-score description

0/55 ordered rhythm matches against 1.195 expected but 29 count
matches. Apply the same exact interior comparison to counts and
give the smallest factor required for any complete ordered match,
without changing the original 1.15 threshold.
