# Two nominally timely alerts on one insertion require different W01 truth labels in 41 of 1,141 pairs

T-5954 · [#5954](https://github.com/DenisSergeevitch/whales2human/pull/5954) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/32b398d226f563967a93e10ef16e6f3a059bef82/experiments/trigger-drift/plan.md) · [Analysis](../../experiments/trigger-drift/analysis.py) · [Output](../../experiments/trigger-drift/result.txt) · Related [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250), [#4759](https://github.com/DenisSergeevitch/whales2human/pull/4759)

## How often do two timely alerts on one insertion actually have different truth labels?

**The Gulf second reader leads by eight hits against reconstructed rows but trails by 18 against the inserted clicks. The binary target itself differs in 26 Gulf and 15 Pacific pairs.**

[#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250) · [#4759](https://github.com/DenisSergeevitch/whales2human/pull/4759) · [Ending guide](../current/ending-guide.md)

[The two readers](../../experiments/own-clicks/details.md) can warn on the same insertion at different times. A single label for the whole insertion would force one reader to inherit the other's horizon. Even with both nominally on time, W01 can be right at one warning and wrong at the other.

| Paired triggers | Gulf | Pacific |
| --- | ---: | ---: |
| Both timely and sure, of 1,200 | 654 | 487 |
| First only / second only / neither | 77 / 131 / 338 | 16 / 152 / 545 |
| Different truth for at most two remaining | 26 | 15 |
| Different truth for one or two remaining | 39 | 22 |
| Right against reconstructed rows, first / second | 195 / 203 | 167 / 141 |
| Right against inserted clicks, first / second | 178 / 160 | 126 / 113 |
| Common count using either truth per pair | 156–182 | 112–127 |

All paired triggers had both remaining counts. For example, ordinary Gulf insertion 25 had two clicks left for the first reader and seven for the second. Shuffled Gulf insertion 69 had three and two. Dropping one host date at a time leaves 3.57–4.38% conflicts in the Gulf and 2.75–3.42% in the Pacific.

On the Gulf pairs, reconstructed endings add 17 apparent hits to the first reader and 43 to the second. Their 26-hit difference reverses the reader ordering. The continuing order contributes 17 of those 26 despite the readers each earning two true hits in that subset. On the Pacific pairs the scoring difference is −13, compounding a 13-hit deficit.

This is a paired audit of the nominal [live scoring rule](../../experiments/own-clicks/live_count.py), not a correction to the published marginal totals. The [seed deadline problem](../../experiments/w01-seed-deadline/README.md) remains separate.

## Scope and next test

The table records nominal trigger outcomes. It does not establish that alerts were available to a listener by those times. Log actual issue times and evaluate both algorithms against the same external click path at a common decision instant.

These are exploratory checks on reused tables. All dates are spent, and repeated recordings and annotations can share the same animals. Nothing here establishes caller identity, a listener response, or a biological replication. No change to the progress bar.

## Reproduce the counts

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI), [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) (NOAA PIFSC via NCEI) and [S01](../../SOURCES.md#s01-dominica-dialogues) (Sharma, Gero and colleagues) via @Tenischev #3250, reader-specific remaining click counts on the planted live tables. The source ledger gives credits, archive links and terms. Only derived summaries are used. No audio or underlying tables are redistributed.

From the repository root, run the following with Python 3.11 or later, standard library only.

```sh
python3 -I experiments/trigger-drift/analysis.py | diff -u experiments/trigger-drift/result.txt -
```

Expect no differences. The [plan](../../experiments/trigger-drift/plan.md) pins inputs and rules. The [program](../../experiments/trigger-drift/analysis.py) checks file digests before counting. The four-bit tables reproduce the signed decomposition. Every single-date omission retains target conflicts in both seas. See the [complete output](../../experiments/trigger-drift/result.txt).
