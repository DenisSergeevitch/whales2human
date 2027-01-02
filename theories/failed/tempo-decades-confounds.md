# Pacific −4%/decade tempo trend is not shown within `GAL` (too few repeat visits elsewhere); Dominica within-unit trend not shown over 2005–2016

**Verdict:** Not shown / inconclusive (extends [T-1421](../current/tempo-decades.md)'s stated limits; retires no T-1421 claim). [T-1421](../current/tempo-decades.md) judged multi-decade tempo creep "Not shown" overall (`p = .14`) while noting a `−4.4%/decade` (`p = .037`) Pacific lead across 60 clan-years and flagging two confounds: Pacific clans were sampled in different regions in different decades, and Dominica year-to-year swings mix different social units. On [S02](../../SOURCES.md#s02-pacific-codas), all 106 qualifying `(clan, loc, coda_type)` panels (`400` of `1,530` panel-years) and all 5 `(clan, loc)` panels (`22` clan-years) come from a **single location (`GAL`)**, with too few repeat visits elsewhere. Within `GAL`, shortening is not shown (`+1.28%/decade`, `p = 0.295` on 106 panels, corrected to `0.397` on 27 December 2026; `p = 0.715`, OLS 95% CI `−5.17%` to `+8.18%` [t-interval `−5.7%` to `+8.8%`] on the 5 clan-place panels, which does not exclude `−4%`), and leaving `loc` out on those same `GAL` rows gives the identical `+1.28%/decade` — so the sign difference relative to the full Pacific reflects restricting to `GAL` (400 of 1,530 panel-years) rather than controlling across multiple regions. Within known social `Unit`s in [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` (`8,106` kept codas, `2005–2016`), shortening is also **not shown / inconclusive** (`1+1+3` `+13.28%/decade`, 95% CI `[−5.91%, +36.38%]`, `p = 0.184`, 22 unit-years; `(Unit, CodaType)` `+13.27%/decade`, 43 panels, 165 panel-years, corrected `p = 0.079`).

2026-12-23 · exploratory (reanalysis on reused S02 and S01) · @lebedevilya · [#1854](https://github.com/DenisSergeevitch/whales2human/pull/1854) · [Plan](../../experiments/tempo-decades-confounds/plan.md) frozen in `6b6cab0b7` before scoring · [Score](../../experiments/tempo-decades-confounds/score.py) · [Check](../../experiments/tempo-decades-confounds/check.py)

## Corrected 27 December 2026: call types of one year are not independent

@lebedevilya with an AI agent · [#4033](https://github.com/DenisSergeevitch/whales2human/pull/4033) · added after the results were known · [Plan](../../experiments/tempo-decades-confounds/shared-year-plan.md) · [Program](../../experiments/tempo-decades-confounds/shared_year.py) · [Output](../../experiments/tempo-decades-confounds/shared-year.txt) · [Second count](../../experiments/tempo-decades-confounds/check_shared_year.py)

**The verdict stays "not shown". The small p values in the tables below were too small.** Our shuffle put the years in random order separately for every call type. Types recorded in one year share the same whales, days and equipment, so one odd year was counted once per type. Now each clan or unit gets one new order of years, and all its types follow it. No slope changes. Rows with one series per clan or unit had no such fault: they move only by the noise of the shuffles.

| Row with several types | Change per decade | p, old → shared years | p by medians, old → shared years | 95% interval, old → clustered by clan-year or unit-year | Orders without a trend that pass the old 5% limit |
| --- | ---: | --- | --- | --- | ---: |
| Pacific clan, type | −3.04% | .001 → .019 | .001 → .027 | −4.31 to −1.75 → −5.56 to −0.45 | 30.9% |
| Pacific clan, place, type (`GAL` only), with or without place | +1.28% | .295 → .397 | .303 → .379 | −0.78 to +3.38 → −2.08 to +4.75 | 9.7% |
| Pacific from 2000: clan, type | −4.02% | .011 → .227 | .036 → .296 | −7.20 to −0.73 → −8.43 to +0.60 | 35.3% |
| Pacific from 2000: clan, place, type | −6.99% | .314 → .667 | .413 → .667 | −19.47 to +7.44 → −47.38 to +64.40 | 0 of 6 |
| Dominica unit, type | +13.27% | .005 → .079 | .005 → .036 | +3.86 to +23.54 → −4.22 to +33.96 | 19.3% |

- **After 2000 no Pacific trend is shown.** The old p of .011 came from the fault. The planned interval holds zero and agrees with p = .227. A narrower, less cautious form (1.96, no allowance for the 145 series, added after our first run) gives −7.74 to −0.15 and leaves out zero, so it disagrees with both. We claim no trend.
- **Dominica: no slowing is shown.** Medians give p .036, but means give .079 and the interval holds zero.
- **All Pacific places together: by the rule of our plan this row counts as a trend** to shorter calls (p .019 by means, .027 by medians, interval −5.56 to −0.45). We do not take it as support for a real change. It does not control for place. Clans taken whole do not show it (p .073 by means, .420 by medians). It reuses the catalogue of the lead in [T-1421](../current/tempo-decades.md). It is also one of ten rows.
- **Few years, few orders.** The row of one clan and one place after 2000 has three years, so only six orders. Its p cannot fall below .167, and it could never have shown a trend. The planned run that chooses the series again on each draw lets in a second place of the same clan (`JPN_Og`, 2006 to 2008), so there are 720 orders. It gives p .339, and .388 by medians: no trend either. Within larger rows, clan `PALI` after 2000 and unit `N` have six orders each, and in the unit row of `1+1+3` so do `N` and `U`. The other rows have from 40,320 orders (Dominica `1+1+3` pooled) to 2.9 × 10³⁸, enough for a small p. But many orders do not make many years: the `GAL` rows rest on 22 clan-years, the last row on 26 unit-years.
- **What no shuffle repairs.** It is fair only if the years could have come in any order. The same whales or the same recorder in neighbouring years break that. Clans recorded in one year may also share equipment. One order of calendar years for all clans or units gives p .009, .101, .368, .667 and .079 for the five rows, and the same reading.

The Pacific series of [T-1421](../current/tempo-decades.md) does not have this fault: its program averages all calls of a clan and year into one value before it shuffles. Its two joint tests over five series (D1 p .14, D2 p .065) do shuffle two Caribbean call types from the same recordings separately. We did not recompute them, as we do not have that table ([S28V](../../SOURCES.md#s28v-caribbean-repertoires)) here. Both were already "not shown".

## Test A · Pacific `S02` (`21,686` kept codas, `min >= 3` years and `>= 5`-year span)

First version. For rows with `coda_type` the p values and intervals here are too small or too narrow: see the [correction](#corrected-27-december-2026-call-types-of-one-year-are-not-independent).

| Panel definition | Panels | Panel-years | Years | Mean `% / decade` [OLS 95% CI] (perm `p`) | Median `% / decade` (perm `p`) | Leave-one-clan-out range |
| --- | ---: | ---: | --- | --- | --- | --- |
| `(clan)` | 7 | 60 | 1978–2017 | `−4.51%` `[−9.26%, +0.48%]` (`0.062`) | `−2.50%` (`0.411`) | `[−6.75%, −2.29%]` |
| `(clan, coda_type)` | 277 | 1,530 | 1978–2017 | `−3.04%` `[−4.31%, −1.75%]` (`0.001`) | `−2.91%` (`0.001`) | `[−3.54%, −2.47%]` |
| `(clan, loc)` (**`GAL` only**) | 5 | 22 | 1978–2014 | **`+1.28%`** `[−5.17%, +8.18%]` (`0.715`) | `+3.09%` (`0.556`) | `[−0.66%, +5.27%]` |
| **`(clan, loc, coda_type)` (`GAL` only)** | **106** | **400** | **1978–2014** | **`+1.28%` `[−0.78%, +3.38%]` (`0.295`)** | **`+1.31%` (`0.303`)** | **`[+0.11%, +5.73%]`** |
| Same `GAL` rows without `loc`: `(clan, coda_type)` | 106 | 400 | 1978–2014 | `+1.28%` `[−0.78%, +3.38%]` (`0.295`) | `+1.31%` (`0.303`) | `[+0.11%, +5.73%]` |
| Post-2000 `(clan, coda_type)` | 145 | 683 | 2000–2014 | `−4.02%` `[−7.20%, −0.73%]` (`0.011`) | `−3.58%` (`0.036`) | `[−4.58%, −2.17%]` |
| Post-2000 `(clan, loc, coda_type)` | 13 | 39 | 2000–2014 | `−6.99%` `[−19.47%, +7.44%]` (`0.314`) | `−5.93%` (`0.413`) | n/a (1 clan) |

Leave-one-clan-out on `GAL` `(clan, loc, coda_type)`: `FP +0.77%`, `PO +1.35%`, `REG +0.87%`, `RI +0.11%`, `SH +5.73%`. Because every qualifying `(clan, loc)` and `(clan, loc, coda_type)` panel is from `GAL`, the same-row comparison without `loc` is identical (`+1.28%`); `S02` lacks enough repeat multi-year visits outside `GAL` to separate region confounding from `GAL`-specific variation, and the 5 `(clan, loc)` panels (22 clan-years, `t`-interval `−5.7%` to `+8.8%`) do not exclude `−4%/decade`.

## Test B · Dominica `S01/DominicaCodas.csv` (`8,106` kept codas, `min >= 3` years and `>= 4`-year span)

First version. The p values and the interval of the last row are corrected [above](#corrected-27-december-2026-call-types-of-one-year-are-not-independent).

| Panel definition | Panels | Panel-years | Years | Mean `% / decade` [OLS 95% CI] (perm `p`) | Median `% / decade` (perm `p`) | Leave-one-unit-out range |
| --- | ---: | ---: | --- | --- | --- | --- |
| `1+1+3` pooled | 1 | 8 | 2005–2016 | `+10.46%` `[−4.39%, +27.62%]` (`0.227`) | `+17.77%` (`0.238`) | n/a |
| **`(Unit)` on `1+1+3`** | **5** | **22** | **2005–2016** | **`+13.28%` `[−5.91%, +36.38%]` (`0.184`)** | **`+22.48%` (`0.099`)** | **`[+8.68%, +19.39%]`** |
| `(Unit, CodaType)` | 43 | 165 | 2005–2016 | `+13.27%` `[+3.86%, +23.54%]` (`0.005`) | `+15.19%` (`0.005`) | `[+6.02%, +19.79%]` |

Leave-one-unit-out on `(Unit)` for `1+1+3`: `A +11.47%`, `F +13.78%`, `J +13.42%`, `N +19.39%`, `U +8.68%`. On `(Unit, CodaType)`: `A +19.79%`, `F +6.02%`, `J +18.75%`, `N +12.48%`, `U +10.64%`.

## Corrected after review

- **Dominica `dd-mm-yyyy` date parsing:** The initial version of `score.py` and `check.py` matched only `dd/mm/yyyy` and silently dropped 1,794 otherwise eligible `DominicaCodas.csv` rows formatted `dd-mm-yyyy` (all from 2014–2016; 1,585 eligible 2015 and 146 eligible 2016 codas used slashes and were kept from the start), yielding 6,312 kept codas, `+12.31%/dec` (`p = 0.237`, 19 unit-years) on `(Unit)` `1+1+3`, and `+21.09%/dec` (`p = 0.007`, 33 panels, 114 panel-years) on `(Unit, CodaType)`. Parsing both `dd/mm/yyyy` and `dd-mm-yyyy` restores all 8,106 codas and gives the corrected figures above.
- **Single Pacific location (`GAL`) & same-row comparison:** The initial write-up attributed the `+1.28%` Pacific slope to "controlling region" across Pacific locations. Review by [@DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/1854) showed all 106 primary panels and all 5 clan-place panels come from `GAL` alone, where leaving `loc` out yields the exact same `+1.28%`. The headline, verdict, and records were narrowed to "not shown within `GAL`; too few repeat visits elsewhere", with 95% CIs added.
- **Post-2000 verification:** Added explicit post-2000 slope assertions to `check.py` as promised in `plan.md`.

## Limits

- **Short span and no exclusion of −4%/decade:** On `DominicaCodas.csv` (`2005–2016`, 11 years — shorter than T-1421's ~20-year requirement), `+13.28%/decade` (`[−5.91%, +36.38%]`, `p = 0.184`) is a nonsignificant test against zero and does **not** exclude a `−4%/decade` shortening.
- **Independent-panel permutation & OLS CIs ignore within-year correlation across coda types:** Permuting years independently per `(clan, coda_type)` or `(Unit, CodaType)` panel (and computing OLS CIs assuming independent panel-years) is anti-conservative when multiple coda types co-vary in the same year. That means Test B's `p = 0.005` on `(Unit, CodaType)` should **not** be read as evidence of a true `+13%/decade` slowing over 11 years. *Corrected 27 December 2026:* this holds for the rows with `coda_type` in Test A too, and the [corrected values](#corrected-27-december-2026-call-types-of-one-year-are-not-independent) are now given.
- **Reused catalogues:** Both `S02` and `S01` have been used across prior analyses here; testing a multi-decade drift still requires long-running digital recordings of the same units/regions, as noted in [T-1421](../current/tempo-decades.md).
