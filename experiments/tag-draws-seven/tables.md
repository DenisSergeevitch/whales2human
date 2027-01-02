# Eight lock draws on two seed sets at 7 encounters: tables

Written by `table.py` from `seven.txt`, `checks.txt` and `recount.txt`. Counts are of 2,000 made-up studies.

## Seeds

| Level | Seed set | Seeds | Lock draws | Published |
| --- | --- | --- | --- | --- |
| 50 | A | 308,000 to 309,999 | a to h | a |
| 50 | B | 312,000 to 313,999 | a to h | b |
| 75 | A | 316,000 to 317,999 | a to h | a |
| 75 | B | 320,000 to 321,999 | a to h | b |

## Counts, matched reference, level 50

| Lock draw | Set A | Word | Set B | Word | D = A − B |
| --- | --- | --- | --- | --- | --- |
| a | 93 | holds | 95 | holds | -2 |
| b | 85 | holds | 109 | holds | -24 |
| c | 102 | holds | 101 | holds | +1 |
| d | 116 | holds | 114 | holds | +2 |
| e | 102 | holds | 106 | holds | -4 |
| f | 89 | holds | 105 | holds | -16 |
| g | 104 | holds | 108 | holds | -4 |
| h | 100 | holds | 79 | too strict | +21 |

## Counts, matched reference, level 75

| Lock draw | Set A | Word | Set B | Word | D = A − B |
| --- | --- | --- | --- | --- | --- |
| a | 86 | holds | 93 | holds | -7 |
| b | 121 | too generous | 85 | holds | +36 |
| c | 113 | holds | 100 | holds | +13 |
| d | 98 | holds | 93 | holds | +5 |
| e | 112 | holds | 90 | holds | +22 |
| f | 126 | too generous | 90 | holds | +36 |
| g | 103 | holds | 95 | holds | +8 |
| h | 102 | holds | 86 | holds | +16 |

## Counts, clock reference, level 50

| Lock draw | Set A | Word | Set B | Word | D = A − B |
| --- | --- | --- | --- | --- | --- |
| a | 110 | holds | 126 | too generous | -16 |
| b | 107 | holds | 124 | too generous | -17 |
| c | 140 | too generous | 139 | too generous | +1 |
| d | 130 | too generous | 128 | too generous | +2 |
| e | 138 | too generous | 145 | too generous | -7 |
| f | 114 | holds | 137 | too generous | -23 |
| g | 117 | holds | 123 | too generous | -6 |
| h | 117 | holds | 128 | too generous | -11 |

## Counts, clock reference, level 75

| Lock draw | Set A | Word | Set B | Word | D = A − B |
| --- | --- | --- | --- | --- | --- |
| a | 129 | too generous | 124 | too generous | +5 |
| b | 122 | too generous | 101 | holds | +21 |
| c | 143 | too generous | 128 | too generous | +15 |
| d | 148 | too generous | 140 | too generous | +8 |
| e | 127 | too generous | 103 | holds | +24 |
| f | 175 | too generous | 127 | too generous | +48 |
| g | 123 | too generous | 130 | too generous | -7 |
| h | 173 | too generous | 145 | too generous | +28 |

## Counts, hunt-number reference, level 50

| Lock draw | Set A | Word | Set B | Word | D = A − B |
| --- | --- | --- | --- | --- | --- |
| a | 87 | holds | 97 | holds | -10 |
| b | 95 | holds | 97 | holds | -2 |
| c | 126 | too generous | 112 | holds | +14 |
| d | 106 | holds | 101 | holds | +5 |
| e | 105 | holds | 118 | holds | -13 |
| f | 91 | holds | 98 | holds | -7 |
| g | 87 | holds | 98 | holds | -11 |
| h | 90 | holds | 93 | holds | -3 |

## Counts, hunt-number reference, level 75

| Lock draw | Set A | Word | Set B | Word | D = A − B |
| --- | --- | --- | --- | --- | --- |
| a | 100 | holds | 90 | holds | +10 |
| b | 113 | holds | 83 | holds | +30 |
| c | 113 | holds | 98 | holds | +15 |
| d | 126 | too generous | 109 | holds | +17 |
| e | 97 | holds | 81 | holds | +16 |
| f | 135 | too generous | 101 | holds | +34 |
| g | 97 | holds | 93 | holds | +4 |
| h | 143 | too generous | 110 | holds | +33 |

## Headline

| Reference | Level | Both sets | A only | B only | Neither | Word |
| --- | --- | --- | --- | --- | --- | --- |
| matched | 50 | 0 | 0 | 0 | 8 | mostly not too generous |
| matched | 75 | 0 | 2 | 0 | 6 | mostly not too generous |
| clock | 50 | 3 | 0 | 5 | 0 | split |
| clock | 75 | 6 | 2 | 0 | 0 | mostly too generous |
| hunt-number | 50 | 0 | 1 | 0 | 7 | mostly not too generous |
| hunt-number | 75 | 0 | 3 | 0 | 5 | mostly not too generous |

## Words of the 32 cells

| Reference | Level | Too generous | Holds | Too strict |
| --- | --- | --- | --- | --- |
| matched | 50 | 0 | 15 | 1 |
| matched | 75 | 2 | 14 | 0 |
| matched | both | 2 | 29 | 1 |
| clock | 50 | 11 | 5 | 0 |
| clock | 75 | 14 | 2 | 0 |
| clock | both | 25 | 7 | 0 |
| hunt-number | 50 | 1 | 15 | 0 |
| hunt-number | 75 | 3 | 13 | 0 |
| hunt-number | both | 4 | 28 | 0 |

## The cells outside holds

| Reference | Word | Cells |
| --- | --- | --- |
| matched | too generous | L75b on A, 121; L75f on A, 126 |
| matched | too strict | L50h on B, 79 |
| hunt-number | too generous | L50c on A, 126; L75d on A, 126; L75f on A, 135; L75h on A, 143 |
| hunt-number | too strict | none |

## Words by chance

| Word | Chance for one cell at a true 5% | Expected of 32 cells | Matched | Clock | Hunt-number |
| --- | --- | --- | --- | --- | --- |
| too generous | 2.51% | 0.80 | 2 | 25 | 4 |
| too strict | 2.01% | 0.64 | 1 | 0 | 0 |
| either | 4.52% | 1.45 | 3 | 25 | 4 |

## Spread over the lock draws

| Reference | Level | Set | Mean | SD of the eight | Min | Max | One sample |
| --- | --- | --- | --- | --- | --- | --- | --- |
| matched | 50 | A | 98.875 | 9.746 | 85 | 116 | 9.695 |
| matched | 50 | B | 102.125 | 10.908 | 79 | 114 | 9.844 |
| matched | 75 | A | 107.625 | 12.972 | 86 | 126 | 10.091 |
| matched | 75 | B | 91.500 | 4.870 | 85 | 100 | 9.344 |
| clock | 50 | A | 121.625 | 12.682 | 107 | 140 | 10.688 |
| clock | 50 | B | 131.250 | 8.031 | 123 | 145 | 11.074 |
| clock | 75 | A | 142.500 | 21.514 | 122 | 175 | 11.504 |
| clock | 75 | B | 124.750 | 15.691 | 101 | 145 | 10.815 |
| hunt-number | 50 | A | 98.375 | 13.416 | 87 | 126 | 9.671 |
| hunt-number | 50 | B | 101.750 | 8.615 | 93 | 118 | 9.827 |
| hunt-number | 75 | A | 115.500 | 17.664 | 97 | 143 | 10.432 |
| hunt-number | 75 | B | 95.625 | 10.901 | 81 | 110 | 9.542 |

## Locks reading of the counts

| Reference | Level | F | Against 3.787 | Share of orders | Lock spread | Seed spread left | Lock over seed at most | F, draws c to h | Against 5.050 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| matched | 50 | 1.436 | not shown | 0.334375 | 4.377 | 9.371 | 1.490 | 2.018 | under |
| matched | 75 | 0.724 | not shown | 0.718552 | 0.000 | 10.552 | 0.933 | 1.032 | under |
| clock | 50 | 4.801 | over | 0.026389 | 8.592 | 6.233 | 2.931 | 3.827 | under |
| clock | 75 | 4.097 | over | 0.029911 | 14.677 | 11.794 | 2.694 | 2.983 | under |
| hunt-number | 50 | 5.116 | over | 0.040179 | 9.249 | 6.447 | 3.031 | 4.803 | under |
| hunt-number | 75 | 5.926 | over | 0.011012 | 12.378 | 7.887 | 3.274 | 6.360 | over |

## Seeds reading of the counts

| Reference | Level | Mean of D | SD of D | Standard error | Against 0, in standard errors | Two samples |
| --- | --- | --- | --- | --- | --- | --- |
| matched | 50 | -3.250 | 13.253 | 4.686 | within two | 13.817 |
| matched | 75 | +16.125 | 14.923 | 5.276 | more than two from 0 | 13.755 |
| clock | 50 | -9.625 | 8.815 | 3.116 | more than two from 0 | 15.391 |
| clock | 75 | +17.750 | 16.680 | 5.897 | more than two from 0 | 15.792 |
| hunt-number | 50 | -3.375 | 9.117 | 3.223 | within two | 13.788 |
| hunt-number | 75 | +19.875 | 11.154 | 3.944 | more than two from 0 | 14.141 |

## Answer

| Level | F | Mean of D | Answer | a on A and b on B | Gap | Part with the lock draw | Part with the seed set |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 50 | crosses | more than two from 0 | both | 110 and 124 | -14 | +2.5 | -16.5 |
| 75 | crosses | more than two from 0 | both | 129 and 101 | +28 | +15.0 | +13.0 |

## Excess, clock reference

| Cue world | E on A | Split | p | E on B | Split | p |
| --- | --- | --- | --- | --- | --- | --- |
| L50a | +17 | 49 against 32 | 0.0748 | +31 | 59 against 28 | 0.0012 |
| L50b | +22 | 44 against 22 | 0.0092 | +15 | 49 against 34 | 0.1239 |
| L50c | +38 | 66 against 28 | 0.0001 | +38 | 65 against 27 | under 0.0001 |
| L50d | +14 | 50 against 36 | 0.1606 | +14 | 44 against 30 | 0.1302 |
| L50e | +36 | 62 against 26 | 0.0002 | +39 | 64 against 25 | under 0.0001 |
| L50f | +25 | 50 against 25 | 0.0052 | +32 | 52 against 20 | 0.0002 |
| L50g | +13 | 53 against 40 | 0.2132 | +15 | 52 against 37 | 0.1374 |
| L50h | +17 | 43 against 26 | 0.0533 | +49 | 66 against 17 | under 0.0001 |
| L75a | +43 | 61 against 18 | under 0.0001 | +31 | 58 against 27 | 0.0010 |
| L75b | +1 | 45 against 44 | 1.0000 | +16 | 53 against 37 | 0.1133 |
| L75c | +30 | 67 against 37 | 0.0042 | +28 | 63 against 35 | 0.0061 |
| L75d | +50 | 72 against 22 | under 0.0001 | +47 | 71 against 24 | under 0.0001 |
| L75e | +15 | 55 against 40 | 0.1505 | +13 | 47 against 34 | 0.1821 |
| L75f | +49 | 78 against 29 | under 0.0001 | +37 | 64 against 27 | 0.0001 |
| L75g | +20 | 59 against 39 | 0.0544 | +35 | 65 against 30 | 0.0004 |
| L75h | +71 | 94 against 23 | under 0.0001 | +59 | 83 against 24 | under 0.0001 |

## Excess, hunt-number reference

| Cue world | E on A | Split | p | E on B | Split | p |
| --- | --- | --- | --- | --- | --- | --- |
| L50a | -6 | 25 against 31 | 0.5044 | +2 | 39 against 37 | 0.9088 |
| L50b | +10 | 36 against 26 | 0.2529 | -12 | 25 against 37 | 0.1619 |
| L50c | +24 | 42 against 18 | 0.0027 | +11 | 37 against 26 | 0.2074 |
| L50d | -10 | 22 against 32 | 0.2203 | -13 | 26 against 39 | 0.1360 |
| L50e | +3 | 36 against 33 | 0.8099 | +12 | 39 against 27 | 0.1753 |
| L50f | +2 | 30 against 28 | 0.8957 | -7 | 20 against 27 | 0.3817 |
| L50g | -17 | 22 against 39 | 0.0396 | -10 | 27 against 37 | 0.2604 |
| L50h | -10 | 19 against 29 | 0.1934 | +14 | 29 against 15 | 0.0488 |
| L75a | +14 | 33 against 19 | 0.0704 | -3 | 20 against 23 | 0.7608 |
| L75b | -8 | 27 against 35 | 0.3742 | -2 | 26 against 28 | 0.8919 |
| L75c | +0 | 22 against 22 | 1.0000 | -2 | 16 against 18 | 0.8642 |
| L75d | +28 | 42 against 14 | 0.0002 | +16 | 30 against 14 | 0.0226 |
| L75e | -15 | 17 against 32 | 0.0444 | -9 | 24 against 33 | 0.2892 |
| L75f | +9 | 30 against 21 | 0.2624 | +11 | 33 against 22 | 0.1770 |
| L75g | -6 | 22 against 28 | 0.4799 | -2 | 24 against 26 | 0.8877 |
| L75h | +41 | 52 against 11 | under 0.0001 | +24 | 38 against 14 | 0.0012 |

## Signs of the excess

| Reference | Level | Above 0 | At 0 | Below 0 | p ≤ .05, more found | p ≤ .05, fewer found |
| --- | --- | --- | --- | --- | --- | --- |
| clock | 50 | 16 | 0 | 0 | 9 | 0 |
| clock | 75 | 16 | 0 | 0 | 11 | 0 |
| hunt-number | 50 | 8 | 0 | 8 | 2 | 1 |
| hunt-number | 75 | 7 | 1 | 8 | 4 | 1 |

## Locks reading of the excess

| Reference | Level | F | Against 3.787 | Share of orders | Lock spread | Seed spread left | Lock over seed at most | F, draws c to h | Against 5.050 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clock | 50 | 2.703 | not shown | 0.122222 | 7.822 | 8.476 | 2.149 | 3.176 | under |
| clock | 75 | 10.839 | over | 0.001761 | 17.563 | 7.919 | 4.475 | 13.390 | over |
| hunt-number | 50 | 1.826 | not shown | 0.243056 | 6.682 | 10.395 | 1.720 | 2.964 | under |
| hunt-number | 75 | 8.893 | over | 0.002976 | 14.102 | 7.099 | 4.042 | 13.171 | over |

## Seeds reading of the excess

| Reference | Level | Mean of D | SD of D | Standard error | Against 0, in standard errors |
| --- | --- | --- | --- | --- | --- |
| clock | 50 | -6.375 | 11.987 | 4.238 | within two |
| clock | 75 | +1.625 | 11.199 | 3.959 | within two |
| hunt-number | 50 | -0.125 | 14.701 | 5.198 | within two |
| hunt-number | 75 | +3.750 | 10.039 | 3.549 | within two |

## The two published draws beside the sixteen counts

| Reference | Level | T-5734, a on A | T-5734, b on B | The sixteen counts here | Too generous here |
| --- | --- | --- | --- | --- | --- |
| clock | 50 | 110, holds | 124, too generous | 107 to 145 | 11 of 16 |
| clock | 75 | 129, too generous | 101, holds | 101 to 175 | 14 of 16 |
| hunt-number | 50 | 87, holds | 97, holds | 87 to 126 | 1 of 16 |
| hunt-number | 75 | 100, holds | 83, holds | 81 to 143 | 3 of 16 |

## Families of readings

| Reading | Over its line | By chance |
| --- | --- | --- |
| F on the counts of Rf | 4 of 6 | 0.3 |
| F on the excess | 2 of 4 | 0.2 |
| F on the fourteen others | 8 of 28 | 1.4 |
| F on the counts of Rf, draws c to h | 1 of 6 | 0.3 |
| Mean of D on the counts of Rf, beyond two standard errors | 4 of 6 | 0.5, if the eight D were independent |
| Mean of D on the excess, beyond two standard errors | 0 of 4 | 0.3, if the eight D were independent |
| Rank correlation with 29, p ≤ .05 | 2 of 6 | 0.3 |
| Split of the excess, clock, p ≤ .05 | 20 of 32 | at most 1.6 |
| Split of the excess, hunt-number, p ≤ .05 | 8 of 32 | at most 1.6 |

## 7 encounters beside 29

| Reference | Level | F at 7 | Against 3.787 | F at 29 | Against 3.787 | Rank correlation | Exact p | Word |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| matched | 50 | 1.436 | not shown | 1.112 | not shown | -0.3234 | 0.434425 | not shown |
| matched | 75 | 0.724 | not shown | 0.232 | not shown | +0.0737 | 0.868452 | not shown |
| clock | 50 | 4.801 | over | 4.783 | over | +0.4762 | 0.243056 | not shown |
| clock | 75 | 4.097 | over | 9.384 | over | +0.9222 | 0.002480 | runs the same way |
| hunt-number | 50 | 5.116 | over | 7.329 | over | +0.2143 | 0.619097 | not shown |
| hunt-number | 75 | 5.926 | over | 8.561 | over | +0.8024 | 0.021528 | runs the same way |

## Draw means at 7 and at 29

| Reference | Level | Encounters | a | b | c | d | e | f | g | h |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| matched | 50 | 7 | 94.0 | 97.0 | 101.5 | 115.0 | 104.0 | 97.0 | 106.0 | 89.5 |
| matched | 50 | 29 | 98.0 | 99.5 | 111.5 | 96.0 | 97.5 | 86.5 | 98.5 | 103.0 |
| matched | 75 | 7 | 89.5 | 103.0 | 106.5 | 95.5 | 101.0 | 108.0 | 99.0 | 94.0 |
| matched | 75 | 29 | 103.5 | 100.0 | 100.0 | 97.0 | 100.0 | 102.0 | 102.0 | 99.5 |
| clock | 50 | 7 | 118.0 | 115.5 | 139.5 | 129.0 | 141.5 | 125.5 | 120.0 | 122.5 |
| clock | 50 | 29 | 128.5 | 110.5 | 134.0 | 102.5 | 145.5 | 120.5 | 118.0 | 124.5 |
| clock | 75 | 7 | 126.5 | 111.5 | 135.5 | 144.0 | 115.0 | 151.0 | 126.5 | 159.0 |
| clock | 75 | 29 | 131.5 | 110.5 | 122.0 | 142.0 | 112.5 | 143.0 | 129.0 | 152.5 |
| hunt-number | 50 | 7 | 92.0 | 96.0 | 119.0 | 103.5 | 111.5 | 94.5 | 92.5 | 91.5 |
| hunt-number | 50 | 29 | 84.5 | 90.0 | 106.5 | 80.0 | 117.5 | 82.5 | 74.0 | 110.5 |
| hunt-number | 75 | 7 | 95.0 | 98.0 | 105.5 | 117.5 | 89.0 | 118.0 | 95.0 | 126.5 |
| hunt-number | 75 | 29 | 106.5 | 87.0 | 92.0 | 111.0 | 79.5 | 113.0 | 101.5 | 121.0 |

## Words of the fourteen others

| Comparison | Too generous | Holds | Too strict | Too generous on both sets at 50 | The same at 75 | T-5632, W0 | T-5632, W1 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Zb | 32 | 0 | 0 | 8 of 8 | 8 of 8 | 288, too generous | 274, too generous |
| Zf | 0 | 18 | 14 | 0 of 8 | 0 of 8 | 79, too strict | 83, holds |
| Zs | 0 | 0 | 32 | 0 of 8 | 0 of 8 | 48, too strict | 36, too strict |
| Zt | 0 | 5 | 27 | 0 of 8 | 0 of 8 | 81, holds | 75, too strict |
| Ta | 32 | 0 | 0 | 8 of 8 | 8 of 8 | 123, too generous | 182, too generous |
| Tn | 32 | 0 | 0 | 8 of 8 | 8 of 8 | 123, too generous | 184, too generous |
| S2 | 32 | 0 | 0 | 8 of 8 | 8 of 8 | 125, too generous | 188, too generous |
| S20 | 32 | 0 | 0 | 8 of 8 | 8 of 8 | 119, holds | 194, too generous |
| Ck | 27 | 5 | 0 | 8 of 8 | 4 of 8 | 148, too generous | 103, holds |
| In | 27 | 5 | 0 | 5 of 8 | 7 of 8 | 120, too generous | 170, too generous |
| Me | 32 | 0 | 0 | 8 of 8 | 8 of 8 | 268, too generous | 284, too generous |
| Mp | 32 | 0 | 0 | 8 of 8 | 8 of 8 | 167, too generous | 247, too generous |
| Oh | 32 | 0 | 0 | 8 of 8 | 8 of 8 | 189, too generous | 152, too generous |
| Mr | 32 | 0 | 0 | 8 of 8 | 8 of 8 | 256, too generous | 293, too generous |

## Locks reading of the fourteen others

| Comparison | F at 50 | Against 3.787 | Share of orders | F at 75 | Against 3.787 | Share of orders |
| --- | --- | --- | --- | --- | --- | --- |
| Zb | 0.634 | not shown | 0.701935 | 1.436 | not shown | 0.259846 |
| Zf | 1.601 | not shown | 0.262351 | 0.350 | not shown | 0.888591 |
| Zs | 1.482 | not shown | 0.327927 | 0.325 | not shown | 0.917411 |
| Zt | 1.089 | not shown | 0.409524 | 0.686 | not shown | 0.676587 |
| Ta | 16.727 | over | 0.002431 | 1.580 | not shown | 0.338988 |
| Tn | 4.347 | over | 0.043304 | 1.471 | not shown | 0.321726 |
| S2 | 5.331 | over | 0.017510 | 1.892 | not shown | 0.201364 |
| S20 | 4.750 | over | 0.050446 | 0.984 | not shown | 0.515377 |
| Ck | 2.144 | not shown | 0.183681 | 0.743 | not shown | 0.642510 |
| In | 5.915 | over | 0.019717 | 2.871 | not shown | 0.103125 |
| Me | 3.473 | not shown | 0.086706 | 2.095 | not shown | 0.181647 |
| Mp | 3.193 | not shown | 0.078323 | 1.033 | not shown | 0.478075 |
| Oh | 14.952 | over | 0.000298 | 1.852 | not shown | 0.220437 |
| Mr | 9.212 | over | 0.009226 | 5.108 | over | 0.016791 |

## Crossings of the fourteen others

| Level | Crossed | By chance | Mean over the orders | Share of orders with as many | Which |
| --- | --- | --- | --- | --- | --- |
| 50 | 7 of 14 | 0.7 | 0.8104 | 0.002505 | Ta at 50, Tn at 50, S2 at 50, S20 at 50, In at 50, Oh at 50, Mr at 50 |
| 75 | 1 of 14 | 0.7 | 0.6273 | 0.414732 | Mr at 75 |
| 50 and 75 | 8 of 28 | 1.4 | 1.4377 | 0.003720 | Ta at 50, Tn at 50, S2 at 50, S20 at 50, In at 50, Oh at 50, Mr at 50, Mr at 75 |

## Predictions

| Prediction | The plan's words | Found | Verdict |
| --- | --- | --- | --- |
| Matched, 50, F | does not cross | F = 1.436 | right |
| Matched, 75, F | does not cross | F = 0.724 | right |
| Clock, 50, F | does not cross | F = 4.801 | wrong |
| Clock, 75, F | does not cross | F = 4.097 | wrong |
| Hunt number, 50, F | does not cross | F = 5.116 | wrong |
| Hunt number, 75, F | does not cross | F = 5.926 | wrong |
| Hunt number cells | Too generous in 0 of 32. | 4 of 32: L50c on A, 126; L75d on A, 126; L75f on A, 135; L75h on A, 143 | wrong |
| Matched cells | Too generous in 0 of 32. | 2 of 32: L75b on A, 121; L75f on A, 126 | wrong |
| Matched, 50, draws too generous on A | 0 of 8 | 0 of 8: none | right |
| Matched, 75, draws too generous on A | 0 of 8 | 2 of 8: b, f | wrong |
| Clock, 50, draws too generous on A | 2 of 8 | 3 of 8: c, d, e | wrong |
| Clock, 75, draws too generous on A | 5 of 8 | 8 of 8: a, b, c, d, e, f, g, h | wrong |
| Hunt number, 50, draws too generous on A | 0 of 8 | 1 of 8: c | wrong |
| Hunt number, 75, draws too generous on A | 0 of 8 | 3 of 8: d, f, h | wrong |
| Matched, 50, draws too generous on B | 0 of 8 | 0 of 8: none | right |
| Matched, 75, draws too generous on B | 0 of 8 | 0 of 8: none | right |
| Clock, 50, draws too generous on B | 4 of 8 | 8 of 8: a, b, c, d, e, f, g, h | wrong |
| Clock, 75, draws too generous on B | 3 of 8 | 6 of 8: a, c, d, f, g, h | wrong |
| Hunt number, 50, draws too generous on B | 0 of 8 | 0 of 8: none | right |
| Hunt number, 75, draws too generous on B | 0 of 8 | 0 of 8: none | right |
| Matched, 50, headline word | mostly not too generous | mostly not too generous | right |
| Matched, 75, headline word | mostly not too generous | mostly not too generous | right |
| Clock, 50, headline word | split | split | right |
| Clock, 75, headline word | split | mostly too generous | wrong |
| Hunt number, 50, headline word | mostly not too generous | mostly not too generous | right |
| Hunt number, 75, headline word | mostly not too generous | mostly not too generous | right |
| Matched, 50, sign of the rank correlation with 29 | above 0 | rho = -0.3234 | wrong |
| Matched, 75, sign of the rank correlation with 29 | above 0 | rho = +0.0737 | right |
| Clock, 50, sign of the rank correlation with 29 | above 0 | rho = +0.4762 | right |
| Clock, 75, sign of the rank correlation with 29 | above 0 | rho = +0.9222 | right |
| Hunt number, 50, sign of the rank correlation with 29 | above 0 | rho = +0.2143 | right |
| Hunt number, 75, sign of the rank correlation with 29 | above 0 | rho = +0.8024 | right |
| Rank correlations, p | p ≤ .05 in none | 2 of 6: clock at 75, p = 0.002480; hunt-number at 75, p = 0.021528 | wrong |
| Clock, 50, answer | At 50 **not separated** | both | wrong |
| Clock, 75, answer | at 75 **not separated** | both | wrong |
| Clock, 50, sign of the mean of D | below 0 at 50 | -9.625 | right |
| Clock, 75, sign of the mean of D | above 0 at 75 | +17.750 | right |
| Clock, mean of D against two standard errors | within two standard errors at both | -9.625 at 50, two standard errors are 6.233; +17.750 at 75, two standard errors are 11.794 | wrong |
| Excess, clock, not in every cell | **Not** above 0 in all 32 cells | above 0 in 32 of 32 | wrong |
| Excess, clock, most cells | but in at least 28 | above 0 in 32 of 32 | right |
| Excess, F | Crosses in none of the four readings | 2 of 4: clock at 75, F = 10.839; hunt-number at 75, F = 8.893 | wrong |
| The fourteen others, crossings | 5 of the 28 readings cross, and a number from 2 to 9 counts as right. | 8 of 28 | right |
| The fourteen others, In | `In` is over the line at both levels | F = 5.915 at 50 and F = 2.871 at 75 | wrong |
| The fourteen others, holding | None of the fourteen holds in all 32 cells. | none does | right |
| The fourteen others, too generous | `Zb`, `Me`, `Mp` and `Mr` are too generous in all 32 | Zb 32, Me 32, Mp 32, Mr 32 | right |
| The fourteen others, too strict | `Zs` is too strict in all 32 | Zs 32 | right |

## Predictions counted

| Predictions | Right | Wrong | Cannot be told |
| --- | --- | --- | --- |
| 46 | 24 | 22 | 0 |
