# At click two the opening gap cuts interval loss 5.28% in the Gulf but raises it 2.39% at the Pacific Islands

T-5935 · [#5935](https://github.com/DenisSergeevitch/whales2human/pull/5935) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/5d961927a964549cede54478d6c2714221fb71f6/experiments/remaining-band/plan.md) · [Analysis](../../experiments/remaining-band/analysis.py) · [Output](../../experiments/remaining-band/result.txt) · Related [#5076](https://github.com/DenisSergeevitch/whales2human/pull/5076), [#5491](https://github.com/DenisSergeevitch/whales2human/pull/5491), [#5918](https://github.com/DenisSergeevitch/whales2human/pull/5918), [#5808](https://github.com/DenisSergeevitch/whales2human/pull/5808), [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722)

**On 1,038 later Gulf codas the mean interval score falls from 0.7966 to 0.7545 s. On 711 Pacific codas it rises from 1.1643 to 1.1921 s. The joint prediction fails.**

The opening interval is associated with remaining duration in [#5076](../current/first-gap-duration-predictability.md) and #5808. Does that justify narrower windows for the ending? This complements #5918’s distribution comparison. A miss by 0.1 seconds costs the same here as an extra second of window width. See the [ending guide](../current/ending-guide.md) for the selection problem.

| Sea and rule | Mean width, s | Early / late misses | Covered |
| --- | ---: | ---: | ---: |
| Gulf, one interval | .4697 | 93 / 148 | 76.78% |
| Gulf, by first gap | .4629 | 100 / 157 | 75.24% |
| Pacific, one interval | .7359 | 94 / 93 | 73.70% |
| Pacific, by first gap | .7042 | 100 / 118 | 69.34% |

The conditioned rule narrows the mean window and misses more often in both places. Only in the Gulf does the magnitude of the misses fall enough to improve the score. Even there coverage just clears the planned 75% floor. In the Gulf the fastest opening bin actually has a wider interval than the unconditional rule, .6470 against .4697 seconds.

Excluding 1,618 Gulf and 1,485 Pacific likely calls leaves training on 2,343 and 1,936 earlier clear calls. The cut falls at 15 August 2019 and 3 June 2023, respectively. We used 50 and 34 training blocks, then 25 and 17 later blocks. All five opening bins have more than 380 donors per sea. Each estimate uses the 10th and 90th training percentiles, with no later length supplied.

## Scope and check

An equivalent sum of quantile losses verifies every score. Single test-block omissions keep the Gulf gain at 2.94–6.61% and the Pacific loss at 1.11–3.01%. Eligibility uses finished, clear annotations. The lower endpoint of the length range already excludes immediate stops. Recording campaigns and candidate selection may change between periods.

**Next test.** Freeze the intervals and test all independently identified starts with at least two clicks on new deployments, counting immediate stops too.

## Replay

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) (NOAA Pacific Islands Fisheries Science Center) via NOAA NCEI and @Tenischev’s [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722) catalogue. Compared opening-conditioned prediction intervals with an unconditional interval on later recording blocks. Related work [#5076](https://github.com/DenisSergeevitch/whales2human/pull/5076) · [#5491](https://github.com/DenisSergeevitch/whales2human/pull/5491) · [#5918](https://github.com/DenisSergeevitch/whales2human/pull/5918) · [#5808](https://github.com/DenisSergeevitch/whales2human/pull/5808) · [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722).

Run `python3 -I experiments/remaining-band/analysis.py` from the repository root (Python 3.11+). Compare with [the checked output](../../experiments/remaining-band/result.txt) and [the plan](../../experiments/remaining-band/plan.md). The script verifies the catalogue checksums and prints all group counts. Each block joins consecutive recording and UTC dates across recorders within one sea. Omissions measure influence on these reused tables. They give no sampling interval over whales. Neither caller identity, reception nor a behavioral response was measured.
