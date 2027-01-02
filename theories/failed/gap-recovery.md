# A rising run-up gives 107 advance wins against 44 losses in the Pacific but ties 27 to 27 in the Gulf

T-5969 · [#5969](https://github.com/DenisSergeevitch/whales2human/pull/5969) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/abf38516c763a13eacaf726d448b9dbffba5cf54/experiments/gap-recovery/plan.md) · [Analysis](../../experiments/gap-recovery/analysis.py) · [Output](../../experiments/gap-recovery/result.txt) · Related [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250), [#5518](https://github.com/DenisSergeevitch/whales2human/pull/5518)

## At nominal live alerts, does a steady run-up distinguish advance hits from warnings that are already too late?

**Matching first-reader alerts by encounter, trigger position and gap band gives 63 extra advance hits in 315 Pacific pairs and zero in 136 Gulf pairs.**

[#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250) · [#5518](https://github.com/DenisSergeevitch/whales2human/pull/5518) · [Ending guide](../current/ending-guide.md)

[Earlier work](../failed/late-warning.md) found that an alert can be right only because the last click has already arrived. Among nominally timely first-reader alerts, we asked whether four strictly rising gaps just before the trigger distinguish alerts leaving one or two clicks from both extreme outcomes.

The Gulf supplied 918 alerts with known outcomes, after 2,536 rows failed the alert conditions and ten lacked the remaining count. Raw advance rates were 138/525 rising against 95/393 otherwise. In the Pacific the corresponding values were 260/665 against 60/248, excluding 1,134 and six. We then required both histories at the same encounter, exact trigger click number and 20 ms band of printed trigger length.

| Matched panel | Gulf | Pacific |
| --- | ---: | ---: |
| Rising and comparison alerts | 84 and 79 | 212 and 105 |
| Cells / encounters | 53 / 12 | 78 / 12 |
| Pairs with an advance hit, rising vs comparison | 42 vs 42 | 163 vs 100 |
| Difference on final / advance / premature | +32 / 0 / −32 | −10 / +63 / −53 |
| Equal encounter gain | −3.99 points | +16.08 points |

In the Gulf, 32 fewer premature outcomes come with exactly 32 more final clicks. Encounter 77 supplies 78 of 136 pairs and seven extra advance hits, offset by a seven-hit shortfall in encounter 53. The Pacific gain survives individual encounter deletion but encounter 179 goes the other way on one pair. The requirement of positive gains in both seas therefore fails. This analysis concerns only the given warning stream and its reconstructed tail counts.

## Scope and next test

The target comes from a later reading of the same sound. Several pairs reuse each alert, and the nominal timestamp need not be its real emission time. Freeze actual alert timestamps and compare histories on independent paths at matched positions in fresh Gulf and Pacific encounters.

These are exploratory checks on reused tables. All dates are spent, and repeated recordings and annotations can share the same animals. Nothing here establishes caller identity, a listener response, or a biological replication. No change to the progress bar.

## Reproduce the counts

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) (NOAA PIFSC via NCEI) via @Tenischev #3250, matched prefix slopes among nominal live warnings in live-1 to live-3. The source ledger gives credits, archive links and terms. Only derived summaries are used. No audio or underlying tables are redistributed.

From the repository root, run the following with Python 3.11 or later, standard library only.

```sh
python3 -I experiments/gap-recovery/analysis.py | diff -u experiments/gap-recovery/result.txt -
```

Expect no differences. The [plan](../../experiments/gap-recovery/plan.md) pins inputs and rules. The [program](../../experiments/gap-recovery/analysis.py) checks file digests before counting. Outcome-count products reproduce the paired differences. Encounter omissions leave +17.58 to +25.74 points in the Pacific but −12.07 to +5.98 in the Gulf. See the [complete output](../../experiments/gap-recovery/result.txt).
