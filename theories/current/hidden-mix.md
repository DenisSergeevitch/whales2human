# Doubling the relative weight of hard tag sources leaves a Gulf W01 point estimate of at least 82.96%

T-5941 · [#5941](https://github.com/DenisSergeevitch/whales2human/pull/5941) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/1bcb58e427161caded3d5c19c03cb2daa60769d4/experiments/hidden-mix/plan.md) · [Analysis](../../experiments/hidden-mix/analysis.py) · [Output](../../experiments/hidden-mix/result.txt) · Related [#5015](https://github.com/DenisSergeevitch/whales2human/pull/5015), [#4390](https://github.com/DenisSergeevitch/whales2human/pull/4390), [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250)

## How much can the mix of tag sources change the lower estimate for W01 in the Gulf?

**Under the five tested changes, a twofold range in tag weights lowers the worst plug-in estimate from 83.82% to 82.96% overall and from 75.09% to 74.16% on long rows.**

[#5015](https://github.com/DenisSergeevitch/whales2human/pull/5015) · [#4390](https://github.com/DenisSergeevitch/whales2human/pull/4390) · [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250) · [Ending guide](../current/ending-guide.md)

[The parent sensitivity analysis](../current/after-the-end.md) allows five acoustic changes. Within each change, what if a group of tags is overrepresented among hard cases? We let every tag separately receive one to G times its original weight, multiplying both seen and lost counts. This changes the mixture of planted losses without rewriting any tag's detection rate.

| Gulf panel | Right / total | Post-end flags among right | G=1 | G=2 | G=4 | G=8 | Parent comparator |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 795/846 | 52 | 83.82% | 82.96% | 81.91% | 80.25% | 59% |
| Over 25 clicks | 171/193 | 16 | 75.09% | 74.16% | 72.72% | 70.26% | 48% |

Treat every post-end flag as a lost hunt and divide its count by the lowest achievable planted sensitivity. At every displayed G the weakest case is a 10 dB fade. At G=2, removing one tag leaves at least 82.42% overall and 72.85% on long rows. Removing one Gulf encounter instead leaves at least 82.36% and 70.39%.

To minimize a ratio, increase the weight of every tag below the minimizing rate, leaving the rest alone. Testing all prefixes of the sorted rates is exact. The first contact with the comparator requires G of about 128.82 overall (10 dB louder) and 68.39 on long rows (10 dB fainter). With no cap, zero sensitivities in small tag cells let both floors collapse. The factors describe leverage in this table alone.

These plug-in floors do not replace the parent's lower uncertainty limits of 67% and 52%. The long-row conclusion remains sensitive to sampling and missed changes outside the five scenarios.

## Scope and next test

These are conditional point calculations. They ignore calibration sampling error, unknown changes of voice and whales unlike the inserted library. Obtain tag-balanced held-out insertions with gradual level and voice changes and simultaneous source truth.

These are exploratory checks on reused tables. All dates are spent, and repeated recordings and annotations can share the same animals. Nothing here establishes caller identity, a listener response, or a biological replication. No change to the progress bar.

## Reproduce the counts

[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) (Marques and original tag teams) (licence unclear, aggregate counts only) and [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) via @maksim201242 #5015, reweighting of planted losses and recalculation of the real-row margin. The source ledger gives credits, archive links and terms. Only derived summaries are used. No audio or underlying tables are redistributed.

From the repository root, run the following with Python 3.11 or later, standard library only.

```sh
python3 -I experiments/hidden-mix/analysis.py | diff -u experiments/hidden-mix/result.txt -
```

Expect no differences. The [plan](../../experiments/hidden-mix/plan.md) pins inputs and rules. The [program](../../experiments/hidden-mix/analysis.py) checks file digests before counting. Residual minimization verified every finite weight bound and crossing independently. Single tag and encounter omissions retain both comparisons at twofold weights. See the [complete output](../../experiments/hidden-mix/result.txt).
