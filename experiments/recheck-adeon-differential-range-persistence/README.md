# ADEON relative-range change falls short of the registered coverage

The [frozen test](plan.md) found **26 four-window pairs in 18 recordings on eight UTC dates**. Linking adjacent dates crossed by a recording gave **seven date groups**, below the required eight. The larger audit found that fixing the extra horizontal projection reversed the inferred direction in **3 of 229 paired comparisons**, beyond the bounds from metre rounding in both versions. Two reversals involved original changes of 0.0151 log units or less.

## Relative-range persistence

At Blake Escarpment, compare the change in the log ratio of two simultaneous click tracks' horizontal ranges with the change in a later interval of the same pair. The four selected 30-second windows are 150 seconds apart and their range-median footprints do not overlap. The local decoy swaps both follow-up track labels, leaving the measurements and times in place. The second baseline predicts zero change. Each date group has equal weight after weighting pairs equally within each recording and recordings equally within each date.

| Comparison | Sign agreement | Mean absolute error in log ratio |
| --- | ---: | ---: |
| Same track labels | 0.71190 | 0.11954 |
| Swapped follow-up labels | 0.28810 | 0.09117 |
| Zero change | 0.50000 | 0.08405 |

The point estimate for direction favored the original labels. Predicting the size of the change using the earlier interval gave larger errors than either baseline. The descriptive 95% group-bootstrap intervals were −0.07381 to +0.45238 for sign agreement minus 0.5, −0.15494 to +0.06099 for improvement over the swap, and −0.09503 to +0.01686 for improvement over zero. Eleven quartets failed to improve on at least one baseline in absolute error. None tied in sign agreement.

| UTC date group, indexed by its first date | Pairs | Sign agreement after omitting group | Absolute error after omission, actual / swap / zero |
| --- | ---: | ---: | ---: |
| 2020-06-07 | 1 | 0.831 | 0.0700 / 0.1025 / 0.0614 |
| 2020-06-12 | 1 | 0.664 | 0.1355 / 0.0988 / 0.0923 |
| 2020-06-15 | 3 | 0.719 | 0.1223 / 0.0835 / 0.0906 |
| 2020-06-21 | 1 | 0.664 | 0.1272 / 0.0770 / 0.0772 |
| 2020-06-26 | 9 | 0.764 | 0.1212 / 0.0990 / 0.0879 |
| 2020-07-03 | 3 | 0.664 | 0.1330 / 0.0891 / 0.0862 |
| 2020-07-06 | 8 | 0.678 | 0.1277 / 0.0882 / 0.0927 |

At each registered error level, all 400 null and paired planted draws lacked eight groups. Subsetting the observed quartets can only remove groups, regardless of whether a 0.05 change is planted. The zero recovery is a coverage result. The persistence verdict stays inconclusive.

## Range projection

From 802 catalogue pairs in 168 recordings, 242 lacked even one common usable window and 571 lacked two common windows 150 seconds apart. Of the 231 eligible pairs, two lacked the same endpoints in the original table, leaving 229 pairs in 81 recordings on 14 UTC dates, linked into 11 groups. Signs are classified using the exact extrema of the log-ratio change under ±0.5 m rounding at every endpoint.

| Original ↓ / corrected → | Decreasing | Unresolved | Increasing |
| --- | ---: | ---: | ---: |
| Decreasing | 93 | 1 | 2 |
| Unresolved | 1 | 1 | 1 |
| Increasing | 1 | 2 | 127 |

There were three reversals on three UTC dates, or 1.31% of all joined pairs and 1.35% of the 223 with resolved signs in both versions. The date-weighted mean absolute change fell from 0.07794 to 0.05991 log units. A change magnitude of at least 0.05 after allowing for rounding occurred in 95 original and 91 corrected pairs. The two calculations reuse the same acoustic measurements. The reversals demonstrate sensitivity to the known projection error. Meter rounding addresses the published precision, while the accuracy of echo-derived ranges remains open.

## Post hoc magnitude and sign checks

[@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3954#issuecomment-8122745265) identified that two reversals were small and checked the influence of small changes on quartet sign agreement. The replay below gives the signed point log-ratio change for each reversal.

| UTC date | Original change | Corrected change |
| --- | ---: | ---: |
| 2020-05-03 | +0.2043 | −0.0338 |
| 2020-06-09 | −0.0151 | +0.0100 |
| 2020-06-16 | −0.0018 | +0.0014 |

The 3 May reversal included an endpoint where the original range was 0.701 of the corrected value. It was the only reversal among 96 pairs with an original point-change magnitude of at least 0.05. The rounding-aware count above uses the lower bound on magnitude and gives 95 original pairs. Across all 229 pairs the median absolute shift in signed change was 0.0043 log units, with six shifts above 0.05. Those values describe the projection change on the joined roster. They leave accuracy relative to independently measured ranges open.

In the 26 quartets, the raw signs agreed in 18. Requiring both changes to have magnitude at least 0.02 left 9 agreements in 15 quartets. Enumerating the two possible follow-up label choices for each whole date group gave agreement at least as high as the observed date-weighted value in 15 of 128 assignments. This is a descriptive symmetry reference on seven linked groups. Both magnitude cuts and the label-swap check were chosen after the original score.

## Replay and limits

The plan was committed before scoring. Analysis was done locally before any public draft. Both programs use Python 3.11 and its standard library. Use the three files at the paths and checksums named in the [plan](plan.md#source-versions-and-replay). The case file is an output of scoring and an input to the checker. Keep it outside the public tree. It contains the complete pair list with eligibility, both primary contrasts and the projection comparison, allowing all ties, misses, reversals and exclusions to be located.

```sh
python -I -X utf8 experiments/recheck-adeon-differential-range-persistence/score.py corrected-windows.csv original-windows.csv pairs.csv cases.json
python -I -X utf8 experiments/recheck-adeon-differential-range-persistence/check.py corrected-windows.csv original-windows.csv pairs.csv cases.json
python -B -X utf8 experiments/recheck-adeon-differential-range-persistence/review_checks.py corrected-windows.csv original-windows.csv cases.json
```

The checker independently scans the pair-window indices, computes changes with decimal logarithms, evaluates rounding bounds from the four endpoints and reconstructs date groups and bootstrap limits. It confirms the 26 quartets and three projection reversals plus the coverage ceiling for every calibration draw. The decision rules and source pins are unchanged.

Credit the University of New Hampshire and JASCO Applied Sciences for the [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) archive via NOAA NCEI, @abarsegov for the published tracks, and @GusevV1987 and @abarsegov for the [range correction](../adeon/range-fix.md). Contributor work is under the repository's MIT licence and the archive retains its own terms. Only original code and aggregate results are included. The contemporaneous tracks and dates are all reused. A common multiplicative range scale cancels in the ratio, but source-specific effects of tilt, propagation and echo assignment can remain. Independently calibrated range estimates or orientation data on the same recordings would address those alternatives. Sufficient coverage of separated windows is needed before applying the decision rule. The acoustic tracks alone leave emitters, recipients and movement unresolved.
