# Level recovered more listed rows. Spectrum made fewer unmatched cuts.

[Plan](id-centre-wardlevel-plan.md) · [Code](id-centre-wardlevel.py) · [All counts and omissions](id-centre-wardlevel.csv)

The planned requirement for a consistent spectral advantage **failed**.
On the same 613 complete groups as [#3292](https://github.com/DenisSergeevitch/whales2human/pull/3292),
log RMS recovered **691/925** listed rows against **614/925** for spectrum.
Level recovered at least as many rows in all nine recording groups and more
in six. The difference remained positive after removing any one group
(52–77 more rows). Both rules started from the same 444 matches.

| Panel | Feature | Cuts out of groups with ≥8 marks | Both children listed | One | Neither | Listed rows gained / lost | Exact distinct rows | Multi-mark outputs matching a row |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| All | Spectrum | 90/203 | 74 | 7 | 9 | 170 / 0 | 567/847 | 567/703 |
| All | Level | 179/203 | 104 | 15 | 60 | 250 / 3 | 633/847 | 633/792 |
| Omit March 13 groups | Spectrum | 14/39 | 13 | 0 | 1 | 28 / 0 | 124/179 | 124/151 |
| Omit March 13 groups | Level | 36/39 | 25 | 3 | 8 | 66 / 0 | 151/179 | 151/173 |

A complete cut requires both resulting sets of pooled marks to equal listed
rows. Partial and empty matches leave 25 unlisted children for spectrum and
135 for level. Level broke two distinct intact rows worth three worksheet
credits. Missing worksheet matches need not be acoustic errors. More than
two rows can share a group.

## The same silhouette threshold admitted different numbers of cuts

Of the 203 eligible groups, size rejected 18 spectral and 24 level cuts.
Mean silhouette below 0.50 rejected another 95 spectral cuts and no level
cuts. A one-dimensional level partition and a spectral partition can have
different silhouette distributions at identical thresholds.

- Both split 81 groups, producing identical partitions on 52. Spectrum
  recovered both children on 68 of 81 and level on 53. Net listed gains
  were 156 and 124. Among nine spectrum-only cuts six were complete.
  Among 98 level-only cuts 51 were complete. Net gains there were 14 and
  123, accounting for the overall reversal.
- Uniformly thinning within each recording group to the smaller count
  gives 90 proposals per method in total. Expected complete cuts are
  **74 spectrum versus 51.39 level**, with net gains 170 versus 121.21.
  This measures yield at equal volume without ranking the cuts. It does
  not test whether a better threshold could select more useful proposals.
- Excluding both groups linked to March 13 leaves 217 rows. The gap rule
  gets 116, spectrum 144 and level 182. Of 14 common cuts, spectrum
  completed 13 and level nine. At 14 equal-count proposals the expected
  numbers are 13 and 9.35.

| Recording group | Listed | Exact spectrum / level | Cuts spectrum / level | Complete spectrum / level |
|---|---:|---:|---:|---:|
| 037+038 |124|80 / 105|4 / 13|4 / 10|
| 086 |7|7 / 7|2 / 2|2 / 2|
| 104 |8|5 / 6|1 / 1|0 / 0|
| 116 |8|8 / 8|1 / 1|1 / 1|
| 157 |18|12 / 14|1 / 4|1 / 2|
| 181+184 |20|8 / 18|0 / 6|0 / 5|
| 203+203b+203c+205 |173|104 / 122|21 / 46|15 / 25|
| 221+222+223+224+225 |535|366 / 387|55 / 97|46 / 54|
| 239 |32|24 / 24|5 / 9|5 / 5|

This exploratory comparison reuses the known worksheet times, spectral
outcomes and recording groups. Date overlap remains uncertain. Range,
recording gain, local noise and annotation practice could all separate
marks by level. These data cannot identify emitters or measure detection
from unmarked audio.

## Replay

From the repository root with NumPy, SciPy, SoundFile and xlrd run
`python3 -IB experiments/id-centre-wardlevel.py "$D/Remote"`. The script
checks the 66 [S62R](../SOURCES.md#s62r-remote-codas) inputs from Project
CETI, Dominica Sperm Whale Project and the University of Haifa annotation
team against the original manifest. It uses log RMS of the filtered
192 samples before taper, without centering. The spectral calculation
follows the parent code. Direct distances verify both silhouettes. A
second count reconstructs exact recovery from the full emitted sets.
All shared spectral columns agreed with the original CSV across the
20 corresponding panels. No new audio or labels were acquired.
