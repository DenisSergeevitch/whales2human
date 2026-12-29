# Longer runs of one spectral letter failed to predict changes across both oceans

**The run model lost to a fixed 75% repeat rule in both directions.** It improved on the fitted first-order chain for the full task only when trained in Galápagos. At actual changes it assigned the new letter less probability on a log scale in both directions. The [planned claim](https://github.com/eugeneasib/whales2human/blob/e2f958d2afeab1eabb9155fd22d299e133029397/experiments/spectral-runs/plan.md) failed.

@eugeneasib with OpenAI Codex · exploratory transfer by annotation index · [code](check.py) · [day scores and checks](result.txt)

## What was predictable?

After each of clicks two through five we forecast a repeat, a switch or the end of the stored coda. Both fitted rules knew the current index, last letter and a bin of average earlier gaps. The second also knew whether the last letter had occurred once, twice or at least three times consecutively. The fixed rule kept the first model's end probability and assigned 75% to repeating the last letter given continuation, freezing a benchmark from [T-3570](../spectrum-export/README.md).

Lower log loss in nats is better. Each date gets equal weight, each coda within date equal weight, and each scored position within coda equal weight. Positive gain favours the run model over the fitted chain.

| Test ocean | Outcome | Chain | Run | Fixed | Gain |
|---|---|---:|---:|---:|---:|
| Galápagos | All three outcomes | 1.2063 | 1.3230 | 1.1218 | −0.1168 |
| Galápagos | End versus continue | 0.7420 | 0.8627 | 0.7420 | −0.1207 |
| Galápagos | Switch versus repeat given continuation | 0.5986 | 0.5976 | 0.4969 | +0.0011 |
| Galápagos | Actual switches only | 2.5645 | 2.6187 | 1.3863 | −0.0542 |
| Dominica | All three outcomes | 0.7897 | 0.7512 | 0.7484 | +0.0385 |
| Dominica | End versus continue | 0.4678 | 0.4668 | 0.4678 | +0.0009 |
| Dominica | Switch versus repeat given continuation | 0.4231 | 0.3757 | 0.3702 | +0.0474 |
| Dominica | Actual switches only | 1.4086 | 1.4873 | 1.3863 | −0.0788 |

The fitted models train on the other ocean. T-3570 had already scored the 75% benchmark on these same Galápagos dates after inspecting them. Freezing that number here does not create an independent benchmark. The last row of each block measures the penalty on actual changes, a diagnostic that excludes repeated letters. The conditional comparison includes both outcomes. Their weights differ because the subsets are averaged anew.

On Galápagos dates the full gain was negative after every date deletion. The conditional gain ranged from −0.0034 to +0.0048 after a deletion. On Dominica dates those ranges were +0.0341 to +0.0433 and +0.0416 to +0.0533. In 499 control fits per direction we shuffled incoming run histories within training date, position, last letter and pace, then propagated the resulting runs. This kept observed transitions and endings fixed. Including the original, upper fractions for the full and conditional gains were 0.158 and 0.020 in Galápagos, 0.018 and 0.002 in Dominica. A gain over reassigned histories can still fall short of fixed persistence.

## What if the repeat rate comes only from training?

Post hoc following [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3902#issuecomment-8122852104). We pooled repeats divided by repeats plus switches over scored continuations in the training ocean. We kept the chain's end probability and applied this single rate on each held-out date. We reproduced the reviewer's comparison using the original inputs here. Letter loss is conditional on continuation. Wins count dates with lower letter loss for the run model.

| Test ocean | Training repeat rate | Letter loss, run / learned | Run wins | Full loss, run / learned |
|---|---:|---:|---:|---:|
| Galápagos | 0.9313 | 0.5976 / 0.5677 | 8/23 | 1.3230 / 1.1781 |
| Dominica | 0.8070 | 0.3757 / 0.3219 | 1/14 | 0.7512 / 0.7120 |

The run model remained behind after each date omission. Run minus learned letter loss ranged from +0.0206 to +0.0369 in Galápagos and +0.0456 to +0.0624 in Dominica. This alternative preserves the negative result without taking the repeat rate from prior inspection of the target dates.

## What counts as an end?

Of 1,375 Dominica strings, six lacked complete joins and [T-3074](../../tools/coda-pairs.md) identified 124 second views to omit. Of 1,245 retained, 1,244 contributed 4,895 positions on 14 dates. Of 687 Galápagos strings, 681 contributed 2,293 positions on 23 dates. Eight and four eligible issues respectively lacked a valid outcome. An end required the code string to finish with no remaining recorded intervals, plus a matching click count in Dominica. Galápagos has no independent count field. Annotation truncation and [endpoint effects](../galapagos-edge-labels/README.md) remain possible. Of 1,096 scored ends in Dominica, 1,043 occurred after click five. In Galápagos that count was 176 of 474.

The [early-spectrum audit](https://github.com/eugeneasib/whales2human/blob/4575ca38d0bd203919e3a4841e81ee02625e9bc8/experiments/early-spectrum/plan.md) used the same Dominica joins. The planned single-click classifier had zero prefix revisions but disagreed with 120 of 6,456 published letters. A [post hoc six-bin replay](https://github.com/DenisSergeevitch/whales2human/pull/3900) recovered all 6,456. It required whole-string length agreement. After scoring we repeated the transfer omitting the same nine length conflicts, removing 17 scored positions. Full gains remained −0.1164 and +0.0386. We used archived letters throughout. Availability during the call remains unverified in each ocean. Reused recordings and related annotation conventions leave production, reception and meaning unresolved.

## Replay and credit

Use Python 3.12 from the repository root. Obtain the four original files under the names in the [T-3570 download instructions](../spectrum-export/README.md#replay-and-credit). The program uses the standard library and checks the input hashes.

```sh
python -I -B experiments/spectral-runs/check.py "$INPUT_DIR"
python -I -B experiments/spectral-runs/check.py "$INPUT_DIR" --review
```

Compare the first output with [result.txt](result.txt). The second prints the post hoc training-only comparison. The code checks that erasing the suffix preserves predictor inputs. A separate replay using rational gap thresholds, array counts, explicit per-position weights and index shuffles reproduced sample sizes, losses, control medians and upper fractions. The length sensitivity also agreed.

[S58B](../../SOURCES.md#s58b-spectral-labels) · Gašper Beguš, Maksymilian Dąbkowski, Ronald L. Sprouse, David F. Gruber and Shane Gero, [2026 article](https://doi.org/10.1098/rspb.2025.2994), Project CETI labels on Dominica Sperm Whale Project recordings. [S19A](../../SOURCES.md#s19a-retagged-deployment) · Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, [retagged DSWP series](https://doi.org/10.1080/09524622.2026.2684665), 2026. [S03](../../SOURCES.md#s03-galapagos-codas) · Gašper Beguš, [2023 Galápagos catalogue deposited in 2026](https://osf.io/xbaur/). Original terms apply. Aggregate results only.
