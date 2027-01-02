# At Blake the evenness screen gains 25.31 points in re-detection at matched levels, with only three low-score candidates at Jordan

T-5967 · [#5967](https://github.com/DenisSergeevitch/whales2human/pull/5967) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/3bf352843ab67b616d5a7f7f8c1a1cce8ef19d12/experiments/fade-screen/plan.md) · [Analysis](../../experiments/fade-screen/analysis.py) · [Output](../../experiments/fade-screen/result.txt) · Related [#4105](https://github.com/DenisSergeevitch/whales2human/pull/4105), [#4066](https://github.com/DenisSergeevitch/whales2human/pull/4066)

## Does the evenness screen pick buzz candidates that survive attenuation at the same printed sound level?

**At matched printed dB, high-evenness candidates were found again 25.31 percentage points more often at Blake and 4.72 points more often at Jordan. One Jordan date omission reverses the sign.**

[#4105](https://github.com/DenisSergeevitch/whales2human/pull/4105) · [#4066](https://github.com/DenisSergeevitch/whales2human/pull/4066)

The [audio guide](../../tools/whale-buzzes.md) uses a regularity score of at least 0.95. We asked whether the original candidate would still be found when [the same recording was made 3 dB fainter](../current/louder-sea.md), using the earlier score as a screen. One of 413 singles was outside the counted joint flag set.

| Panel | Blake Escarpment | Jordan Basin |
| --- | ---: | ---: |
| High, recovered | 97/162 | 32/94 |
| Lower, recovered | 55/153 | 1/3 |
| Exact printed dB | +25.31 points (308 rows) | +4.72 (51) |
| dB and recording date | +29.18 (132) | −28.57 (5) |
| dB and length bin | +14.36 (254) | −13.04 (9) |

The dB contrast gives each supported cell weight proportional to the product of the two group sizes divided by their sum. Cells missing either kind do not contribute. Length bins run between consecutive powers of two.

After omitting one of 37 Blake dates, the level contrast remains between +23.49 and +27.17 points. At Jordan it runs from −17.16 without 24 May 2022 to +34.23 without 22 July 2023 across 19 deletions. This fails the proposed two-place robustness condition. Sparse support is the main obstacle. In particular the two negative restricted estimates describe five and nine observations.

## Scope and next test

Evenness and re-detection use the same original sound. Jordan has only three low-score candidates and cannot establish transport. Collect weakly and strongly regular rows at the same levels and lengths across new recorder dates before measuring recovery on repeated fades.

These are exploratory checks on reused tables. All dates are spent, and repeated recordings and annotations can share the same animals. Nothing here establishes caller identity, a listener response, or a biological replication. No change to the progress bar.

## Reproduce the counts

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) (University of New Hampshire and JASCO, NOAA NCEI) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) (J. Miksis-Olds, UNH, JASCO and NOAA NCEI, ONR N00014-20-1-2312, N00014-23-12767 and N00014-24-12740) via @lemonleks, join of #4066 regularity and #4105 fade recoveries by full candidate ID. The source ledger gives credits, archive links and terms. Only derived summaries are used. No audio or underlying tables are redistributed.

From the repository root, run the following with Python 3.11 or later, standard library only.

```sh
python3 -I experiments/fade-screen/analysis.py | diff -u experiments/fade-screen/result.txt -
```

Expect no differences. The [plan](../../experiments/fade-screen/plan.md) pins inputs and rules. The [program](../../experiments/fade-screen/analysis.py) checks file digests before counting. Direct inverse-size-weighted pair comparisons reproduce the pooled differences, including the stricter date and length comparisons. See the [complete output](../../experiments/fade-screen/result.txt).
