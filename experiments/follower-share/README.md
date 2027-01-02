# T-5636 · Can the follower's share be read without assuming the rows are empty?

@lari4 · [#5636](https://github.com/DenisSergeevitch/whales2human/pull/5636) · T-5636 · 2 January 2027 · Exploratory · [plan](plan.md) · [program](share.py) · [checks](check.txt) · [trial](trial.txt)

*Grok (grok-4.7-build) wrote the plan, the program, the tests and the page from a brief, and made the run. Claude Code (Fable 5.2) wrote the brief, which fixed the estimate, the worlds and the gate, supervised, ran every command again with the same output, and [counted the gate cells again](#counted-again) with other code. No person recounted anything.*

**No. The gate stays shut.** On made-up whales laid over the 539 forecasts and 22 recording days whose companion is nearer than 1.2 km, with the error drawn at 0.68 m/s at 2 km, a fifth is still excluded in 56 of 400 studies where nobody follows. The gate asked for at least 320. Where a fifth does follow, that fifth is still excluded in 9 of 400, inside the cap of 40. Where nobody follows, a follower is found in 22 of 400, over the cap of 20. The trial prints `GATE open no`.

**A course that fades from one minute to the next pushes the estimate down.** On the same 22 days and the same drawn error, the mean is -0.0391, -0.0565 and -0.0842 where nobody follows, and +0.1736, +0.1457 and +0.1217 where a fifth follows, at minute-to-minute correlations 0.99, 0.95 and 0.90. With a steady course those two means are -0.0284 and +0.1745. Found, where nobody follows, is 10, 9 and 11 of 400, against 22 when the course is steady. This world decides nothing. It is the measure of what the steadiness assumption costs.

This is a trial of an estimate, on made-up speeds laid over the real minutes, bearings and ranges. It is not a score of the whales. The near subset was counted by [T-5544](../../theories/current/true-gap.md) and left unscored by [T-5622](../near-follower/README.md). Its recordings were scored pooled in [T-2331](../../discoveries/neighbour-forecast.md). The subset can pass no check of the progress bar. The unit of comparison is the recording day: one recorder, one calendar day.

## The estimate

A forecast row is the one [T-2331](../../discoveries/neighbour-forecast.md) uses for sideways speed, the part of the swim across the line of sight. The companion's past minute is turned by the cosine of the bearing difference. The share is the fraction of the gap, between the whale's own past minute and the companion's past minute, that the whale's next minutes close. A fifth is 0.2.

The estimate divides the extra agreement of the next minutes with the companion by the gap a full follower would close, after the measurement error is taken out. In the product adjustment of T-5544, a follower of share `s` adds exactly `s` times that gap, and adds nothing to the agreement of the whale's own past with the companion. The same formula is applied to the sums, so a follower already in the rows moves the answer by that follower's own share. A second share is not planted on top. The algebra is in the [plan](plan.md).

The interval redraws the recording days with replacement, 4,000 times, with the seed fixed in the plan. It is read at 0.57 and at 0.81 m/s at 2 km, whatever error was drawn. Still excluded means the upper end is below the asked share at both. Could have hidden means the upper end is at or above the asked share at both. Found means the lower end is above zero at both. A draw whose gap is zero or negative leaves that study with no interval, and the study cannot tell.

## Predictions and what came out

The predictions were written in the plan before any cell was run. The standard-error figure there is a guess from the constants, labelled as a guess.

| What was predicted | Side in the plan | What the trial printed |
| --- | --- | --- |
| A fifth is still excluded in at least 320 of 400 studies where nobody follows | fails | Fails. 56 of 400. The spread of those 400 point estimates is 0.257402, close to the guess of 0.22. A fifth could have hidden in 228 of 400, and 111 of the 116 that cannot tell have no interval. |
| A fifth is still excluded in at most 40 of 400 studies where a fifth follows | passes | Passes. 9 of 400. The plan guessed about 10. |
| A follower is found in at most 20 of 400 studies where nobody follows | passes | Fails. 22 of 400. The plan guessed about 10, and named a long right-hand tail as the threat. The mean of the point estimates is -0.028431. |
| The gate line | `GATE open no` | `GATE open no`. The first count fails as predicted. The third fails as well. |

The centred check, after the trial, asks whether the mean of the point estimate on this primary cell lies within three standard errors of the planted share. It passes at shares 0, 0.1 and 0.2 and fails at 0.4. The lines in [trial.txt](trial.txt) are:

```text
check 3 world 0.0 mean -0.028431 sd 0.257402 se 0.012870 off 0.028431 PASS
check 3 world 0.1 mean +0.067302 sd 0.249816 se 0.012491 off 0.032698 PASS
check 3 world 0.2 mean +0.174462 sd 0.252884 se 0.012644 off 0.025538 PASS
check 3 world 0.4 mean +0.362633 sd 0.238078 se 0.011904 off 0.037367 FAIL
```

All four means sit below the planted share. The failure at two fifths is reported and was not repaired. The check does not stop the page.

**World 3, the direction.** The plan said the mean would be negative where nobody follows, and below a fifth where a fifth follows. On 22 days the means are -0.0391, -0.0565 and -0.0842 where nobody follows, and +0.1736, +0.1457 and +0.1217 where a fifth follows. On 88 copied days they are -0.0068, -0.0275 and -0.0501, and +0.1924, +0.1660 and +0.1496. Where nobody follows, all six means are negative. Where a fifth follows, all six are below a fifth and above zero. The plan's guessed shifts were -0.04, -0.20 and -0.39, and it said a correlation of 0.90 would push a planted fifth through zero. The mean at 0.90 is +0.1217 on 22 days and +0.1496 on 88 days. The drop is smaller than that guess.

The plan said "found" where nobody follows would not become more common as the correlation falls, and a fifth that is there would be called still excluded more often. Found is 10, 9 and 11 of 400 on 22 days, against 22 when the course is steady, and 10, 10 and 3 of 400 on 88 days, against 10. It does not become more common. Still excluded, where a fifth follows, is 5, 7 and 12 of 400 on 22 days, against 9 when the course is steady, and 9, 25 and 23 of 400 on 88 days, against 9. The means fall as the correlation falls. On 22 days the exclusion count rises past the steady count only at correlation 0.90.

## The gate

Fixed in the plan before the trial, and not moved. Primary cell: nearer than 1.2 km, the 22 days as they are, drawn error 0.68 m/s at 2 km. Open only if all three counts hold. They do not.

| Days | Nobody follows, a fifth still excluded | A fifth is there, still excluded | Found where nobody follows | Decides |
| ---: | ---: | ---: | ---: | --- |
| 22 | 56 | 9 | 22 | the gate, shut |
| 44 | 104 | 6 | 12 | nothing |
| 88 | 203 | 9 | 10 | nothing |
| 36, no range cut | 2 | 1 | 3 | nothing |

Copying the days raises the exclusion where nobody follows from 56 to 104 to 203, and the exclusion where a fifth is there stays at 9, 6 and 9. The estimate moves by the share that is already in the rows. The 88 copied days still fall short of 320, and those days were not going to open the gate in any case. On the 36 days with no range cut, 364 of 400 studies where nobody follows have no interval.

There is no score command. An open gate would have said only that a later plan to score the 539 near forecasts could be written. This gate did not open.

## The cells

Four hundred studies in each cell. The mean is the point estimate at the nominal error equal to the drawn error. "Fifth" is the verdict on an asked share of 0.2, out of 400. Each cell in [trial.txt](trial.txt) also prints the same three verdicts for a tenth and for two fifths. Cut 1.2 km is `cut 1200` in the file: the mean of the companion's past-minute ranges is strictly under 1,200 m. Cut 1 km is `cut 1000`. Cut "none" is `cut 0`, every forecast of the test seasons. A blank correlation means the shared course is one level for the whole recording, as in T-5622.

The known-answer checks in [check.txt](check.txt) all pass. On the expected products the estimate returns the planted share to twelve decimals, at each drawn error. The import check repeats the first cell of T-5622: a fifth still excluded in 88 of 400, truth 0.4875, cover 359 of 400.

Nearer than 1.2 km, the 22 days as they are. The first row is the gate's null world. The third row is the gate's world with a fifth.

| Cut | Days | Error | Planted | Undefined | Found | Mean | Fifth still | Fifth cannot | Fifth hidden |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.2 km | 22 | 0.68 | 0.0 | 111 | 22 | -0.0284 | 56 | 116 | 228 |
| 1.2 km | 22 | 0.68 | 0.1 | 113 | 44 | +0.0673 | 27 | 116 | 257 |
| 1.2 km | 22 | 0.68 | 0.2 | 116 | 67 | +0.1745 | 9 | 117 | 274 |
| 1.2 km | 22 | 0.68 | 0.4 | 130 | 137 | +0.3626 | 0 | 130 | 270 |
| 1.2 km | 22 | 0.57 | 0.0 | 113 | 16 | -0.0282 | 47 | 124 | 229 |
| 1.2 km | 22 | 0.57 | 0.1 | 104 | 35 | +0.0713 | 17 | 107 | 276 |
| 1.2 km | 22 | 0.57 | 0.2 | 118 | 78 | +0.1735 | 5 | 118 | 277 |
| 1.2 km | 22 | 0.57 | 0.4 | 105 | 156 | +0.3791 | 1 | 105 | 294 |
| 1.2 km | 22 | 0.81 | 0.0 | 121 | 20 | -0.0210 | 52 | 125 | 223 |
| 1.2 km | 22 | 0.81 | 0.1 | 120 | 38 | +0.0697 | 21 | 122 | 257 |
| 1.2 km | 22 | 0.81 | 0.2 | 113 | 60 | +0.1596 | 10 | 115 | 275 |
| 1.2 km | 22 | 0.81 | 0.4 | 124 | 123 | +0.3685 | 1 | 124 | 275 |

The same forecasts with each day copied, drawn as a new day. These rows decide nothing.

| Cut | Days | Error | Planted | Undefined | Found | Mean | Fifth still | Fifth cannot | Fifth hidden |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.2 km | 44 | 0.68 | 0.0 | 22 | 12 | -0.0045 | 104 | 40 | 256 |
| 1.2 km | 44 | 0.68 | 0.1 | 11 | 47 | +0.0839 | 51 | 20 | 329 |
| 1.2 km | 44 | 0.68 | 0.2 | 16 | 104 | +0.1956 | 6 | 18 | 376 |
| 1.2 km | 44 | 0.68 | 0.4 | 12 | 247 | +0.3896 | 0 | 13 | 387 |
| 1.2 km | 44 | 0.57 | 0.0 | 6 | 12 | -0.0124 | 125 | 23 | 252 |
| 1.2 km | 44 | 0.57 | 0.1 | 10 | 46 | +0.0919 | 43 | 18 | 339 |
| 1.2 km | 44 | 0.57 | 0.2 | 12 | 117 | +0.1772 | 14 | 17 | 369 |
| 1.2 km | 44 | 0.57 | 0.4 | 11 | 277 | +0.3948 | 0 | 11 | 389 |
| 1.2 km | 44 | 0.81 | 0.0 | 19 | 20 | -0.0191 | 119 | 29 | 252 |
| 1.2 km | 44 | 0.81 | 0.1 | 16 | 42 | +0.0899 | 34 | 22 | 344 |
| 1.2 km | 44 | 0.81 | 0.2 | 16 | 100 | +0.1845 | 10 | 17 | 373 |
| 1.2 km | 44 | 0.81 | 0.4 | 12 | 230 | +0.3969 | 0 | 12 | 388 |
| 1.2 km | 88 | 0.68 | 0.0 | 0 | 10 | -0.0066 | 203 | 18 | 179 |
| 1.2 km | 88 | 0.68 | 0.1 | 0 | 73 | +0.0978 | 68 | 15 | 317 |
| 1.2 km | 88 | 0.68 | 0.2 | 1 | 170 | +0.1975 | 9 | 4 | 387 |
| 1.2 km | 88 | 0.68 | 0.4 | 0 | 349 | +0.3960 | 0 | 0 | 400 |
| 1.2 km | 88 | 0.57 | 0.0 | 0 | 15 | -0.0055 | 225 | 16 | 159 |
| 1.2 km | 88 | 0.57 | 0.1 | 0 | 75 | +0.0949 | 62 | 15 | 323 |
| 1.2 km | 88 | 0.57 | 0.2 | 0 | 199 | +0.1992 | 7 | 4 | 389 |
| 1.2 km | 88 | 0.57 | 0.4 | 0 | 359 | +0.3916 | 0 | 0 | 400 |
| 1.2 km | 88 | 0.81 | 0.0 | 0 | 8 | -0.0054 | 183 | 15 | 202 |
| 1.2 km | 88 | 0.81 | 0.1 | 1 | 63 | +0.0848 | 69 | 19 | 312 |
| 1.2 km | 88 | 0.81 | 0.2 | 0 | 146 | +0.1960 | 5 | 4 | 391 |
| 1.2 km | 88 | 0.81 | 0.4 | 0 | 324 | +0.3909 | 0 | 0 | 400 |

Nearer than 1 km. These cells decide nothing.

| Cut | Days | Error | Planted | Undefined | Found | Mean | Fifth still | Fifth cannot | Fifth hidden |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 km | 21 | 0.68 | 0.0 | 160 | 13 | -0.0349 | 31 | 162 | 207 |
| 1 km | 21 | 0.68 | 0.1 | 182 | 32 | +0.0704 | 8 | 182 | 210 |
| 1 km | 21 | 0.68 | 0.2 | 158 | 61 | +0.1824 | 8 | 159 | 233 |
| 1 km | 21 | 0.68 | 0.4 | 179 | 107 | +0.3396 | 3 | 179 | 218 |
| 1 km | 21 | 0.57 | 0.0 | 172 | 8 | -0.0460 | 31 | 173 | 196 |
| 1 km | 21 | 0.57 | 0.1 | 186 | 35 | +0.0728 | 14 | 187 | 199 |
| 1 km | 21 | 0.57 | 0.2 | 167 | 66 | +0.1686 | 4 | 168 | 228 |
| 1 km | 21 | 0.57 | 0.4 | 168 | 122 | +0.3964 | 0 | 168 | 232 |
| 1 km | 21 | 0.81 | 0.0 | 175 | 10 | -0.0446 | 31 | 178 | 191 |
| 1 km | 21 | 0.81 | 0.1 | 196 | 24 | +0.0526 | 8 | 197 | 195 |
| 1 km | 21 | 0.81 | 0.2 | 178 | 51 | +0.1687 | 6 | 178 | 216 |
| 1 km | 21 | 0.81 | 0.4 | 195 | 82 | +0.3527 | 0 | 195 | 205 |
| 1 km | 42 | 0.68 | 0.0 | 27 | 17 | -0.0153 | 101 | 34 | 265 |
| 1 km | 42 | 0.68 | 0.1 | 53 | 40 | +0.0840 | 25 | 57 | 318 |
| 1 km | 42 | 0.68 | 0.2 | 30 | 87 | +0.1857 | 12 | 32 | 356 |
| 1 km | 42 | 0.68 | 0.4 | 37 | 200 | +0.3736 | 0 | 37 | 363 |
| 1 km | 42 | 0.57 | 0.0 | 37 | 10 | -0.0219 | 102 | 48 | 250 |
| 1 km | 42 | 0.57 | 0.1 | 26 | 49 | +0.0804 | 39 | 31 | 330 |
| 1 km | 42 | 0.57 | 0.2 | 31 | 80 | +0.1730 | 12 | 31 | 357 |
| 1 km | 42 | 0.57 | 0.4 | 33 | 206 | +0.3757 | 0 | 33 | 367 |
| 1 km | 42 | 0.81 | 0.0 | 47 | 6 | -0.0462 | 94 | 50 | 256 |
| 1 km | 42 | 0.81 | 0.1 | 54 | 27 | +0.0600 | 42 | 57 | 301 |
| 1 km | 42 | 0.81 | 0.2 | 55 | 89 | +0.1776 | 8 | 58 | 334 |
| 1 km | 42 | 0.81 | 0.4 | 42 | 192 | +0.3995 | 0 | 42 | 358 |
| 1 km | 84 | 0.68 | 0.0 | 2 | 8 | -0.0194 | 184 | 16 | 200 |
| 1 km | 84 | 0.68 | 0.1 | 0 | 52 | +0.0854 | 63 | 9 | 328 |
| 1 km | 84 | 0.68 | 0.2 | 0 | 137 | +0.1907 | 7 | 0 | 393 |
| 1 km | 84 | 0.68 | 0.4 | 1 | 311 | +0.3879 | 0 | 1 | 399 |
| 1 km | 84 | 0.57 | 0.0 | 1 | 15 | +0.0064 | 166 | 14 | 220 |
| 1 km | 84 | 0.57 | 0.1 | 0 | 64 | +0.0925 | 67 | 8 | 325 |
| 1 km | 84 | 0.57 | 0.2 | 0 | 158 | +0.1968 | 6 | 2 | 392 |
| 1 km | 84 | 0.57 | 0.4 | 0 | 315 | +0.3839 | 0 | 0 | 400 |
| 1 km | 84 | 0.81 | 0.0 | 1 | 8 | -0.0201 | 162 | 13 | 225 |
| 1 km | 84 | 0.81 | 0.1 | 1 | 47 | +0.0791 | 55 | 15 | 330 |
| 1 km | 84 | 0.81 | 0.2 | 1 | 108 | +0.1855 | 12 | 5 | 383 |
| 1 km | 84 | 0.81 | 0.4 | 3 | 280 | +0.3854 | 0 | 3 | 397 |

Every test-season forecast, no range cut, 3,353 forecasts on 36 days. These cells decide nothing. At drawn error 0.57 the mean printed at nominal error 0.81 is -1.3558, +0.7528, +1.4224 and +2.9227 across the four planted shares. These means measure nothing: at that nominal error the gap under the ratio is close to zero in many studies, and a ratio over a gap near zero can take any size. `trial.txt` counts the studies with no point only at the drawn error, so it does not say over how many studies these four means run. Two cells have a point missing at the drawn error: 1 of 400 at planted 0.1 with drawn error 0.81, and 3 of 400 at planted 0.2 with drawn error 0.81. Every other cell in the trial has none missing. The means skip the missing studies.

| Cut | Days | Error | Planted | Undefined | Found | Mean | Fifth still | Fifth cannot | Fifth hidden |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| none | 36 | 0.68 | 0.0 | 364 | 3 | -0.0090 | 2 | 372 | 26 |
| none | 36 | 0.68 | 0.1 | 371 | 4 | +0.0862 | 1 | 372 | 27 |
| none | 36 | 0.68 | 0.2 | 375 | 6 | +0.1833 | 1 | 377 | 22 |
| none | 36 | 0.68 | 0.4 | 379 | 13 | +0.4306 | 0 | 379 | 21 |
| none | 36 | 0.57 | 0.0 | 397 | 0 | +0.0013 | 0 | 398 | 2 |
| none | 36 | 0.57 | 0.1 | 397 | 1 | +0.0903 | 0 | 397 | 3 |
| none | 36 | 0.57 | 0.2 | 399 | 1 | +0.1957 | 0 | 399 | 1 |
| none | 36 | 0.57 | 0.4 | 396 | 4 | +0.4130 | 0 | 396 | 4 |
| none | 36 | 0.81 | 0.0 | 284 | 9 | -0.0613 | 26 | 304 | 70 |
| none | 36 | 0.81 | 0.1 | 299 | 15 | +0.0619 | 3 | 307 | 90 |
| none | 36 | 0.81 | 0.2 | 297 | 31 | +0.1877 | 3 | 299 | 98 |
| none | 36 | 0.81 | 0.4 | 312 | 57 | +0.4654 | 0 | 315 | 85 |

The shared course fades. Primary layout, drawn error 0.68 only, on 22 days and on 88 copied days. The correlation is between one minute and the next. These cells decide nothing.

| Days | phi | Planted | Undefined | Found | Mean | Fifth still | Fifth cannot | Fifth hidden |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 22 | 0.99 | 0.0 | 106 | 10 | -0.0391 | 52 | 116 | 232 |
| 22 | 0.99 | 0.2 | 107 | 66 | +0.1736 | 5 | 109 | 286 |
| 22 | 0.95 | 0.0 | 100 | 9 | -0.0565 | 68 | 107 | 225 |
| 22 | 0.95 | 0.2 | 115 | 55 | +0.1457 | 7 | 115 | 278 |
| 22 | 0.90 | 0.0 | 111 | 11 | -0.0842 | 65 | 122 | 213 |
| 22 | 0.90 | 0.2 | 101 | 54 | +0.1217 | 12 | 104 | 284 |
| 88 | 0.99 | 0.0 | 0 | 10 | -0.0068 | 206 | 25 | 169 |
| 88 | 0.99 | 0.2 | 0 | 165 | +0.1924 | 9 | 7 | 384 |
| 88 | 0.95 | 0.0 | 0 | 10 | -0.0275 | 235 | 8 | 157 |
| 88 | 0.95 | 0.2 | 1 | 130 | +0.1660 | 25 | 5 | 370 |
| 88 | 0.90 | 0.0 | 0 | 3 | -0.0501 | 250 | 23 | 127 |
| 88 | 0.90 | 0.2 | 0 | 113 | +0.1496 | 23 | 6 | 371 |

## Counted again

Added by the supervisor after the trial was read. [`recount.py`](recount.py) does not import `share.py`. It takes the rows, the made-up speeds and the planted follower from `near.py`, in the trial's order of random numbers, and writes the estimate, the redraw of days and the verdicts again from the plan. All six cells come out the same, count for count. They are the first three rows of the gate table: 22, 44 and 88 days. The row with no range cut was not counted again. [Output](recount.txt).

| Days | World | No interval | A fifth still excluded | Found | Mean of the estimate |
| ---: | --- | ---: | ---: | ---: | ---: |
| 22 | nobody follows | 111 | 56 | 22 | -0.0284 |
| 22 | a fifth follows | 116 | 9 | 67 | +0.1745 |
| 44 | nobody follows | 22 | 104 | 12 | -0.0045 |
| 44 | a fifth follows | 16 | 6 | 104 | +0.1956 |
| 88 | nobody follows | 0 | 203 | 10 | -0.0066 |
| 88 | a fifth follows | 1 | 9 | 170 | +0.1975 |

Each count is of 400 studies. Two things in this table are not in the lead. A fifth that is there is found in 67 of 400 studies on the 22 days and in 170 of 400 on 88, so the estimate is as weak at finding a follower as at excluding one. And on 22 days the estimate sits about 0.03 below the planted share in all four worlds of the centred check. On 44 days it is within 0.02 in all four and on 88 days within 0.01: a ratio of two noisy sums leans down when the days are few. The plan did not predict that lean.

## What assumption A means for a later claim

Assumption A is the steadiness the estimate needs. Where nobody follows, and the shared course is as steady over the next minutes as over the past minute, the companion's past is tied to the whale's future exactly as it is tied to the whale's past, and the top of the ratio is zero on average. The ratio itself is then near zero and not exactly on it: on 22 days its mean is -0.028, because the same noisy sum sits above and below the line. The made-up world of T-5622 is built that way: one level per whale, one level per recording, fresh noise each minute. It is an assumption about real whales. If the shared course fades, the future agreement falls, and the estimate is pushed down with nobody following.

An exclusion leans on that assumption. In the fading world the estimate sits lower, and a fifth that is there is called still excluded more often once the fade is strong: 12 of 400 on the 22 days at correlation 0.90, and 25 and 23 of 400 on the 88 days at 0.95 and 0.90, against 9 when the course is steady.

Found does not get the same help from a fade. All three counts are below the steady baseline on the 22 days, though they do not decrease at every step: 10, 9 and 11 of 400 on the 22 days, against 22 with a steady course, and 10, 10 and 3 of 400 on the 88 days. The steady 22 days already find a follower in 22 of 400 studies where nobody follows, over the cap of 20. A "found" claim on these rows is not one the gate would have carried.

A shared cue that reaches the companion first would push the estimate the other way. No passive record can tell that from following. This trial does not build that world.

## What should come next

The counts support leaving the 539 near forecasts unscored. The gate is shut: a fifth is still excluded in 56 of 400 studies where nobody follows, short of 320, and a follower is found in 22 of 400 where nobody follows, over the cap of 20. Copying the days to 88, which decides nothing, raises the first of those counts only to 203. On the whole test layout a fifth is still excluded in 2 of 400, and 364 of 400 studies have no interval. A plan to score these forecasts with this estimate is not supported. A later plan with a different design would have to say that an exclusion leans on assumption A, because a fading course pushes the estimate down, and that a "found" claim does not get that push. This study has no score command. An open gate would not have licensed a score here.

## What this cannot show

It cannot show what real whales do. Every speed that enters the estimate is made up. The real rows are used to say which minutes, ranges, bearings and days exist. Building those rows reads the committed forecast tables, so the windows of real speeds are formed, as in T-5622. The real outcome fields are dropped before any study. No product of a real later speed with a companion is formed, and the estimate is never computed on the real speeds.

"Excluded" here refers to a common share for the next two minutes of sideways speed, as simulated. If shares vary across forecasts the estimate need not recover their average. For example, take two equally weighted forecasts without measurement error. Let the companion speeds be 1 and 1, and let the whale keep its past speeds of 0 and 1.5 unless it follows. Shares of 0 and 0.4 give future speeds of 0 and 1.3. The two contributions to the gap are 1 and −0.5 before averaging. The ratio is (1.3 − 1.5) / (2 − 1.5) = −0.4 even though the mean share is +0.2.

An exclusion would concern the two-minute window. It would not be a turn in one minute, and it would not say that one whale heard the other. Two whales each 1.2 km from the recorder are not known to be near each other: the cut is the companion's range from the recorder.

Copied days are the same geometry again. The 1 km cut decides nothing. The whole test layout decides nothing. The made-up speeds are independent of the kept bearings, as in T-5622. The course variances were fitted there to the development season's turned product, not to the near subset. The three correlations are a ruler for assumption A, not a measurement of how fast a real shared course fades. Days between 22 and 88, other than the copied 44, were not tried.

## How to repeat it

From the repository root. One process. No network and no package install.

```sh
python3 -I -B experiments/follower-share/share.py check
python3 -I -B experiments/follower-share/share.py trial
python3 -I -B experiments/follower-share/test_share.py
python3 -I -B experiments/follower-share/recount.py | diff experiments/follower-share/recount.txt -
```

`check` writes [check.txt](check.txt), 23 lines, each ending in `PASS`. `trial` writes that file again and, only if every line passes, [trial.txt](trial.txt), 404 lines. `GATE open no` is line 395; three `DAYS` lines and six `FADE` lines follow it. If a check line fails, the trial prints `trial refused: a check fails` and writes no `trial.txt`. This trial took 111 seconds. The tests use made-up arrays and do not read the gzip tables. The program reads the committed forecast tables through [near.py](../near-follower/near.py), which reads [forecast.py](../forecast/forecast.py). It reads no sound and no click list.

## Credits

T-2331, the forecast and its rule, is the work of @abarsegov. T-5544, the bearing error and the true-gap rule, is the work of @rashevskiivv. Click lists and minute tables are the work of @lemonleks. The recordings are the ADEON bottom-lander archive, University of New Hampshire, JASCO Applied Sciences and NOAA NCEI. This study reads the committed forecast tables and those programs. It reads no sound and no click list.
