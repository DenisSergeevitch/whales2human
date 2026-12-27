# The S04 gain survives a clipping veto on one date only

The [Remote split](id-bandnull-remotesplit.md) raised exact worksheet recovery from **350 to 519 of 758** on S04. It recovered 170 new rows and lost one previous match. However, **81 of 117 proposed splits touched near-full-scale input**, including every proposal on May 23. Vetoing those splits kept 415 matches, with all 65 extra hits on May 20. This leaves no unclipped split test on the second date.

[Plan](id-bandnull-wards04-plan.md) · [Code](id-bandnull-wards04.py) · [Aggregate results](id-bandnull-wards04.csv)

| May 2018 | Rows | Gap hits | Inclusive hits | Near-limit / proposed splits | Hits with veto |
|---|---:|---:|---:|---:|---:|
| 20 |586|252|391|61 / 97|317|
| 23 |172|98|128|20 / 20|98|
| Total |758|350|519|81 / 117|415|

The fractions of multi-mark outputs exactly matching a listed set were 350/543 before splitting, 519/660 after splitting and 415/579 after the veto. All pooled row sets were distinct. Under 999 within-group membership shuffles preserving split sizes, the inclusive count ranged from 349 to 357 and the veto count from 350 to 354. This checks alignment conditional on split selection, without establishing independent sources.

## Three ways to count damage

| Date and screen | Splits | Both children exact | Neither exact | Previously exact group broken | Listed rows torn |
|---|---:|---:|---:|---:|---:|
| May 20 inclusive |97|65|23|0|25|
| May 23 inclusive |20|15|4|1|4|
| May 20 veto |36|32|3|0|3|
| May 23 veto |0|0|0|0|0|

Only one previously exact match was destroyed. That count misses damage inside already merged or incomplete rows. A torn row has marks in both children of a split and is counted once per file. A separate recount checked whether the number of predicted groups containing marks of each row increased. The 27 splits with neither child exact need not coincide with the 29 torn rows. Unlisted or shared events remain unresolved.

## Transfer and replay

Use the [S04 launch panel](../SOURCES.md#s04-may-recordings) from Gubnitsky, Mevorach, Gero, Gruber and Diamant. Verify all 27 first worksheets and 27 mono PCM16 FLAC files against the manifests in Git object 134c8a46e. Omit redundant sw140b recordings 19, 21 and 26. Unlike the selected seven-mark windows of [#2166](https://github.com/DenisSergeevitch/whales2human/pull/2166), every listed row enters here. Read only numeric arrivals from column five onward. All 4,421 marks fell inside their files and the declared sizes matched. The frozen pooling rule retained 4,420 marks. The worksheets still supply click times.

Resample 60 kHz to 96 kHz with SciPy resample_poly(8,5) before the unchanged Remote filter and split. This preserves the 2 ms analysis duration and 2–24 kHz bins. Of 549 gap groups, 343 were too small, two repeated a peak, 33 failed child size and 54 failed silhouette. No cut was incomplete. For the veto, map each refined peak back to the nearest native sample and check its raw 120-sample window beginning 30 samples earlier. Any absolute sample at least 0.999 of full scale keeps that group intact. This is a conservative near-limit screen. It does not establish that clipping caused the gain.

The two dates are reused across earlier studies. No tuning on S04, identification of animals or independence of multiple views within a day is claimed. Use the same Python environment as the Remote replay.

```sh
python3 -IB experiments/id-bandnull-wards04.py ../inputs/S04
git diff --exit-code -- experiments/id-bandnull-wards04.csv
```
