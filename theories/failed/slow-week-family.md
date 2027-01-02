# Joint weekly sign changes match the strongest slow-click contrast in 47 of 128 cases

T-5959 · [#5959](https://github.com/DenisSergeevitch/whales2human/pull/5959) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/9cf339ecc205cfff4ddc7c82d5ac9aa969a1c398/experiments/slow-week-family/plan.md) · [Analysis](../../experiments/slow-week-family/analysis.py) · [Output](../../experiments/slow-week-family/result.txt) · Related [#3806](https://github.com/DenisSergeevitch/whales2human/pull/3806), [#4248](https://github.com/DenisSergeevitch/whales2human/pull/4248), [#2038](https://github.com/DenisSergeevitch/whales2human/pull/2038)

A single reference calculation can preserve the dependence between the five [post-bout forecasts](../current/slow-angular-paired-response.md). Each trial reverses the near-minus-far contrast for either **all five measures in one week** or none of them.

The historical 2022 and 2024 seasons supplied eight eligible pairs from 737 marked bouts. Each compares two recorded hunting directions after a slow-click bout. Scores measure extra suppression relative to prior activity across the next six five-second bins after the parent’s delay. A second comparison subtracts the corresponding change already present before the bout.

Scale each weekly sum across seven weeks by the square root of its sum of squares. This gives commensurate scores for a click count and four inactivity measures. The scale stays fixed under all 128 assignments.

| Weekly comparison | Largest score | Tail of largest | Average score | Tail of average |
| --- | ---: | ---: | ---: | ---: |
| Published effect | 1.113 | 47/128 | 0.684 | 25/128 |
| After earlier change | 1.100 | 51/128 | 0.081 | 60/128 |

Fewer detected clicks per bin led both comparisons. The largest-score tail ranges from 13/64 to 35/64 on dropping one week, and 17/64 to 41/64 after adjustment. Removing week 2750 alone gives 2/64 for the unadjusted **average**, but 7/64 after adjustment. The planned maximum criterion fails throughout.

The comparison assumes joint sign symmetry, which angular selection and persistent activity can violate. A small sample can easily miss a real response. No effect size is excluded and the original coverage verdict stands.

## Replay and scope

[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks) (UNH and JASCO, NOAA NCEI, tables by @abarsegov) via @hey-dmitri’s #3806 weekly summaries. Enumerate all joint sign reversals before and after correcting for the lead. All observations were used before. Code checks derived input bytes against the [plan](../../experiments/slow-week-family/plan.md) and runs without external packages or manual steps. From the repository root use Python 3.11 or later.

```sh
python3 -I experiments/slow-week-family/analysis.py
```

Compare with [the complete output](../../experiments/slow-week-family/result.txt). Exact signed-square comparisons matched the floating-point maximum ranks. All seven single-week deletions missed the threshold. Eight variable-quality pairs from seven weeks fall below the original coverage requirements. Masking and shared noise may affect all five outcomes.

**Next test.** Collect more independent weeks of identified, unmasked pairs and freeze one common endpoint or a joint statistic.
