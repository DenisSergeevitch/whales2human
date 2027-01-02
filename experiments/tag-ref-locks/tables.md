# The two references over eight lock draws and two seed sets: tables

Written by `table.py` from `reflocks.txt`, `checks.txt` and `recount.txt`. Counts are of 2,000 made-up studies.

## Seeds

| Level | Seed set | Seeds | Lock draws | Published in T-5734 |
| --- | --- | --- | --- | --- |
| 50 | A | 310,000 to 311,999 | a to h | a |
| 50 | B | 314,000 to 315,999 | a to h | b |
| 75 | A | 318,000 to 319,999 | a to h | a |
| 75 | B | 322,000 to 323,999 | a to h | b |

## Counts, clock reference, level 50

| Lock draw | Set A | Word | Set B | Word | D = A − B |
| --- | --- | --- | --- | --- | --- |
| a | 125 | too generous | 132 | too generous | -7 |
| b | 117 | holds | 104 | holds | +13 |
| c | 135 | too generous | 133 | too generous | +2 |
| d | 96 | holds | 109 | holds | -13 |
| e | 153 | too generous | 138 | too generous | +15 |
| f | 117 | holds | 124 | too generous | -7 |
| g | 117 | holds | 119 | holds | -2 |
| h | 114 | holds | 135 | too generous | -21 |

## Counts, clock reference, level 75

| Lock draw | Set A | Word | Set B | Word | D = A − B |
| --- | --- | --- | --- | --- | --- |
| a | 136 | too generous | 127 | too generous | +9 |
| b | 120 | too generous | 101 | holds | +19 |
| c | 130 | too generous | 114 | holds | +16 |
| d | 153 | too generous | 131 | too generous | +22 |
| e | 110 | holds | 115 | holds | -5 |
| f | 144 | too generous | 142 | too generous | +2 |
| g | 132 | too generous | 126 | too generous | +6 |
| h | 152 | too generous | 153 | too generous | -1 |

## Counts, hunt-number reference, level 50

| Lock draw | Set A | Word | Set B | Word | D = A − B |
| --- | --- | --- | --- | --- | --- |
| a | 85 | holds | 84 | holds | +1 |
| b | 87 | holds | 93 | holds | -6 |
| c | 108 | holds | 105 | holds | +3 |
| d | 72 | too strict | 88 | holds | -16 |
| e | 126 | too generous | 109 | holds | +17 |
| f | 75 | too strict | 90 | holds | -15 |
| g | 65 | too strict | 83 | holds | -18 |
| h | 110 | holds | 111 | holds | -1 |

## Counts, hunt-number reference, level 75

| Lock draw | Set A | Word | Set B | Word | D = A − B |
| --- | --- | --- | --- | --- | --- |
| a | 110 | holds | 103 | holds | +7 |
| b | 87 | holds | 87 | holds | +0 |
| c | 94 | holds | 90 | holds | +4 |
| d | 114 | holds | 108 | holds | +6 |
| e | 83 | holds | 76 | too strict | +7 |
| f | 109 | holds | 117 | holds | -8 |
| g | 102 | holds | 101 | holds | +1 |
| h | 134 | too generous | 108 | holds | +26 |

## Headline

| Reference | Level | Both sets | A only | B only | Neither | Word |
| --- | --- | --- | --- | --- | --- | --- |
| clock | 50 | 3 | 0 | 2 | 3 | split |
| clock | 75 | 5 | 2 | 0 | 1 | mostly too generous |
| hunt-number | 50 | 0 | 1 | 0 | 7 | mostly not too generous |
| hunt-number | 75 | 0 | 1 | 0 | 7 | mostly not too generous |

## Spread over the lock draws

| Reference | Level | Set | Mean | SD of the eight | Min | Max | One sample |
| --- | --- | --- | --- | --- | --- | --- | --- |
| clock | 50 | A | 121.750 | 16.705 | 96 | 153 | 10.693 |
| clock | 50 | B | 124.250 | 12.601 | 104 | 138 | 10.795 |
| clock | 75 | A | 134.625 | 15.014 | 110 | 153 | 11.205 |
| clock | 75 | B | 126.125 | 16.479 | 101 | 153 | 10.871 |
| hunt-number | 50 | A | 91.000 | 21.448 | 65 | 126 | 9.320 |
| hunt-number | 50 | B | 95.375 | 11.300 | 83 | 111 | 9.530 |
| hunt-number | 75 | A | 104.125 | 16.453 | 83 | 134 | 9.935 |
| hunt-number | 75 | B | 98.750 | 13.414 | 76 | 117 | 9.689 |

## Seeds reading of the counts

| Reference | Level | Mean of D | SD of D | Standard error | Against 0, in standard errors | Two samples |
| --- | --- | --- | --- | --- | --- | --- |
| clock | 50 | -2.500 | 12.306 | 4.351 | within two | 15.194 |
| clock | 75 | +8.500 | 9.783 | 3.459 | more than two from 0 | 15.613 |
| hunt-number | 50 | -4.375 | 11.880 | 4.200 | within two | 13.330 |
| hunt-number | 75 | +5.375 | 9.709 | 3.433 | within two | 13.878 |

## Locks reading of the counts

| Reference | Level | F | Against 3.787 | Share of orders | Lock spread | Seed spread left | Lock over seed at most | F, draws c to h | Against 5.050 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clock | 50 | 4.783 | over | 0.022173 | 11.967 | 8.701 | 2.925 | 5.506 | over |
| clock | 75 | 9.384 | over | 0.007490 | 14.164 | 6.918 | 4.156 | 8.284 | over |
| hunt-number | 50 | 7.329 | over | 0.002976 | 14.943 | 8.400 | 3.657 | 7.131 | over |
| hunt-number | 75 | 8.561 | over | 0.006002 | 13.348 | 6.865 | 3.964 | 7.435 | over |

## Answer

| Level | F | Mean of D | Answer | a on A and b on B | Gap | Part with the lock draw | Part with the seed set |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 50 | crosses | within two | the lock draw | 125 and 104 | +21 | +18.0 | +3.0 |
| 75 | crosses | more than two from 0 | both | 136 and 101 | +35 | +21.0 | +14.0 |

## Excess, clock reference

| Cue world | E on A | Split | p | E on B | Split | p |
| --- | --- | --- | --- | --- | --- | --- |
| L50a | +31 | 57 against 26 | 0.0009 | +30 | 59 against 29 | 0.0018 |
| L50b | +21 | 33 against 12 | 0.0025 | +1 | 28 against 27 | 1.0000 |
| L50c | +31 | 46 against 15 | under 0.0001 | +14 | 38 against 24 | 0.0980 |
| L50d | +10 | 35 against 25 | 0.2451 | +3 | 22 against 19 | 0.7552 |
| L50e | +52 | 67 against 15 | under 0.0001 | +44 | 58 against 14 | under 0.0001 |
| L50f | +31 | 56 against 25 | 0.0008 | +37 | 66 against 29 | 0.0002 |
| L50g | +35 | 56 against 21 | under 0.0001 | +4 | 38 against 34 | 0.7239 |
| L50h | +9 | 25 against 16 | 0.2110 | +34 | 52 against 18 | under 0.0001 |
| L75a | +34 | 52 against 18 | under 0.0001 | +22 | 45 against 23 | 0.0103 |
| L75b | +16 | 38 against 22 | 0.0519 | +5 | 38 against 33 | 0.6353 |
| L75c | +26 | 45 against 19 | 0.0016 | +18 | 39 against 21 | 0.0273 |
| L75d | +47 | 54 against 7 | under 0.0001 | +43 | 55 against 12 | under 0.0001 |
| L75e | +5 | 33 against 28 | 0.6089 | +20 | 43 against 23 | 0.0187 |
| L75f | +46 | 67 against 21 | under 0.0001 | +36 | 59 against 23 | under 0.0001 |
| L75g | +28 | 41 against 13 | 0.0002 | +26 | 44 against 18 | 0.0013 |
| L75h | +47 | 59 against 12 | under 0.0001 | +59 | 67 against 8 | under 0.0001 |

## Excess, hunt-number reference

| Cue world | E on A | Split | p | E on B | Split | p |
| --- | --- | --- | --- | --- | --- | --- |
| L50a | -9 | 18 against 27 | 0.2327 | -18 | 19 against 37 | 0.0222 |
| L50b | -9 | 13 against 22 | 0.1755 | -10 | 13 against 23 | 0.1325 |
| L50c | +4 | 24 against 20 | 0.6516 | -14 | 20 against 34 | 0.0759 |
| L50d | -14 | 11 against 25 | 0.0288 | -18 | 9 against 27 | 0.0039 |
| L50e | +25 | 36 against 11 | 0.0003 | +15 | 29 against 14 | 0.0315 |
| L50f | -11 | 17 against 28 | 0.1352 | +3 | 32 against 29 | 0.7982 |
| L50g | -17 | 12 against 29 | 0.0115 | -32 | 14 against 46 | under 0.0001 |
| L50h | +5 | 25 against 20 | 0.5515 | +10 | 35 against 25 | 0.2451 |
| L75a | +8 | 27 against 19 | 0.3020 | -2 | 18 against 20 | 0.8714 |
| L75b | -17 | 12 against 29 | 0.0115 | -9 | 15 against 24 | 0.1996 |
| L75c | -10 | 13 against 23 | 0.1325 | -6 | 14 against 20 | 0.3915 |
| L75d | +8 | 25 against 17 | 0.2800 | +20 | 34 against 14 | 0.0055 |
| L75e | -22 | 9 against 31 | 0.0007 | -19 | 8 against 27 | 0.0019 |
| L75f | +11 | 31 against 20 | 0.1608 | +11 | 31 against 20 | 0.1608 |
| L75g | -2 | 17 against 19 | 0.8679 | +1 | 21 against 20 | 1.0000 |
| L75h | +29 | 36 against 7 | under 0.0001 | +14 | 24 against 10 | 0.0243 |

## Signs of the excess

| Reference | Level | Above 0 | At 0 | Below 0 | p ≤ .05, more found | p ≤ .05, fewer found |
| --- | --- | --- | --- | --- | --- | --- |
| clock | 50 | 16 | 0 | 0 | 10 | 0 |
| clock | 75 | 16 | 0 | 0 | 13 | 0 |
| hunt-number | 50 | 6 | 0 | 10 | 2 | 5 |
| hunt-number | 75 | 8 | 0 | 8 | 3 | 3 |

## Seeds reading of the excess

| Reference | Level | Mean of D | SD of D | Standard error | Against 0, in standard errors |
| --- | --- | --- | --- | --- | --- |
| clock | 50 | +6.625 | 17.212 | 6.086 | within two |
| clock | 75 | +2.500 | 10.474 | 3.703 | within two |
| hunt-number | 50 | +4.750 | 10.607 | 3.750 | within two |
| hunt-number | 75 | -0.625 | 8.975 | 3.173 | within two |

## Locks reading of the excess

| Reference | Level | F | Against 3.787 | Share of orders | Lock spread | Seed spread left | Lock over seed at most | F, draws c to h | Against 5.050 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clock | 50 | 2.357 | not shown | 0.152530 | 10.025 | 12.171 | 1.991 | 2.159 | under |
| clock | 75 | 8.533 | over | 0.005754 | 14.374 | 7.407 | 3.957 | 8.589 | over |
| hunt-number | 50 | 6.973 | over | 0.013542 | 12.961 | 7.500 | 3.564 | 6.741 | over |
| hunt-number | 75 | 10.178 | over | 0.003720 | 13.595 | 6.346 | 4.333 | 12.286 | over |

## Words of the 32 cells

| Reference | Level | Too generous | Holds | Too strict | The too strict cells |
| --- | --- | --- | --- | --- | --- |
| clock | 50 | 8 | 8 | 0 | none |
| clock | 75 | 12 | 4 | 0 | none |
| clock | both | 20 | 12 | 0 | none |
| hunt-number | 50 | 1 | 12 | 3 | L50d on A, 72; L50f on A, 75; L50g on A, 65 |
| hunt-number | 75 | 1 | 14 | 1 | L75e on B, 76 |
| hunt-number | both | 2 | 26 | 4 | L50d on A, 72; L50f on A, 75; L50g on A, 65; L75e on B, 76 |

## Beside T-5734

| Reference | Level | T-5734, a on A | T-5734, b on B | The sixteen counts here | Too generous here |
| --- | --- | --- | --- | --- | --- |
| clock | 50 | 125, too generous | 104, holds | 96 to 153 | 8 of 16 |
| clock | 75 | 136, too generous | 101, holds | 101 to 153 | 12 of 16 |
| hunt-number | 50 | 85, holds | 93, holds | 65 to 126 | 1 of 16 |
| hunt-number | 75 | 110, holds | 87, holds | 76 to 134 | 1 of 16 |

## Predictions

| Prediction | The plan's words | Found | Verdict |
| --- | --- | --- | --- |
| Hunt number, the 32 cells | None of its 32 cells is too generous. | 2 of 32: L50e on A, 126; L75h on A, 134 | wrong |
| Hunt number, F | F crosses at neither level. | F = 7.329 at 50 and 8.561 at 75 | wrong |
| Hunt number, headline word | The headline word is "mostly not too generous" at both | mostly-not-too-generous at 50, mostly-not-too-generous at 75 | right |
| Hunt number, both sets | with 0 of 8 on both sets | 0 of 8 at 50, 0 of 8 at 75 | right |
| Clock, 50, too generous on set A | 3 of 8 | 3 of 8: a, c, e | right |
| Clock, 75, too generous on set A | 6 of 8 | 7 of 8: a, b, c, d, f, g, h | wrong |
| Clock, 50, too generous on set B | 3 of 8 | 5 of 8: a, c, e, f, h | wrong |
| Clock, 75, too generous on set B | 5 of 8 | 5 of 8: a, d, f, g, h | right |
| Clock, 50, on both, on one, on neither | 2, 2, 4 | 3, 2, 3 | wrong |
| Clock, 75, on both, on one, on neither | 5, 1, 2 | 5, 2, 1 | wrong |
| Clock, 50, headline word | split | split | right |
| Clock, 75, headline word | mostly too generous | mostly-too-generous | right |
| Clock, 50, sign of the mean of D | below 0 | -2.500 | right |
| Clock, 75, sign of the mean of D | above 0 | +8.500 | right |
| Clock, 50, mean of D against two standard errors | within | -2.500, two standard errors are 8.701 | right |
| Clock, 75, mean of D against two standard errors | within | +8.500, two standard errors are 6.918 | wrong |
| Clock, 50, F | does not cross | F = 4.783 | wrong |
| Clock, 75, F | crosses | F = 9.384 | right |
| Clock, 50, answer | not separated | the-lock-draw | wrong |
| Clock, 75, answer | the lock draw | both | wrong |
| Clock, 50, the draws on A | on A at 50 `a` (known, 125), `c` and `e` | a, c, e | right |
| Clock, 50, the draws on B | on B `c`, `e` and `g` | a, c, e, f, h | wrong |
| Clock, 75, the draws on A | At 75 all but `b` and `e` | a, b, c, d, f, g, h | wrong |
| Clock, 75, the draws on B | less one on B for noise around 120 | a, d, f, g, h | right |
| Excess, clock, 50 | at least 13 of 16 at 50 | above 0 in 16 of 16 | right |
| Excess, clock, 75 | at least 14 of 16 at 75 | above 0 in 16 of 16 | right |
| Excess, clock, 50, F | F on `E` does not cross at 50 | F = 2.357 | right |
| Excess, clock, 75, F | and crosses at 75 | F = 8.533 | right |
| Excess, hunt number, 50 | in at most 8 of 16 at each level | above 0 in 6 of 16 | right |
| Excess, hunt number, 75 | in at most 8 of 16 at each level | above 0 in 8 of 16 | right |
| Excess, hunt number, F | F on `E` crosses at neither. | F = 6.973 at 50 and 10.178 at 75 | wrong |

## Predictions counted

| Predictions | Right | Wrong | Cannot be told |
| --- | --- | --- | --- |
| 31 | 18 | 13 | 0 |
