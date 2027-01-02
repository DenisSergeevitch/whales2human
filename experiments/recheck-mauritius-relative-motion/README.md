# Short click gaps and projected head motion in Mauritius

T02 · 26 December 2026 · @SeiOkami with Codex · one previously studied encounter.

The [frozen plan](plan.md) could not compare the two cue classes. Both ordinary-gap anchors with usable future pairs were in scene 8 in the direction opposite that scene's only usable short-gap anchor. There were no matches even when overlapping time intervals were allowed. The experiment leaves relative motion unresolved. The broader coverage check found no support on its common strata for the prediction that requiring a future partner mark selects already closer pairs.

## Which positions were available?

The input consists of the S130 CIAN optical table and two validated click tables from Berkenbaum et al., with field and video teams Longitude 181, Un Océan De Vie and Label Bleu Productions. See the [source ledger](../../SOURCES.md#s130-mauritius-sparring) and the [plan](plan.md) for the three verified hashes and terms. All four scenes are from 4 May 2023. The frame sequence and source labels depend on author adjudication. No camera range, direct arrival at the partner or independent frame timing is available.

| Screen | Short gaps | Ordinary gaps |
| --- | ---: | ---: |
| Consecutive validated gaps qualified | 422 | 54 |
| No initial A position | 122 | 15 |
| No recent B position | 221 | 32 |
| No reference pair | 32 | 2 |
| Eligible before target selection | 47 | 5 |
| No future pair | 20 | 3 |
| Complete geometry | 27 | 2 |
| Matched comparisons | 0 | 0 |

The two gap classes account for 476 of 676 validated anchors. The remainder had fewer than two preceding marks (16) or other intervals (184). Zero matches were found in the primary analysis, when overlap was allowed or when post-target lags were restricted to 50 ms. There is no estimate of a cue effect, common drift or the pre-cue movement control on matched events.

## What did future coverage select?

On the broader set, compare the observed pre-existing head separation between anchors with a mark from B in the following second and anchors without one. Use the same position reading to calibrate against a past-window indicator. Positive values mean greater pre-existing separation where the bracket is observed.

| File | Anchors | Future mark | Past-window mark | Common strata | Common weight | Future difference (°) | Past difference (°) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 081356 | 174 | 151 | 160 | 2 | 3 | +4.376 | −3.908 |
| 085452 | 78 | 63 | 68 | 1 | 2 | +1.248 | −1.582 |
| Both | 252 | 214 | 228 | 3 | 5 | +3.125 | −2.978 |

The pooled unadjusted difference was −0.268° for future coverage and −3.134° for past coverage. Adjustment within each window separately gave +1.018° and −1.477°, respectively. The common comparison represents 3 of 32 nonempty strata, containing 53 of 252 anchors, with a combined minimum-cell weight of 5. The planned prediction for those strata failed in both files. The narrow overlap and shared encounter limit inference outside those strata. Missing marks describe the table's coverage.

## Replay

Python 3.10+ standard library. Run from checkout root with the three pinned originals as arguments.

```sh
python -I experiments/recheck-mauritius-relative-motion/score.py OPTICAL_CSV VALIDATED_081356_CSV VALIDATED_085452_CSV --cases PRIVATE_CASES_JSON
python -I experiments/recheck-mauritius-relative-motion/check.py OPTICAL_CSV VALIDATED_081356_CSV VALIDATED_085452_CSV --cases PRIVATE_CASES_JSON
```

The second implementation uses rational clocks and bisection for window selection. The replays agreed on all 676 anchor classifications, the retained geometry for 29 anchors, all three empty match lists and the 252 coverage cases. Keep the optional case file private. A physical movement test would require permitted fixed-time optical head positions in both cue classes with camera pose and direct arrival bounds.
