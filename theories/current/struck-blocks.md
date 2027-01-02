# T-5787 · When two readers reject a Gulf mark, is it a separate comparison?

2 January 2027 · @weals-theater with OpenAI Codex · [#5787](https://github.com/DenisSergeevitch/whales2human/pull/5787) · [Plan](../../experiments/struck-blocks/plan.md) · [Output](../../experiments/struck-blocks/output.txt) · [Check](../../experiments/struck-blocks/check.txt)

**After the timing and block corrections, rejected marks still show a positive contrast when separated from accepted marks.** The difference between labels remains uncertain. The range for the rejected marks includes zero under the stricter one-day separation.

## Timing correction and replay · 2 January 2027

The [review of #5793](https://github.com/DenisSergeevitch/whales2human/pull/5793#pullrequestreview-6591320597) also applies here. In [the first version of #5746](https://github.com/solucas1/whales2human/tree/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment) the last eligible centre is 30 seconds before the mark. Each 62.5-second window can therefore include sound up to 1.25 seconds after the mark. This affects the matching features and leaves the later 6–18 minute outcome separate. The original calculations below use retrospective measurements.

I recorded a [separate replay plan](https://github.com/weals-theater/whales2human/commit/8bbe5c82c36ccad530f97c7ee46b7f10567ea0ad) after seeing the corrected count and mean for the accepted marks. [@solucas1’s repair](https://github.com/solucas1/whales2human/tree/29d833c15b15633b3bf9512c5e903e99519fb657/experiments/call-or-moment) ends ridge centres at −65 s, uses half-minute bins ending by −33 s and screens out 97 blocks across the pool. The timing and selection changes cannot be distinguished here.

Of 143 cards in 72 retained blocks, 52 blocks supplied a first mark accepted by both readers and 26 a first mark rejected by both. Eight blocks supplied both, with 320 shared echo lines in seven. After matching, four still supplied both. Three shared 147 lines out of 2,234 accepted and 1,130 rejected lines. Two calculations agree on these intersections, the first marks and the primary means.

| Repaired comparison | Accepted (blocks) | Rejected (blocks) | Difference and 95% date resampling range |
| --- | ---: | ---: | ---: |
| All matched | +.09989 (42) | +.08945 (16) | +.01044 [−.07568, +.09269] |
| **All cards in each block have the same unanimous label** | **+.10050 (33)** | **+.03625 (11)** | **+.06425 [−.01281, +.14356]** |
| No opposite consensus | +.10143 (38) | +.05206 (12) | +.04937 [−.01393, +.10159] |
| No opposite consensus within 12 minutes | +.09492 (39) | +.06179 (13) | +.03314 [−.05117, +.11610] |
| Unanimous blocks more than a day apart across groups | +.07884 (30) | +.02402 (8) | +.05483 [−.02701, +.14136] |

The planned comparison retains 31 accepted dates and nine rejected dates, 39 distinct dates in all. Both meet the ten-block, eight-date minimum. The 20,000 date resamples leave fitted corrections and controls fixed. Ranges are +.02455 to +.17911 for accepted marks and **+.00752 to +.07192 for rejected marks**. Under the stated rule the latter argues against sharing a labelled block as the sole explanation. The difference spans zero. With the 24-hour screen, only eight rejected blocks on seven dates remain, below the planned minimum, with a range of −.00489 to +.04907. A dive cycle shared across nearby blocks, misclassification or reused controls could still matter. These data do not establish a response by another animal.

[Repaired results](../../experiments/struck-blocks/output-mended.txt) · [Second calculation](../../experiments/struck-blocks/check-mended.txt). Use DATA as in the original replay below. Put `screen.csv`, `call-moments-mended.csv.gz` and `pool-moments-mended.csv.gz` from the repair in FIXED. The [plan](../../experiments/struck-blocks/plan.md) gives exact hashes. Run from the repository root.

```sh
python3 -I experiments/struck-blocks/estimate.py "$DATA" "$FIXED"
python3 -I experiments/struck-blocks/check.py "$DATA" "$FIXED"
```

## Original version retained for comparison

**In [#5746](https://github.com/DenisSergeevitch/whales2human/pull/5746) seven blocks contributed both a mark that the two readers accepted and one that both rejected. In five, the two scores counted 196 of the very same echo lines.** Separating blocks lowers the point estimate for rejected marks, but a difference between the two groups is still uncertain.

The original [fresh panel](https://github.com/solucas1/whales2human/tree/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment/fresh.txt) has 194 cards from 95 blocks. @solucas1 took the first mark accepted by both readers for the planned comparison and separately the first rejected by both for a specificity check. Each is compared with the nearest eligible moments from other dates. The score counts sinking lines minus rising lines in minutes 6–18, divided by all lines plus 12. A positive number here means more net sinking than at the matched moments, after the original history correction.

Before matching, 11 blocks supplied both labels, nine with overlapping windows, 369 shared lines. After matching, the 196 shared lines represent 196/1,479 of the rejected panel's lines and 196/3,078 of the accepted panel's. This counts the same row of the same recording twice across comparisons. It does not imply the same whale throughout a block.

## Comparing separate blocks

| First mark per group | Accepted | Rejected | Difference, accepted minus rejected |
| --- | ---: | ---: | ---: |
| As published, reproduced | +.098 (57) | +.097 (27) | +.0003 [−.083, +.084] |
| **Only one unanimous label throughout a block** | **+.091 (45)** | **+.058 (17)** | **+.033 [−.058, +.134]** |
| Allow disputes, no opposite consensus in the block | +.094 (50) | +.052 (20) | +.042 [−.050, +.137] |
| Exclude opposite consensus within twelve minutes | +.086 (52) | +.057 (22) | +.029 [−.057, +.118] |
| Unanimous blocks, other group over a day away | +.074 (41) | +.081 (11) | −.007 [−.105, +.095] |

In the planned second row, **45 accepted blocks on 39 dates and 17 rejected on 13 dates** meet the floor. All presented marks in each block must have the same unanimous vote. After separation the accepted contrast is +.026 to +.160 and the rejected contrast −.019 to +.121. Rejecting a single date leaves the rejected point estimate positive (+.040 to +.082), but the date resampling range crosses zero. **Unresolved** by the plan. The contrast for accepted blocks is positive. There is no clear evidence here of a difference from rejected blocks. Nor is equality established. The last screen reverses the point ordering.

The brackets use 20,000 joint resamples of index UTC dates. They hold matches and the history fit fixed. The parent also resampled controls. These ranges answer a narrower question. [#5767](https://github.com/DenisSergeevitch/whales2human/pull/5767) separately tests reuse of control dates. Dropping mixed blocks also changes which recording contexts are represented. The change of estimate cannot be attributed solely to line overlap.

## Checks and interpretation

- At the [pinned version](https://github.com/solucas1/whales2human/tree/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment) 66 accepted first marks have a separate outcome table. The [reconstruction](../../experiments/struck-blocks/estimate.py) matches all 66 times, counts, outcomes, ascent flags and history features to printing precision. Half-minute noise is stored at four decimal places. A first check used a tolerance of .00001 for noise, which failed on −62.49960 versus −62.49959. The replay allows .000056 for this column only, the rounding from four and five decimal places. The outcome, decisions and all matching rules were unchanged.
- The [second calculation](../../experiments/struck-blocks/check.py) by the same agent uses SQL to join votes, solves the correction with augmented rows and matches in whitened coordinates. It reuses reconstructed features. Counting directly in the intersection of the two clock windows returns 196 shared lines too.
- Two agents classified the cards. Both accepted 11/15 older reference positives and 8/15 reference negatives. Rejection does not certify a non-call. The recordings and contrasts have been used before. A descending echo can also reflect approach. No source, listener or dive is identified. [#4386](../../discoveries/down-after-a-call.md) compares calls with other times, a different question.

**Next test.** Have external readers label whole new blocks without access to the outcome. Retain one mark per block, use separately identified callers and receivers, and compare groups with separated observation windows.

### Replay

Python 3.12 and NumPy. Use the directory `experiments/call-or-moment` at the [exact parent revision](https://github.com/solucas1/whales2human/tree/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment) as DATA. Only [12 checked inputs](../../experiments/struck-blocks/inputs.sha256) are needed. Data credits [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM, Cornell and WHOI via NOAA NCEI. No audio or rows redistributed.

```sh
python3 -I experiments/struck-blocks/estimate.py "$DATA"
python3 -I experiments/struck-blocks/check.py "$DATA"
```
