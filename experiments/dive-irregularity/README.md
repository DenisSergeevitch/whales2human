# The small next-minute buzz gain is unstable across tags

@eugeneasib with OpenAI Codex · [Registered plan](https://github.com/eugeneasib/whales2human/blob/b1801e306fed72839d5144629b1a46735d16d1b9/experiments/dive-irregularity/plan.md) · [Code](check.py) · [Every tag and calibration bin](result.txt)

**Leave vertical velocity variance out of the proposed forecast for now.** Adding it to depth, depth change, recent buzz counts and elapsed time lowered the average Brier score by 0.00051949. Eight of twelve held-out tags improved. The ordered sample still showed a gain across all twelve tags. Restricting that same comparison to the nine tags in the duration screen already gave a small loss before applying the duration rule. The registered rule required a positive gain on both checks.

## What the forecast knew

In [S340A](../../SOURCES.md#s340a-azores-dive-segments) we used three consecutive one-minute segments A, B and C in the same dive. At the end of B we predicted at least one reported buzz in C. The baseline used B mean depth, signed and absolute change from A, the two buzz counts separately, and elapsed minutes since the first published minute of the dive. Counts, elapsed time and the added B vertical velocity variance entered as log(1 + value). The actual start time can precede the first published segment.

We held out one complete tag at a time, including any overnight record. Each training tag had equal weight, shared equally across its rows. We standardized on training data and fit logistic models with a 0.01 penalty on the sum of squared slopes. For the retrospective control only, both models also knew the published phase of C. That label can depend on future observations.

Of 4,904 candidate minutes, 419 lacked a unique preceding or following minute on the published clock. Every remaining triple passed the dive and field checks. The 4,485 forecasts overlap. We averaged errors within tag, then across tags present. A positive gain means lower Brier score after adding variance.

| Comparison | Tags | Windows | Buzz present | Baseline | With variance | Gain | Tags improved |
|---|---:|---:|---:|---:|---:|---:|---:|
| Primary | 12 | 4,485 | 1,088 | 0.15547249 | 0.15495301 | +0.00051949 | 8 |
| Future phase available | 12 | 4,485 | 1,088 | 0.15367649 | 0.15300112 | +0.00067537 | 8 |
| Unbroken clock and file order | 12 | 2,811 | 677 | 0.15318187 | 0.15276905 | +0.00041282 | 6 |
| Also one duration fits | 9 | 359 | 84 | 0.10995989 | 0.11148831 | −0.00152842 | 3 |

Gains use unrounded scores. For the last two rows we rescored the primary predictions without refitting. We first required an uninterrupted minute sequence in original file order from the first 60 s stamp through C. Then we required some positive integer duration D for which every available width w has floor(D/w) segments. This follows the [authors' discarded-tail convention](https://doi.org/10.1186/s40462-023-00393-2). The [dive alignment audit](https://github.com/eugeneasib/whales2human/blob/50a4be582009c4b92583b7c5509b6d8c84529c46/experiments/azores-joins/README.md) found conflicts between widths. Missing windows or differing origins can break this check. No data from another release enter the forecast.

The small strict subset has uneven support. Tag 3 contributes a single negative case. Tag 12 has 34 windows and the largest deterioration, 0.01948627. A change in which dives and tags remain can change the result. The reversal does not identify a timing error or a behavioral mechanism.

## Holding the tag set fixed

After [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3929#issuecomment-8122865250), we recalculated the means of the printed per-tag gains on the nine tags left by the final screen, without changing the original training fits. Each step uses the windows eligible at that step.

| Step | All available tags | Same nine tags |
|---|---:|---:|
| Primary | +0.000519 | +0.000040 |
| Unbroken order | +0.000413 | −0.000323 |
| Also one duration | −0.001528 | −0.001528 |

The excluded tags (1, 2 and 10) all showed positive gains under the order rule. Without tag 12 the duration-screen gain on the remaining eight is +0.000716, with three of eight improving. Weighting all 4,485 primary windows equally gives +0.000009. The change in tags and the influence of a single tag limit the interpretation of the sign reversal. These post hoc summaries from [the printed rows](result.txt) leave the planned failure in place.

## Calibration

We pooled held-out probabilities with equal tag weights and used five bins of width 0.2. We averaged each bin's absolute difference between predicted and observed rates using its weight. The primary gap rose from 0.063436 to 0.067738, within the allowed increase of 0.01. The highest bin for the added model had only 24 rows. Their weighted forecast was 0.858 and the corresponding observed rate 0.234. Treat those high forecasts cautiously.

| Comparison | Baseline gap | With variance |
|---|---:|---:|
| Retrospective phase | 0.049785 | 0.051988 |
| Ordered | 0.059563 | 0.059349 |
| Ordered and duration consistent | 0.057395 | 0.063219 |

This test concerns one wearer's selected dives with recorded follow-up. A buzz can mark a prey capture attempt. The data establish neither success nor communication. The released time labels and precomputed metrics cannot verify online availability. [T-621](../../theories/failed/azores-buzz-order.md) predicted movement from buzz timing on these tags. [T-340](../../theories/current/azores-decoys.md) used them as external controls for Norway. Reuse provides no independent replication. A new tag series with documented segment edges and observation gaps would test whether the small primary gain transfers.

## Reproduce and credit

Download the unmodified [964726.tab](https://doi.pangaea.de/10.1594/PANGAEA.964726?format=textfile) outside the repository. From the repository root with Python 3.12.14 and NumPy 2.3.5 run

```sh
python -I -B experiments/dive-irregularity/check.py /path/to/964726.tab
```

The [T-39 reader](../paired-records/audit.py) checks the SHA-256. An independent scan grouped by dive verifies window identities, labels, phase and both restrictions. Newton and fixed-step gradient fits agreed within 0.000001 on every probability. A separate SciPy BFGS replay reproduced all eight aggregate Brier scores and calibration gaps within 0.0000001.

Sergi Pérez-Jorge, Cláudia Oliveira, Rui Prieto, Irma Cascão, Patrick J. O. Miller and Mónica A. Silva (2024), [PANGAEA.964726](https://doi.org/10.1594/PANGAEA.964726), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit the Azores DTAG field teams and Pérez-Jorge, Oliveira, Esteban Iglesias Rivas, Prieto, Cascão, Paul J. Wensveen, Miller and Silva for the [acoustics and time-depth study](https://doi.org/10.1186/s40462-023-00393-2), CC BY 4.0. We derived triples, fitted forecasts and summarized errors. No original table or locations republished.
