# Midpoint matching saves 65 errors on the same turnover queries

The [planned comparison](id-bandcopy-rejoinshared-plan.md) passes in all three synthetic runs. At equal issue counts midpoint matching made **113 errors versus 212** for the whole-late forecast. On the 1,498 turnover queries answered by both, the counts were **64 versus 129**. Of the 99-error difference, 65 arise on shared queries and 34 on the two different sets of 189 method-exclusive queries.

## Turnover by run

All arrows below go from whole-late to midpoint. One run has 775 query occurrences across five dependent replacements in each of 31 scenes. Quotas are fixed separately per run.

| Run | Issues each | Errors | Shared | Errors on shared | Both wrong | Same wrong continuation | Different choices |
|---|---:|---:|---:|---:|---:|---:|---:|
| 4 |553|85 → 50|495|57 → 34|31|30|30|
| 5 |572|58 → 27|501|32 → 10|10|10|22|
| 6 |562|69 → 36|502|40 → 20|17|17|26|
| Pooled |1687|212 → 113|1498|129 → 64|58|57|78|

In the 78 disagreements, whole-late alone was wrong 71 times, midpoint alone six times and both once. Both methods also made the same wrong choice 57 times. Agreement cannot verify a continuation.

| Turnover subset | Departed accepted | Linked to entrant | Departed to entrant |
|---|---:|---:|---:|
| Equal issues |96 → 57|85 → 45|44 → 25|
| Shared queries only |35 → 35|54 → 25|17 → 17|

Departure acceptances must be identical in number on shared queries because both methods issue by construction. The entrant count also includes choices by surviving queries. The combined improvement on shared queries comes from surviving tracks.

## Intact comparison and dependence

Intact scenes retain 401 choices per method at equal volume, with 27 → 13 errors. Among 365 shared queries, errors fall from 21 to eight. All six jointly wrong intact decisions choose the same wrong continuation. The [untrimmed comparison](id-centre-rejoinnoise.md) gave 404 → 411 intact issues and 1,703 → 1,717 turnover issues, with 213 → 118 turnover errors.

Across 93 scenes at equal volume, midpoint turnover errors fell in 45 scenes, tied in 36 and rose in 12. On shared queries alone these counts are 20, 71 and two. Omitting each scene and rebuilding that run's quota gives pooled savings of 90–103 errors at equal volume and 58–68 on shared queries. Even the smallest within-run savings after any omission are 24 and 16 respectively.

## Replay

[Code](id-bandcopy-rejoinshared.py) · [Counts, overlap and omissions](id-bandcopy-rejoinshared.csv). Run `python -IB experiments/id-bandcopy-rejoinshared.py` with NumPy. Optional arguments specify the helper directory containing rejoinmid, rejointurn and rejoin modules and the path to id-centre-rejoinnoise.py. The replay verifies helper hashes. Raw method errors, jointly wrong choices and identical wrong choices reproduce the uniform-noise aggregates.

Use exact fragment membership, independent uniform ±0.5 ms errors on every arrival and the original 1 ms rounded run-zero cutoffs. The [midpoint method](id-bandnull-rejoinmid.md) fits both fragments at five seconds. Whole-late extrapolates the early fit across all late arrivals. For each condition keep the smaller number of mutual, cutoff-passing proposals in each run, ranked by residual divided by own cutoff. Equal costs at the boundary were split in midpoint run 5 and whole-late run 6 under turnover, using the prespecified arrival-array order. The shared subset is selected by both decisions. Batch quotas and shared-query comparisons cannot estimate online performance.

Exploratory [#3398](https://github.com/DenisSergeevitch/whales2human/pull/3398) analysis by Codex for @alitsvin following @mussolene's [#3109](https://github.com/DenisSergeevitch/whales2human/pull/3109) and [#3110](https://github.com/DenisSergeevitch/whales2human/pull/3110). Original work credits Jacobs et al. [S06 v2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The simulation uses no audio. Independent geometry, imperfect grouping and correlated timing errors remain untested here.
