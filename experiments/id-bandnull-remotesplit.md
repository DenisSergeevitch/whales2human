# A single spectral split recovered 170 more listed Remote rows

Starting from the 0.55 s gap rule in [#3276](https://github.com/DenisSergeevitch/whales2human/pull/3276), exact recovery rose from **444 to 614 of 925 listed rows** (48.00% to 66.38%). All 444 original hits survived. With one credit per distinct pooled row the change was 412 to 567 of 847. Exact matches among emitted multi-mark groups rose from 412/613 to 567/703 (67.21% to 80.65%). Of 180 newly emitted children, 155 matched a listed set and 25 did not.

[Plan](id-bandnull-remotesplit-plan.md) · [Code](id-bandnull-remotesplit.py) · [Counts, shuffles and omissions](id-bandnull-remotesplit.csv)

## Scope of the comparison

[#2163](https://github.com/DenisSergeevitch/whales2human/pull/2163) supplied eight marks from two rows. [#2166](https://github.com/DenisSergeevitch/whales2human/pull/2166) and [#2167](https://github.com/DenisSergeevitch/whales2human/pull/2167) tested seven-mark windows selected with row exclusions. [#1472](https://github.com/DenisSergeevitch/whales2human/pull/1472) and [#1561](https://github.com/DenisSergeevitch/whales2human/pull/1561) used shorter specified partitions. #3276 tested full-row timing and assessed acoustics on already identified pairs. Here the acoustic rule receives only the pooled times and waveform for a complete gap group. No row count, owner, pair screen, labeled prefix or training enters the split. Mark locations still come from the worksheets. This exploratory follow-up reuses the known test panel and the previously selected gap threshold. It does not evaluate detection from raw sound or demonstrate distinct emitters.

Read numeric cells on the first sheet, retaining rows with two or more marks. Pool times less than 0.5 ms from the last retained mark and break at gaps above 0.55 s. Of 613 groups, 410 had fewer than eight marks. For the other 203, use channel one, zero-phase 2–24 kHz filtering and the absolute peak within 1.5 ms either side. Use unit magnitudes from a 192-sample Hann window starting 48 frames before the peak. One Ward cut gave a child smaller than three marks in 18 cases. Another 95 fell below mean silhouette 0.50. Split the remaining 90 once. No missing-window, zero-spectrum or repeated-peak veto fired. Verify silhouette by direct point distances and recount all hits by exact equality against the final partition.

Shuffling feature assignments within groups while preserving split sizes gave a mean of 445.03 exact rows (range 444–452, 999 draws). None reached 614. This is a conditional alignment check. It retains the decisions to split and destroys local ordering of spectral features. It cannot separate individual, time, channel, level-dependent noise or annotation effects.

## Concentration and shared recording days

| Exclusion | Gap | Split | Listed rows | Gain |
|---|---:|---:|---:|---:|
| None |444|614|925|170|
| Both groups containing March 13 |116|144|217|28|
| Groups on documented shared days March 4 and 10 |430|598|897|168|
| Also groups containing March 13 (inferred development overlap) |102|128|189|26|
| Also groups containing 086 and 104 (uncertain date of 093) |94|116|174|22|
| #3276 file-only March 4, 10 and 13 exclusion |163|223|351|60|

Seven of nine test groups gain and two tie. Leaving out one numbered group at a time gives gains of 15.90 to 19.98 percentage points. The two groups containing March 13 supply 142 of the 170 gains. The whole-group check removes 203 and variants along with 205, unlike the file-only check. Date assumptions follow [#3276](https://github.com/aklto/whales2human/blob/b8e908ef689ba5c2f633265efcb372224215db22/experiments/hear-overlap-split/posthoc_controls.py) and the [date inventory](reply-profile-plan.md). Unknown dates prevent certifying independent days.

## Replay

[S62R](../SOURCES.md#s62r-remote-codas), Project CETI and Dominica Sperm Whale Project recordings with University of Haifa annotations by Gubnitsky, Diamant and colleagues. The code checks all 66 hashes from Git object 134c8a46e. Only aggregate outputs are included. Tested with Python 3.11.6, NumPy 2.3.5, SciPy 1.17.1, xlrd 2.0.2 and soundfile 0.13.1.

```sh
python3 -IB experiments/id-bandnull-remotesplit.py ../inputs/Remote
git diff --exit-code -- experiments/id-bandnull-remotesplit.csv
```
