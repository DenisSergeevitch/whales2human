# Choosing one crop per earlier call leaves the full finder ahead by exactly 27 and 17 in the two rounds

T-5955 · [#5955](https://github.com/DenisSergeevitch/whales2human/pull/5955) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/e5c821499151f2ad6127d91710196f1a0d240570/experiments/crop-choice/plan.md) · [Analysis](../../experiments/crop-choice/analysis.py) · [Output](../../experiments/crop-choice/result.txt) · Related [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722), [#5791](https://github.com/DenisSergeevitch/whales2human/pull/5791)

## Can choosing different crops of each earlier call erase the full finder’s advantage over clicks alone?

**The paired gain never changes across crops of 38 repeated calls in round one or 57 in round two. The full finder gains 27 of 305 and 17 of 290 against clicks alone.**

[#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722) · [#5791](https://github.com/DenisSergeevitch/whales2human/pull/5791)

The [catalogue replay](../../experiments/coda-catalogue/finder-test/README.md) counts each known call once by weighting all its pieces equally. A reviewer might instead keep a single view. We allowed the least favorable choice for every call, keeping both methods on that same view. This uses the published earlier calls only. All hidden trials are out.

| Round | Hunting controls | Budget above cutoff | Real trials → calls | Worst, average, best gain | Gulf / Pacific gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 118 pieces | 65 | 356 → 305 | 27, 27, 27 | 20 / 7 |
| 2 | 119 pieces | 66 | 354 → 290 | 17, 17, 17 | 15 / 2 |

The thresholds for full versus first were 2.54145 versus 2.47129 and 2.52622 versus 2.92296, using strict exceedance at the ten-per-hour budget. Neither round had a tie spanning a cutoff. Under these thresholds even the strongest adverse single substitution changes the paired gain by zero. Individual scores can vary while a paired gain stays fixed.

With thresholds held fixed, gains after dropping one real date range from 23 to 31 over 62 dates and 13 to 23 over 60. Dropping 26 June 2024 increases both gains. Dates can therefore work against the overall comparison even though crop choice cannot overturn it. The [separate calibration transfer failure](https://github.com/DenisSergeevitch/whales2human/pull/5791) remains relevant.

## Scope and next test

The calibration still counts overlapping hunting exposure, and earlier calls are a selected reference. The two rounds share recordings and calls. Use distinct full recordings for calibration and intentionally vary the crop around independently verified calls on new dates.

These are exploratory checks on reused tables. All dates are spent, and repeated recordings and annotations can share the same animals. Nothing here establishes caller identity, a listener response, or a biological replication. No change to the progress bar.

## Reproduce the counts

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) (NOAA PIFSC via NCEI) via @Tenischev #5722, known real calls and hunting controls in the two finder rounds. No planted rhythms scored. The source ledger gives credits, archive links and terms. Only derived summaries are used. No audio or underlying tables are redistributed.

From the repository root, run the following with Python 3.11 or later, standard library only.

```sh
python3 -I experiments/crop-choice/analysis.py | diff -u experiments/crop-choice/result.txt -
```

Expect no differences. The [plan](../../experiments/crop-choice/plan.md) pins inputs and rules. The [program](../../experiments/crop-choice/analysis.py) checks file digests before counting. Forced wins minus possible losses reproduces each lower bound. Omitting any real recording date leaves at least 23 and 13 extra detections. See the [complete output](../../experiments/crop-choice/result.txt).
