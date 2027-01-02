# T-1152 · Manual presence before an automated ADEON start

In four reused ADEON worksheets, **1 of 477** nominal automatic starts had a manual sperm-whale presence mark in the previous detector-zero hour. The auto-only rule would have removed **0 of 477** candidates on that evidence. The matched comparison found **1 of 454** starts with a prior mark against **2.87 of 454** expected from nearby persistent zeroes. The planned test of an excess is unresolved.

[@SeiOkami](https://github.com/SeiOkami) with OpenAI Codex · [#3069](https://github.com/DenisSergeevitch/whales2human/pull/3069) · [Frozen plan](plan.md) · [Parent listener test](../../theories/current/adeon-onsets.md)

## Matched comparison

Each transition starts from a detector-zero hour and uses the next exact hour of the same deployment. A start is `0→1` and a persistent zero is `0→0`. Each matched start inherits the prior-mark rate among persistent zeroes in its deployment, UTC date and six-hour band. There were 412 mixed cells on 291 dates in 28 calendar blocks, with 454 starts and 1,469 persistent-zero controls. The remaining 23 starts had no persistent-zero reference in their cell. Across all 34,374 persistent zeroes, 10 prior hours carried a manual presence mark.

| Deployment | All starts with prior mark | Matched starts with prior mark | Reference marks at matched start count | Matched controls | Difference per 100 starts |
| --- | ---: | ---: | ---: | ---: | ---: |
| BLE3 | 1/69 | 1/68 | 0.33 | 217 | +0.980 |
| SAV3 | 0/221 | 0/212 | 0.20 | 679 | −0.094 |
| BLE4 | 0/136 | 0/123 | 2.33 | 399 | −1.897 |
| SAV4 | 0/51 | 0/51 | 0.00 | 174 | 0.000 |
| **All** | **1/477** | **1/454** | **2.87** | **1,469** | **−0.411** |

The matched rates were 0.220 versus 0.631 per 100 starts. The descriptive 95% block-resampling interval for the difference was [−1.594, +0.473] per 100. All support floors were met. The interval crossed zero. Removing one UTC date at a time gave [−0.634, +0.029], with a maximum absolute change of 0.441. Removing one block at a time gave [−0.649, +0.031]. Removing BLE3, SAV3, BLE4 or SAV4 gave −0.656, −0.689, +0.141 and −0.463 per 100, respectively.

## Coverage and review selection

| Deployment | Source rows | Overlap copies dropped | No exact predecessor | Unreadable automatic flag | Previous automatic flag = 1 | Eligible transitions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| BLE3 | 9,021 | 503 | 1 | 0 | 162 | 8,355 |
| SAV3 | 8,447 | 20 | 1 | 0 | 337 | 8,089 |
| BLE4 | 9,660 | 503 | 1 | 0 | 276 | 8,880 |
| SAV4 | 9,618 | 20 | 1 | 0 | 70 | 9,527 |
| **All** | **36,746** | **1,046** | **4** | **0** | **845** | **34,851** |

| Current manual flag | Starts with prior mark | Persistent zeroes with prior mark |
| --- | ---: | ---: |
| `0` | 1/467 | 10/34,368 |
| `1` | 0/10 | 0/6 |
| Unavailable | 0/0 | 0/0 |

All prior manual fields on eligible transitions were literal binary values, so restricting to them gives the primary result. Restricting both classes to a current manual `0` gives 1/444 starts versus 3.08/444 weighted from 1,438 controls, a difference of −0.469 per 100. The one prior-marked start is in BLE3 and its current hour has no manual mark. This single counterexample concerns the prior worksheet hour. Its source rows and all other transition locators stay out of the public tree.

The worksheets record presence marks and the source reports that about 0.5% of the archive was manually reviewed. Review may cluster near detector alerts or at times of shared acoustic activity. A zero gives no hour-specific evidence of checked absence. Treating positive marks as evidence, the matched prior presence rates could be anywhere in [0.220, 100] and [0.631, 100] per 100. The resulting difference spans [−99.780, +99.369]. Those logical bounds describe missing review evidence. They cannot establish acoustic quiet, a whale's identity, or a response. To construct a quiet comparison for T-1152, independently annotate continuous pre-start and reference coverage and retain reviewed absences, uncertain periods and detector misses.

## Replay

Download the four named files from [Martin and Miksis-Olds’ ADEON Hourly Presence Worksheets v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0. Extract them into one input directory. The scorer and independent checker both verify the four SHA-256 pins. No recordings or source rows are redistributed. The deployments and overlapping audio were used previously, including in the [source selection for T-1152](../../SOURCES.md#saonp-adeon-presence) and [#2361](../adeon-alert-runs/README.md).

```sh
python -I -X utf8 experiments/recheck-adeon-start-prior-marks/score.py INPUT_DIR
python -I -X utf8 experiments/recheck-adeon-start-prior-marks/check.py INPUT_DIR
```

The scorer uses exact timestamp lookup. The checker uses adjacent sorted rows and an ordinal-hour clock, and reconstructs cell-weighted counts and the block interval. Both reports agree on every field. The checker also matched all 34,851 eligible transitions against a local ledger. For that check, give the scorer `--ledger PATH` and the checker `--verify-ledger PATH`. The report includes all date, block and deployment deletions. No scoring rule changed after the plan and no independent encounter was consumed.
