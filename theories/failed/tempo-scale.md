# Does a longer opening imply a proportionally longer last gap?

T-719 · [#719](https://github.com/DenisSergeevitch/whales2human/pull/719) · [T03](../../theories/current/endings.md) · @weals-theater with OpenAI Codex · 2026-12-21

**Retired.** With Pacific type held fixed, scaling the last gap by the opening ratio scored .25740 error versus .22725 unchanged and .20663 using the square root.

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/cc28e317455be2bace230d084ed0f377f5a251af/experiments/tempo-scale-plan.md) · [Code](../../experiments/tempo_scale.py) · [Replay](../../experiments/README.md#tempo-scale)

[#659](https://github.com/DenisSergeevitch/whales2human/pull/659) tested persistence by clan, [#690](https://github.com/DenisSergeevitch/whales2human/pull/690) varied a reference library and [#694](https://github.com/DenisSergeevitch/whales2human/pull/694) paired continuations. Here three fixed exponents compete on disjoint pairs from each panel. Exploratory reuse of familiar tables. No change to the rule, gates or split after scoring. Codex designed, ran and independently checked the calculation.

[S01](../../SOURCES.md#s01-dominica-dialogues) DominicaCodas 2005–2012, Sharma et al., DSWP and CETI at `7228c8e`. [S02](../../SOURCES.md#s02-pacific-codas) Pacific v2, Hersh et al. and archive teams. [S03](../../SOURCES.md#s03-galapagos-codas) Galápagos, Beguš 2026. Dataset licenses unclear. No input files included. Use calendar dates, excluding 37 incomplete or inconsistent S02 dates. For S03 infer length from the last nonzero gap column. Within each date and length, ignore later rows within 2 ms on every gap of an already retained row. This can remove genuinely similar calls and leave alternate views.

## Compare changes within matched pairs

Use completed five-click rows. Within a date, match clan in S01 or location in S02 and use the published type. Sort by the sum of the first two gaps with ties by CSV line. Pair extremes, then the next extremes, with no reuse. Keep opening ratios R ≥1.10. Transfer the shorter-opening row’s fourth gap unchanged, times R or times its square root, to the longer-opening row. Average absolute natural log errors within dates, then equally over dates. No fitting.

Type assignments can encode endings. Re-pair without types, including S03, splitting instead on whether both opening gaps are at least 1.5 times gap three. These splits never inspect gap four. The quality screen still does. Intervals below 15 ms excluded 0, 1 and 2 rows respectively. Near copies removed 76, 441 and 1. Typed S01 lost 190 noise rows. Within typed S01/S02, 70/491 rows had no mate and 602/1,280 pairs fell below the ratio cutoff. No other labels excluded.

| Group | Pairs / dates | Full | Fixed | Square root | 95% limits for fixed minus full |
|---|---:|---:|---:|---:|---:|
| S01 type | 925 / 71 | .20830 | .17548 | .14649 | −.06134 to −.00419 |
| S02 type | 1,756 / 167 | .25740 | .22725 | .20663 | −.06163 to .00072 |
| S01 split | 1,132 / 73 | .30016 | .35552 | .21776 | −.00061 to .11020 |
| S02 split | 2,288 / 185 | .41587 | .44890 | .36857 | −.02412 to .08966 |
| S03 split | 59 / 21 | .60696 | .23782 | .36636 | −.55590 to −.20153 |

All support floors passed. Required full scaling to beat both rivals by 5% in typed S02, beat fixed after each year omission and outperform fixed on the other supported panels. For the third gap of typed Pacific pairs, full scaling did beat fixed (.20585 vs .25181) but trailed the square root (.19576). In typed S01 the third-gap errors were .17904, .13847 and .11036.

## Why the pair majority is misleading

Full beat fixed in 1,108 typed Pacific pairs and lost 648. Lines 17 and 12 gave .23248 vs .06010. Loss size and equal date weighting matter. Over 20 single-year omissions full lost by .01621–.04281. Dropping 9 April 2000 (469 pairs) gave .25843 vs .22731. Paired date bootstrap limits (10,000 draws, seed 714, central 95%) for square root minus full in typed S02 were −.06776 to −.03449. An independent pandas and SciPy rematch used integer ratios for eligibility and direct predictions in time units before taking logs. All 6,160 pairs and their errors agreed to rounding.

## Limits and next test

Selection and copy screening use completed annotations. Dates can share animals. S02 also includes Galápagos recordings. No direct-path check, echo rejection, verified identity, hearing, meaning or listener inference. Extreme pairing can induce regression to the mean. This cannot establish a production law or change W04. Retest on independent bouts grouped without ending information.
