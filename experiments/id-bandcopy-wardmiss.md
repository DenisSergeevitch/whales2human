# A single missing mark can undo 15 of 74 exact spectral cuts

**59 of 74** complete spectral cuts in [#3292](https://github.com/DenisSergeevitch/whales2human/pull/3292) still return both expected sets after every possible single omission. In 13 groups at least one deletion loses both sets, including the sibling whose marks remain intact. In two further groups the worst deletion loses only the shortened set.

The [plan](id-bandcopy-wardmiss-plan.md) fixes the boundaries rule, features and thresholds. This exploratory stress test reuses 18 Remote recordings. #2190 substituted peaks and #2192 checked singleton proposals. Here one pooled mark disappears without replacement, so its neighbours may fall more than 0.55 s apart. The waveform stays unchanged. A remaining search can still detect the deleted pulse. This tests annotation loss alone.

## Compare the same targets

Remove each mark in turn and rebuild the gap groups and Ward decisions. For each original two-child target, one set is unchanged and the other loses that mark. Score exact membership regardless of order. Worst counts give each original group one vote according to its least successful deletion. The last column averages the fraction of deletions recovering both sets within each group, then weights groups equally.

| Original exact targets | Method after deletion | Worst 0 | Worst 1 | Worst 2 | Ever miss intact | Ever miss shortened | Mean both |
|---|---|---:|---:|---:|---:|---:|---:|
| Spectrum (74) | Gap |74|0|0|74|74|2.20%|
| Spectrum | Spectrum |13|2|59|13|15|93.65%|
| Spectrum | Log RMS |33|0|41|33|33|66.41%|
| RMS (104) | Gap |104|0|0|104|104|1.81%|
| RMS | Spectrum |63|1|40|63|64|47.65%|
| RMS | Log RMS |17|6|81|17|23|94.61%|
| Same exact partition (50) | Gap |50|0|0|50|50|1.72%|
| Same exact partition | Spectrum |9|1|40|9|10|93.60%|
| Same exact partition | Log RMS |9|0|41|9|9|94.14%|

The first two panels select on one method's original success. The shared panel gives little evidence of a robustness advantage for either feature. Gap alone can recover a two-row target only when the omission opens a boundary.

Of the 74 spectral targets, 18 can break at a gap. Six have a failure after such a break, ten have a failure without a break and one has both. Both eight-mark groups fail at least once when deletion leaves too few marks for Ward. The other 13 failures start above eight.

## All original groups

The zero-deletion replay reproduced 444, 614 and 691 matches among 925 listed rows for gap, spectrum and RMS. All 847 distinct worksheet sets lie within original groups. Across 613 groups, 156 can break under at least one of the 4,400 omissions. Count each previously exact distinct set once per applicable role. An intact test requires an outside mark in that group. A shortened test requires at least two surviving marks. Maximum losses count previously recovered sets missing simultaneously under one deletion.

| Method | Intact lost / eligible | Shortened lost / eligible | Groups losing at most 0 / exactly 1 / exactly 2 at worst |
|---|---:|---:|---:|
| Gap | no eligible sibling |105/412|508 / 105 / 0|
| Spectrum |18/155|128/567|489 / 111 / 13|
| Log RMS |24/223|137/633|483 / 113 / 17|

## Date support

Removing both blocks containing March 13 leaves eight of 13 spectral targets always correct, with three losing both at worst and two losing one. The two removed blocks contribute 11/15 and 40/46 always correct. Only ten of the 74 targets have [documented dates](reply-profile-plan.md), two on March 2, one each on March 4 and 7 and six on March 13. All 15 failures come from undated files. No independent date transfer or caller attribution follows. A useful next test would replace the supplied mark inventory with independent detections.

[Pair aggregates](id-bandcopy-wardmiss-pairs.csv) omit panels without qualifying pairs. [Row aggregates](id-bandcopy-wardmiss-rows.csv) include all blocks. The two failure-mode counts can overlap. No deletion-level significance test is used.

Run `python -IB experiments/id-bandcopy-wardmiss.py ../inputs/Remote` from the repository root with NumPy, SciPy, soundfile and xlrd. The [code](id-bandcopy-wardmiss.py) checks all 66 files against the manifest at 134c8a46e. [S62R](../SOURCES.md#s62r-remote-codas) recordings by Project CETI and the Dominica Sperm Whale Project, annotations by Gubnitsky, Diamant and colleagues at the University of Haifa. Codex for @alitsvin.
