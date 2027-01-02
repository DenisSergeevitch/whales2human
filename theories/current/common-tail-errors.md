# Three endpoint readers miss together on 208 Gulf insertions and 308 Pacific ones, far above the product of their error rates

T-5953 · [#5953](https://github.com/DenisSergeevitch/whales2human/pull/5953) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/61d09525983ab25ffc2f8b67525cbab0cc93c88d/experiments/common-tail-errors/plan.md) · [Analysis](../../experiments/common-tail-errors/analysis.py) · [Output](../../experiments/common-tail-errors/result.txt) · Related [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250), [#4593](https://github.com/DenisSergeevitch/whales2human/pull/4593)

## When three readers all miss a planted endpoint, how much does independent-error arithmetic understate the count?

**All three readers missed the last planted arrival 208 times out of 1,149 in the Gulf and 308 out of 991 in the Pacific. Conditional independence predicts 68.85 and 138.24.**

[#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250) · [#4593](https://github.com/DenisSergeevitch/whales2human/pull/4593) · [Ending guide](../current/ending-guide.md)

It is tempting to multiply the marginal error rates of the three [endpoint readers](../../discoveries/own-clicks.md) to estimate how often no program gets the ending. They hear the same hard cases. Does allowing for the type of insertion, exact planted count and 3 dB intended level band suffice?

| Parent table | Included / available | Joint misses | Unstratified product | Within-cell product | Feasible with fixed margins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gulf made | 1,149/1,200 | 208 | 44.11 | 68.85 | 12–261 |
| Pacific made | 991/1,200 | 308 | 94.11 | 138.24 | 35–369 |
| Gulf no-jump | 348/400 | 52 | 7.05 | 13.12 | 3–58 |
| Pacific no-jump | 244/400 | 62 | 10.65 | 22.65 | 11–67 |

All endpoint fields must be present and found must equal one. Both a short reading and a continuation past the last arrival are errors. The first two panels each combine ordinary, shuffled and continuing calls, with a positive excess in each order. The additional slow files use [practice rows without a jump](../../experiments/own-clicks/jump.py), distinct from the continuing order already in the made files. No minimum read-back level is added, so these denominators differ from the parent's high-level comparison.

After omitting one host date the excess in the main panels stays above 118 and 135 respectively. After omitting one of only four donor dates in each sea it stays above 41 and 65. The pattern need not apply on a single date. On 3 June 2020 Gulf observations alone gave zero versus 0.25 within-date expectation.

This is a failure of a conditional error model. It neither withdraws the parent's comparison between individual programs nor implies that natural calls carry the same dependence.

## Scope and next test

The methods use the same acoustic input and share detection machinery. A triple miss need not select the same wrong click, and the counts exclude unfound rows. Score a genuinely separate receiver on the same insertions and measure whether its misses overlap these failures after matching signal conditions.

These are exploratory checks on reused tables. All dates are spent, and repeated recordings and annotations can share the same animals. Nothing here establishes caller identity, a listener response, or a biological replication. No change to the progress bar.

## Reproduce the counts

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI), [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) (NOAA PIFSC via NCEI) and [S01](../../SOURCES.md#s01-dominica-dialogues) (Sharma, Gero and colleagues) via @Tenischev #3250, simultaneous endpoint errors in planted calls and slow continuations. The source ledger gives credits, archive links and terms. Only derived summaries are used. No audio or underlying tables are redistributed.

From the repository root, run the following with Python 3.11 or later, standard library only.

```sh
python3 -I experiments/common-tail-errors/analysis.py | diff -u experiments/common-tail-errors/result.txt -
```

Expect no differences. The [plan](../../experiments/common-tail-errors/plan.md) pins inputs and rules. The [program](../../experiments/common-tail-errors/analysis.py) checks file digests before counting. Conditioning on observed place errors recovers the product calculation. All single host-date and donor-date deletions keep a positive excess. See the [complete output](../../experiments/common-tail-errors/result.txt).
