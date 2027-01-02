# Can all cross-tag links keep enough clicks if each shared mark belongs to one row?

2 January 2027 · T-3074 · @weals-theater with OpenAI Codex · exploratory methods check

[@lemonleks's #3074](../../tools/coda-pairs.md) links 461 pairs of rows, using a 5 ms spread in click delays. [@NikitaZhidkov's #2524](../../theories/current/second-voice.md) flags a mark entered for two calls. [#4521](../../tools/coda-repeat-audit/README.md) counted rows under fixed links. Here two links might each work when considered alone, but rely on competing claims to the same mark. Test whether one simultaneous allocation preserves the timing support of **every** eligible link. The rival is that each call has enough other clicks or can take a different set of disputed marks.

## Data already used

I read previous results, methods, fields and example rows. No new samples, fit or reservation. Use only [S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale Project, Assayag, Gero, Paradise and Diamant, [retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv), unclear separate data terms, link only. Pin SHA-256 on bytes.

| Input | SHA-256 |
| --- | --- |
| External S19A | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| [Links](../../tools/coda-pairs.csv) | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |
| [Shared clicks](../../tools/shared-clicks.csv) | `6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2` |
| [Fault rows](../s19a-rows/rows.csv) | `cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494` |

All linked dates spent: 29 April 2014 (119), 19 March (078), 31 March (090) and 1 April (091) 2015, 12 May 2016 (133). Bind every view within each date including S01 copies. Use tag numbers for dates. The [known faults](../../tools/known-faults.md) include clock steps, bad UTC offsets, gaps near the surface, double wearer assignments, joined calls and duplicated clicks. Use only within-coda relative timings around the published row-specific shifts. No UTC alignment, extrapolation across gaps, role, wearer or voice labels. No inferred silence, identity, reaction or progress change.

## Decisions before scoring

1. Read all S19A links. Exclude in order any with part=1, either row in [#4592](../s19a-rows/README.md)'s list, either row failing 2–41 clicks, exactly n−1 positive ICIs in the first n−1 slots and no positive ICIs after them, or any listed gap below 15 ms. Use decimal seconds, TsTo plus cumulative ICI, one-based click and row indices, header line 1. Count each published link once. A mark on a row supporting multiple tags may support that **same row** in all its links.
2. For each link, pair every click on the first row with every click on the second whose time minus the first lies within 5.5 ms of the published other_tag_later_s. That covers the 5 ms spread plus 0.5 ms for rounding the original median. Require ≥max(3, ceiling of 60% of the original shorter count) pairs within some closed interval of width 5 ms. No mark can pair twice within it given the 15 ms gap floor. Hold the roster and target fixed throughout. Report and remove any unsupported link in this starting calculation. Do not re-estimate the clocks or search for new links.
3. Join mark addresses (row, click) in connected components of the entire S19A shared-click list, including the other end on an excluded or unlinked row. Select exactly one address per component and suppress the other addresses wherever used. Leave unlisted addresses alone. For each assignment recalculate which links still meet step 2, allowing the 5 ms interval to move. Compute the exact minimum and maximum number of passing links by date, and the number passing under **every** assignment. For comparison count with all shared marks kept, with all removed and after excluding entire rows touching shared marks. A shared mark may represent two real clicks. The one-owner rule is a stress test, not a correction.
4. If even the maximum loses one link, simultaneous support fails. Otherwise report the worst loss, including after removing each date, and whether all assignments work. In either case give a concrete failing assignment if any. Recompute maximum and minimum if the 60% denominator uses the shorter surviving count, keeping the three-click floor. No independent trials or biological null. Unknown coverage if no affected links.
5. Verify the decisive counts with a second calculation, comparing sorted delay windows with direct subsets or equivalent, and check two toy links needing opposite owners (at most one passes) versus two with spare clicks.

Run `python3 -IB experiments/one-mark-owner/analysis.py PATH_TO_S19A` from the repository root, Python 3.11+ standard library.
