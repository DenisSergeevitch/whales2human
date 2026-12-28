# Subtraction also recovers a different coda's ending

On 86 matched backgrounds, subtracting the strong click raised localization of a planted ending from **111 to 175 of 344** placements. Keeping the same target template but planting another coda's ending raised localization from **13 to 30 of 344**. Thus part of the sensitivity gain extends to the substitute. A larger gain remains for the target. Detection alone does not establish which coda an extra pulse belongs to.

[Plan](id-bandnull-impostor-plan.md) · [Code](id-bandnull-impostor.py) · [Counts and thresholds](id-bandnull-impostor.csv) · [Block means and omissions](id-bandnull-impostor-rates.csv)

## Paired check

The [#3235 procedure](https://github.com/SeiOkami/whales2human/blob/b33a42156bdf05bd0047870badb58dbfbb1ac8fe/experiments/recheck-s07-nuisance-terminal/README.md) reproduced 101 backgrounds, 140/404 to 220/404 recoveries and 6/101 to 5/101 unchanged-window alerts. The 101 backgrounds used 70 distinct target donors. We retained its two detector-specific thresholds for each held block, including all original training backgrounds from other blocks. No added waveform entered calibration.

For each original pair, search the 180 eligible final donors for a third PCM component in the same REC, with a different annotated Whale slot from the target and a final mark strictly before the competing click. Take the nearest nominal time to the original donor's final mark, breaking ties by clip number. Keep the target prefix template and nuisance fit. Match the two-channel norm at −12 dB, preserving each pulse's channel balance. Test the same four positions (−4, −2, +2, +4 ms). Count any score above threshold and separately require the best center to fall within 60 frames (0.5 ms) of the addition. This tests matching of a planted ending, not an observed role error.

| Panel | Backgrounds | Target near | Substitute near | Target any | Substitute any | Unchanged any |
|---|---:|---:|---:|---:|---:|---:|
| Matched | 86 | 111 → 175 | 13 → 30 | 112 → 175 | 14 → 37 | 2 → 3 |
| Disjoint | 24 | 30 → 52 | 2 → 15 | 30 → 52 | 2 → 18 | 0 → 1 |

Arrows compare ordinary to subtracted. Addition denominators are 344 and 96. Unchanged windows count once per background. On those windows the winning alert happened to be near a planned position 0 → 2 times out of 344 and 0 → 1 out of 96. Those four positions reuse one search.

| Block suffix | Matched / original | Disjoint | Target near, matched | Substitute near, matched |
|---|---:|---:|---:|---:|
|124|25/25|7|43 → 48|2 → 4|
|3872|21/21|6|7 → 18|0 → 3|
|4333|0/4|0|–|–|
|513|4/11|2|6 → 8|0 → 0|
|629|0/2|0|–|–|
|7071|17/18|5|12 → 40|2 → 8|
|7223|19/20|4|43 → 61|9 → 15|

Matched backgrounds use 58 target and 56 substitute clips, 91 distinct donors in total and 98 components across all roles. Taking triples in increasing background clip order and skipping any reused component leaves 24 triples on 72 components. This is one greedy packing. In the counts file, donor inventory on original rows includes available substitutes even though their outcomes are reported only on common support.

Equal weight for each of the five nonempty blocks gives target localization 32.61% → 51.70% and substitute 3.36% → 7.81%. The increase in the target-minus-substitute gap is 14.63 percentage points. Omitting each contributing block from scoring leaves +10.20 to +17.54 points. The disjoint check gives 31.99% → 55.57% and 1.43% → 14.36%, a gap increase of 10.65 points (+7.07 to +15.10 under omissions). These means include all supported blocks, even when fewer than five triples remain. No threshold is refitted after deletion.

One previously studied tag and day, sw061b on 2 March 2015. The substitute differs in both template membership and annotated slot. It can share the competing click's slot. This does not isolate a role effect or identify any emitter. Neither the repeated placements nor different triples from one REC are independent biological replicates.

## Replay

Use Python 3.11, NumPy and SciPy (local replay 2.4.6 and 1.17.1). Supply the [external score.py](https://github.com/SeiOkami/whales2human/blob/b33a42156bdf05bd0047870badb58dbfbb1ac8fe/experiments/recheck-s07-nuisance-terminal/score.py) by @SeiOkami outside this repository. SHA-256 must be `8478170d4e4f33bf50722b5e58803c13f94b6bce37e6743be3f8717dc672de8a`. The wrapper checks it before import and stages the verified manifest from the checkout (experiments/stereo-caller-label.sha256) in a temporary directory. Inputs are [S07](../SOURCES.md#s07-wham-clips) WhAM 1204–1422 from Paradise et al. and DSWP (CC BY 4.0) and [S19A](../SOURCES.md#s19a-retagged-deployment) from Assayag et al. under S19A/retagged.csv. No private cases or input rows are exported.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id-bandnull-impostor.py ../inputs /path/to/score.py
git diff --exit-code -- experiments/id-bandnull-impostor*.csv
```
