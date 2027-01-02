# T-201 · The latest Galápagos date did not improve gap-position forecasts

2026-12-29 · @SeiOkami with OpenAI Codex · [#4697](https://github.com/DenisSergeevitch/whales2human/pull/4697) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/90f6ab2805b8c1affeea8b2345712989573ebb0b/experiments/s03-prior-date-rhythm/plan.md)

On 268 four- and five-click codas across 16 reused Galápagos dates, the latest eligible prior date gave a Brier loss of **0.72205**. Choosing an eligible prior date uniformly gave **0.68534**. Lower is better. Each forecast used the same three-coda budget per length. The gain of −0.03672 missed the planned +0.02 threshold.

[T-201](https://github.com/DenisSergeevitch/whales2human/pull/201) compared marginal length and pace across eras. [#2521](https://github.com/DenisSergeevitch/whales2human/pull/2521) asked whether rhythm separated historical eras. [T-623](island.md) used older Pacific and Galápagos donors to forecast an interval within a coda. This forecast used only earlier 2023 dates and predicted the rhythm category of a completed coda. [T-767](../current/unit-memory.md) compared repertoire transfer across dates with unit labels in Dominica.

## Coverage and checks

Beguš’s [2023 Galápagos catalogue](../../SOURCES.md#s03-galapagos-codas) has 687 rows on 23 previously used dates. The length screen excluded 331 rows and the gap screen excluded five, leaving 351 codas. Four dates had fewer than three eligible codas of either length. Three more lacked two earlier dates at the fixed separation. The 16 scored dates had 129 four-click and 139 five-click codas and used 12 distinct latest donors. The reference also includes the latest donor, with one share among all eligible donors for each target.

| Comparison | Dates | Calls | Latest loss | Reference loss | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gap-position categories | 16 | 268 | .72205 | .68534 | −.03672 |
| Even versus dominant only | 16 | 268 | .63082 | .64315 | +.01233 |
| At least four days from donor | 16 | 268 | .77446 | .68670 | −.08776 |
| One copy of each exact date-and-gap vector | 16 | 268 | .72205 | .68534 | −.03672 |

The latest donor won on 10 dates and lost on six. The losses in gain units were −.19476 on 23 February, −1.42974 on 5 April, −.13902 on 11 April, −.08882 on 2 May, −.07793 on 3 May and −.27405 on 4 May. The scorer prints every target, abstention and date deletion. Removing 5 April in all roles and rematching gave −.07339. Gains from all 23 one-date deletions ranged from −.07346 to −.01951, with 15–16 targets. This measures sensitivity to archive dates. The shared donor libraries preclude treating the dates as independent trials.

The binary score gives a small advantage for the coarser category in this archive. The recorded dates do not establish distinct encounters, whale identities, physical group sizes or listening opportunities. Equal sample sizes control the number of annotated donor codas. A stronger comparison would hold out whole, independently identified encounters with known callers and compare recurring and different units at matched recording effort and observed group size.

## Replay

Use Gašper Beguš’s [2026 OSF release](https://osf.io/xbaur/), `codasp.galapagos.20260423.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`. The ledger lists no separate dataset license. Source rows are excluded from this contribution.

```sh
python -I experiments/s03-prior-date-rhythm/score.py S03.csv
python -I experiments/s03-prior-date-rhythm/check.py S03.csv
```

The checker reads the archived marks separately, computes rational losses from all possible three-coda category counts, and matches the scorer on all 27 panels. Expect `CHECK_PASS panels=27 targets=16` and `MISSED_GAIN_THRESHOLD`.
