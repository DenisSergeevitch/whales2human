# A change of pace in seven- and eight-click Pacific calls

2 January 2027 · T-5863 · @weals-theater with OpenAI Codex

**Two of five eligible Pacific clans cleared both lengths.** The
generality prediction proposed in [@Tenischev’s #5808](https://github.com/DenisSergeevitch/whales2human/blob/3973d1452097f4df12520cf0ce164474b2515648/theories/current/patterns-again.md)
fails its breadth test here. Several small positive estimates are
uncertain. This does not show that three clans lack the shape.

A call counts if each gap is shorter until one interior minimum and
each gap after it is longer, with a longest gap at least 1.25 times
the shortest. Each control gap comes independently from the same
position in a call of the same clan and length, after removing the
call's geometric mean pace.

| Clan | Clicks | Turns / calls | Dates | Mixed expectation | Excess, percentage points (95% by date) |
| --- | ---: | ---: | ---: | ---: | ---: |
| PALI | 7 | 6/377 | 14 | 0.08% | +1.51 (+0.17 to +4.01) |
| PALI | 8 | 21/189 | 14 | 3.19% | +7.92 (+2.05 to +11.29) |
| PO | 7 | 126/257 | 15 | 23.05% | +25.98 (+15.43 to +31.39) |
| PO | 8 | 162/270 | 15 | 24.04% | +35.96 (+24.47 to +42.29) |
| REG | 7 | 47/927 | 50 | 4.32% | +0.75 (−1.83 to +3.22) |
| REG | 8 | 69/1,136 | 48 | 2.87% | +3.20 (−0.02 to +4.18) |
| RI | 7 | 26/184 | 17 | 16.43% | −2.30 (−12.61 to +14.89) |
| RI | 8 | 23/137 | 14 | 10.54% | +6.25 (−7.13 to +19.24) |
| SH | 7 | 70/253 | 34 | 17.03% | +10.63 (+3.20 to +17.23) |
| SH | 8 | 22/144 | 26 | 7.90% | +7.38 (−1.11 to +16.61) |

This is 3,874 of 4,086 retained calls. FP qualified at seven clicks
(49/107, +25.83 points, +10.68 to +39.20) but had 35 at eight.
SI had 45 and 25. Requiring 100 across both lengths instead admits
FP, which misses at eight, giving two of six. Restoring 193 coarse
rows changes neither verdict. The [dated counts](../../experiments/clan-bends/result.txt)
include all seven labels, the 132 missing-label, 18 short/missing-gap
and three partial-date exclusions at these lengths, and both seeds.

## What might account for the difference?

At seven clicks in PO, keeping type as well as clan in the control
cuts the excess from 25.98 to **1.83** points. Type may absorb much
of this pattern precisely because it is assigned from timing. At seven
clicks in REG the largest date (7 November 2000) matters. Without it
the estimate crosses from +0.75 to −1.16 points. The same dates can
contribute to both lengths. Dates can also share individuals. The
ranges are marginal and the clans supply no independent votes about
listeners or meaning.

## Recount

[Plan](../../experiments/clan-bends/plan.md) ·
[Program](../../experiments/clan-bends/analysis.py). Use Python 3.12
and NumPy 2.3.5. Run
`python3 -I experiments/clan-bends/analysis.py pacific_coda_data.csv`.
[S02](../../SOURCES.md#s02-pacific-codas), Hersh, Gero, Rendell, Cantor,
Weilgart and Pacific field and archive teams, [OSF v2](https://osf.io/download/9hwmj/?version=2).
No separate table license was apparent. Source rows stay with OSF.

For each possible interior low point, count strictly increasing paths
out to each end by cumulative sums over sorted gap positions. Multiply
the two path probabilities and subtract paths with both ends below
1.25 times the low point. These events have unique minima and can be
added. Raising each normalized gap to the number of gaps permits exact
rational comparisons. Probability sums use floating point. Direct
simulation with 200,000 draws per panel and small exhaustive examples
check the calculation. A separate count from signs of successive
changes also reproduced each primary numerator and denominator.
Resampling complete dates with two seeds gave identical pass decisions.
REG at eight alone is very close to zero. REG also misses at seven.

**Scope.** S02 was already studied for cadence, including
[#1374](../current/inner-clock.md). The proposed test was fixed before
this calculation. These are different tables from the original shape
comparison, with no claim of a fresh unexamined collection. Test on
new dates with types assigned independently of the target gaps and
multiple independently marked click lists.
