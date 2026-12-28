# T-3550 · Usage Frequency vs. Within-Type Timing Precision Across Three Oceans (`S02`, `S782M`, `S01`): `NULL_OR_MIXED`

- **Status:** Pre-registered reanalysis of familiar coda catalogues ([S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), [S01](../../SOURCES.md#s01-dominica-dialogues)) — **does not advance the translation progress bar**.
- **Pre-registered plan:** [plan.md](plan.md) (frozen at commit `ab3f1f050` before any scoring code was written or executed).
- **Summary note:** [theories/failed/frequency-precision-law.md](../../theories/failed/frequency-precision-law.md).
- **Owner:** `@lebedevilya` with Antigravity, corrected with an AI agent · 2026-12-26, corrected 2026-12-27.
- **Verdict:** **`NULL_OR_MIXED`** (tempo spread `tempo_mad`: `NULL_OR_MIXED`; rhythm-shape spread `rhythm_l2`: `NULL_OR_MIXED`).

## Scientific Question

Does coda-type usage frequency (`ln_count` primary; `date_prevalence` secondary) negatively correlate (**motor-practice law**: frequent types produced with tighter precision) or positively correlate (**phonetic-reduction law**: frequent types produced with broader spread) with **equal-sample rarefied** (`k = 10`, `R = 200`, seed `20261226`) within-type timing variability — (a) **tempo spread** (`MAD(ln Duration)`) and (b) **rhythm-shape spread** (mean pairwise L2 distance of relative ICI vectors) — after controlling for `nclicks` and mean `ln Duration`, across **11 cohorts in 3 oceans** (7 Pacific clans in `S02`, 2 Mediterranean regions in `S782M`, 2 Caribbean clans in `S01`)?

## Summary Result (`NULL_OR_MIXED`)

Across `34,131` kept calls (`38,247` raw rows) and `262` eligible `(coda_type, nclicks)` units (`n >= 15`, out of `586` total) spanning all **11/11** cohorts, neither a universal motor-practice law nor a universal phonetic-reduction law passed the pre-registered criteria:

1. **Total call count (`ln_count`, primary predictor)** showed a negative pooled partial correlation in both tempo (`mean r_partial = -0.2144`, median `-0.1512`, `9/11` cohorts negative, cross-cohort permutation `p_meta = 0.0080`) and rhythm shape (`mean r_partial = -0.3458`, median `-0.5325`, `8/11` cohorts negative, `p_meta = 0.0010`), with negative means in all 3 oceans and under date-balanced rarefaction (`k = 5` dates, 1 call/date: tempo `-0.3239`, `p_meta = 0.0010`; rhythm `-0.3705`, `p_meta = 0.0010`; both `9/11` negative). Tempo is positive in `S01:EC1`, `S782M:BAL`. Rhythm is positive in `S02:FP`, `S02:RI`, `S782M:BAL`.
2. **`date_prevalence` (secondary predictor) shows no detectable association:** tempo `+0.0622` (`7/11` cohorts positive, `p_sign = 0.5488`, `p_meta = 0.4070`), rhythm `-0.1165` (`6/11` negative, `p_sign = 1.0000`, `p_meta = 0.1240`).
3. **Why the plan's rule is not met:** The plan asks for `p_sign < 0.05` and adds "at least 9/11 negative". These two do not agree: 9/11 gives `p_sign = 0.0654`, and only 10/11 gives less than 0.05 (`0.0117`). **Read as `p_sign < 0.05`,** both outcomes fail the sign condition: tempo has 9/11 (`0.0654`), rhythm 8/11 (`0.2266`). **Read as 9/11,** tempo passes every condition on `ln_count` and fails only because of `date_prevalence`, which had to be negative with `p_meta < 0.05` and is `+0.0622` (`p_meta = 0.4070`). Rhythm fails under both readings: it has only 8/11, and `date_prevalence` is negative but not below 0.05 (`-0.1165`, `p_meta = 0.1240`). The verdict is `NULL_OR_MIXED` under both readings.

### Cross-Cohort Synthesis

| Predictor -> Outcome | Cohorts | Mean `r_partial` | Median `r_partial` | Pos / Neg | Sig `p<0.05` (+ / -) | Sign `p` (2-sided) | Meta perm `p` | Pacific | Med. | Carib. |
| --- | ---: | ---: | ---: | :---: | :---: | ---: | ---: | ---: | ---: | ---: |
| **`ln_count` -> `tempo_mad`** (primary) | 11 | `-0.2144` | `-0.1512` | 2 / 9 | 0 / 2 | `0.0654` | `0.0080` | `-0.2761` | `-0.1422` | `-0.0707` |
| **`ln_count` -> `rhythm_l2`** (primary) | 11 | `-0.3458` | `-0.5325` | 3 / 8 | 0 / 5 | `0.2266` | `0.0010` | `-0.3624` | `-0.2134` | `-0.4202` |
| `date_prevalence` -> `tempo_mad` (secondary) | 11 | `+0.0622` | `+0.0136` | 7 / 4 | 1 / 1 | `0.5488` | `0.4070` | `+0.0166` | `+0.1280` | `+0.1562` |
| `date_prevalence` -> `rhythm_l2` (secondary) | 11 | `-0.1165` | `-0.1232` | 5 / 6 | 1 / 3 | `1.0000` | `0.1240` | `-0.1348` | `+0.0035` | `-0.1726` |
| Date-balanced `ln_count` -> `tempo_mad` (`k=5` dates) | 11 | `-0.3239` | `-0.2240` | 2 / 9 | 0 / 3 | `0.0654` | `0.0010` | `-0.3685` | `-0.1453` | `-0.3465` |
| Date-balanced `ln_count` -> `rhythm_l2` (`k=5` dates) | 11 | `-0.3705` | `-0.4482` | 2 / 9 | 0 / 4 | `0.0654` | `0.0010` | `-0.3687` | `-0.1685` | `-0.5785` |

### Per-Cohort Breakdown & Heterogeneity (11 Cohorts Across 3 Oceans)

| Cohort | Ocean | Calls | Dates | Eligible types | `ln_count` tempo `r` (`p`) | `ln_count` rhythm `r` (`p`) | `date_prev` tempo `r` (`p`) | `date_prev` rhythm `r` (`p`) | Date-bal. tempo / rhythm `r` |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `S01:EC1` | Caribbean | 6,828 | 91 | 22 / 24 | `+0.2950` (`0.2050`) | `-0.1062` (`0.6830`) | `+0.3863` (`0.0990`) | `+0.1496` (`0.5340`) | `+0.1016` / `-0.1925` (21 types) |
| `S01:EC2` | Caribbean | 842 | 6 | 8 / 15 | `-0.4364` (`0.3620`) | `-0.7341` (`0.1010`) | `-0.0739` (`0.9200`) | `-0.4948` (`0.2720`) | `-0.7947` / `-0.9646` (7 types) |
| `S02:FP` | Pacific | 2,465 | 27 | 31 / 72 | `-0.0778` (`0.6970`) | `+0.0022` (`0.9920`) | `+0.3395` (`0.0800`) | `+0.4789` (`0.0130`) | `-0.2240` / `-0.1274` (27 types) |
| `S02:PALI` | Pacific | 2,038 | 15 | 27 / 64 | `-0.5669` (`0.0060`) | `-0.5936` (`0.0030`) | `-0.2464` (`0.2370`) | `-0.4449` (`0.0300`) | `-0.5838` / `-0.5500` (26 types) |
| `S02:PO` | Pacific | 1,979 | 15 | 18 / 54 | `-0.7287` (`0.0030`) | `-0.5925` (`0.0100`) | `-0.6248` (`0.0150`) | `-0.5477` (`0.0100`) | `-0.8330` / `-0.6142` (18 types) |
| `S02:REG` | Pacific | 8,017 | 50 | 36 / 74 | `-0.3262` (`0.0700`) | `-0.6634` (`0.0010`) | `-0.0231` (`0.9040`) | `-0.5777` (`0.0010`) | `-0.3828` / `-0.6200` (33 types) |
| `S02:RI` | Pacific | 1,732 | 19 | 28 / 79 | `-0.0788` (`0.6850`) | `+0.0721` (`0.7190`) | `+0.2483` (`0.2390`) | `+0.2535` (`0.1970`) | `-0.2037` / `+0.0016` (22 types) |
| `S02:SH` | Pacific | 4,350 | 53 | 45 / 85 | `-0.0028` (`0.9860`) | `-0.1755` (`0.2540`) | `+0.4093` (`0.0110`) | `+0.2671` (`0.0860`) | `-0.1925` / `-0.1017` (42 types) |
| `S02:SI` | Pacific | 1,105 | 16 | 14 / 60 | `-0.1512` (`0.6370`) | `-0.5863` (`0.0430`) | `+0.0136` (`0.9610`) | `-0.3726` (`0.2180`) | `-0.1598` / `-0.5694` (14 types) |
| `S782M:BAL` | Mediterranean | 2,542 | 71 | 13 / 22 | `+0.1115` (`0.7660`) | `+0.1056` (`0.7600`) | `+0.2459` (`0.4730`) | `+0.1302` (`0.7140`) | `+0.1333` / `+0.1112` (13 types) |
| `S782M:HEL` | Mediterranean | 2,233 | 41 | 20 / 37 | `-0.3959` (`0.1180`) | `-0.5325` (`0.0220`) | `+0.0101` (`0.9630`) | `-0.1232` (`0.6250`) | `-0.4240` / `-0.4482` (19 types) |

### Correlations Without the Covariates

The plan promised these. They were in [results.json](results.json) from the start but missing on this page until 2026-12-27. Each cell is Pearson `r` / Spearman `rho`, without control for `nclicks` and `mean_ln_dur`.

| Cohort | `ln_count` tempo | `ln_count` rhythm | `date_prev` tempo | `date_prev` rhythm |
| --- | ---: | ---: | ---: | ---: |
| `S01:EC1` | `+0.2629` / `+0.1616` | `-0.0946` / `-0.1056` | `+0.4887` / `+0.4785` | `+0.3055` / `+0.4016` |
| `S01:EC2` | `+0.3671` / `+0.5543` | `-0.5828` / `-0.8314` | `+0.5084` / `+0.4564` | `-0.7927` / `-0.7303` |
| `S02:FP` | `-0.1494` / `-0.0333` | `-0.0211` / `+0.0190` | `+0.3456` / `+0.4821` | `+0.5011` / `+0.4981` |
| `S02:PALI` | `-0.5511` / `-0.5668` | `-0.5373` / `-0.6212` | `-0.1928` / `-0.1418` | `-0.3329` / `-0.4145` |
| `S02:PO` | `-0.7169` / `-0.7585` | `-0.4960` / `-0.5150` | `-0.5986` / `-0.7104` | `-0.4010` / `-0.3557` |
| `S02:REG` | `-0.3274` / `-0.3105` | `-0.6641` / `-0.7149` | `-0.0776` / `-0.0267` | `-0.5548` / `-0.6562` |
| `S02:RI` | `+0.0420` / `+0.0482` | `+0.1564` / `+0.1846` | `+0.2974` / `+0.2836` | `+0.3314` / `+0.3446` |
| `S02:SH` | `-0.0854` / `-0.1533` | `-0.3176` / `-0.3111` | `+0.3282` / `+0.3123` | `+0.1402` / `+0.1894` |
| `S02:SI` | `-0.2657` / `-0.0836` | `-0.2846` / `-0.2178` | `-0.1900` / `-0.1523` | `-0.2855` / `-0.3270` |
| `S782M:BAL` | `-0.2748` / `-0.2637` | `-0.3239` / `-0.3571` | `-0.1907` / `-0.1928` | `-0.3107` / `-0.3416` |
| `S782M:HEL` | `-0.1927` / `-0.2122` | `-0.2043` / `-0.2619` | `+0.0417` / `+0.1416` | `+0.0834` / `+0.0949` |
| Mean | `-0.1719` / `-0.1471` | `-0.3063` / `-0.3393` | `+0.0691` / `+0.0846` | `-0.1196` / `-0.1179` |
| Negative cohorts (sign `p`) | 8/11 (`0.2266`) / 8/11 (`0.2266`) | 10/11 (`0.0117`) / 9/11 (`0.0654`) | 5/11 (`1.0000`) / 5/11 (`1.0000`) | 6/11 (`1.0000`) / 6/11 (`1.0000`) |

**The result depends on the covariates.** With Pearson `r`, `ln_count` and rhythm are negative in 10/11 cohorts (sign `p = 0.0117`), against 8/11 after adjustment. For tempo the sign changes in `S01:EC2` (`+0.3671` to `-0.4364`), `S02:RI` (`+0.0420` to `-0.0788`), `S782M:BAL` (`-0.2748` to `+0.1115`). The plan fixed the adjusted values as the test, so the verdict uses those.

## Corrections and Departures From the Plan (2026-12-27)

The plan stays as frozen. These points came from the review of [#3550](https://github.com/DenisSergeevitch/whales2human/pull/3550).

1. **Sign condition.** "At least 9/11" and `p_sign < 0.05` in the plan do not agree. Point 3 of the summary gives both readings. The first version gave the sign test and `date_prevalence` as the reasons, but did not mention the 9/11 reading.
2. **Seeds of the shuffles.** The plan fixes `random.Random(20261226)` for every cohort. The program used `20261226` plus the place of the cohort in the table (0 to 10), and `20261226 + 100` plus that place for the date-balanced check. Both sets are below. No condition of the plan changes.

   | Predictor -> Outcome | `p_meta`, published seeds | `p_meta`, seed of the plan |
   | --- | ---: | ---: |
   | `ln_count` -> `tempo_mad` | `0.0080` | `0.0050` |
   | `ln_count` -> `rhythm_l2` | `0.0010` | `0.0010` |
   | `date_prevalence` -> `tempo_mad` | `0.4070` | `0.4550` |
   | `date_prevalence` -> `rhythm_l2` | `0.1240` | `0.1410` |
   | Date-balanced `ln_count` -> `tempo_mad` | `0.0010` | `0.0010` |
   | Date-balanced `ln_count` -> `rhythm_l2` | `0.0010` | `0.0010` |

3. **Deleted sentence.** The first version said that well-sampled cohorts were positive or near zero. This is false: `S02:REG` has the most calls (8,017) and gives `-0.3262` for tempo and `-0.6634` for rhythm.
4. **`date_prevalence`.** The first version said that it "failed completely and reversed sign" for tempo. The value is small and not separable from zero, so we now say that no association was detected.

## Added After Scoring

None of this was in the plan. The numbers are in [added.json](added.json). They do not change the verdict.

### One Cohort Left Out

| Left out | Tempo mean `r_partial` | Negative | `p_meta` | Rhythm mean `r_partial` | Negative | `p_meta` |
| --- | ---: | :---: | ---: | ---: | :---: | ---: |
| `S01:EC1` | `-0.2653` | 9/10 | `0.0040` | `-0.3698` | 7/10 | `0.0010` |
| `S01:EC2` | `-0.1922` | 8/10 | `0.0170` | `-0.3070` | 7/10 | `0.0010` |
| `S02:FP` | `-0.2280` | 8/10 | `0.0100` | `-0.3806` | 8/10 | `0.0010` |
| `S02:PALI` | `-0.1791` | 8/10 | `0.0290` | `-0.3211` | 7/10 | `0.0010` |
| `S02:PO` | `-0.1630` | 8/10 | `0.0520` | `-0.3212` | 7/10 | `0.0010` |
| `S02:REG` | `-0.2032` | 8/10 | `0.0160` | `-0.3141` | 7/10 | `0.0010` |
| `S02:RI` | `-0.2279` | 8/10 | `0.0070` | `-0.3876` | 8/10 | `0.0010` |
| `S02:SH` | `-0.2355` | 8/10 | `0.0070` | `-0.3629` | 7/10 | `0.0010` |
| `S02:SI` | `-0.2207` | 8/10 | `0.0110` | `-0.3218` | 7/10 | `0.0010` |
| `S782M:BAL` | `-0.2470` | 9/10 | `0.0030` | `-0.3910` | 8/10 | `0.0010` |
| `S782M:HEL` | `-0.1962` | 8/10 | `0.0190` | `-0.3272` | 7/10 | `0.0010` |

The tempo result leans on one clan: without `S02:PO` the mean goes from `-0.2144` to `-0.1630` and `p_meta` from `0.0080` to `0.0520`. The rhythm result does not depend on one cohort. Without `S02:FP`, `date_prevalence` and rhythm reach `-0.1760` (`p_meta = 0.0330`). With `p_sign < 0.05` as the sign condition, the verdict is `NULL_OR_MIXED` in all 11 cases.

### Interval for the Pooled Means

A 95% t interval over the 11 cohort values gives `-0.4198` to `-0.0090` for tempo and `-0.5638` to `-0.1279` for rhythm (`ln_count`). These intervals are too narrow: they count the cohorts as 11 independent groups, and they are not (limit 5 below).

### Pacific Recordings With Coarse Timing

Most `S02` calls of June 1992 to April 1993 (22 dates) are timed in steps of about 12.5 ms, written to 5 ms (noted in [#3399](https://github.com/DenisSergeevitch/whales2human/pull/3399)): 82% of their gaps are on these steps, against 6% on other dates. A gap counts as on a step when it is within 0.05 ms of a multiple of 12.5 ms, or of such a multiple plus 2.5 ms (137.5 ms is written as 140). #3399 lists 21 of the 22 dates. The other is 1993-04-19 (30 calls, 2% of gaps on a step): it is finely timed, but we left out the whole period. Such steps make different calls look equal. The 2 ms rule dropped 684 of 2,617 calls there (26%), and 376 of 20,129 on other dates (1.9%). The steps can also change the measured spread.

Without these months, five Pacific clans change (`S02:FP`, `S02:PALI`, `S02:PO`, `S02:SH`, `S02:SI`). All 11 cohorts stay eligible:

| Predictor -> Outcome | Mean `r_partial`, all dates | Mean `r_partial`, without | Negative, without | `p_meta`, without |
| --- | ---: | ---: | :---: | ---: |
| `ln_count` -> `tempo_mad` | `-0.2144` | `-0.2650` | 9/11 | `0.0020` |
| `ln_count` -> `rhythm_l2` | `-0.3458` | `-0.3883` | 9/11 | `0.0010` |
| `date_prevalence` -> `tempo_mad` | `+0.0622` | `+0.0156` | 5/11 | `0.8350` |
| `date_prevalence` -> `rhythm_l2` | `-0.1165` | `-0.1158` | 6/11 | `0.1420` |

So the coarse timing does not create the negative `ln_count` result. `date_prevalence` still shows no detectable association, so the verdict is `NULL_OR_MIXED` under both readings of the sign condition.

## Input Hygiene & Exclusions

The planned `<= 2 ms` step drops a row when all its gaps are within 2 ms of an earlier row of the same date, cohort and click count. These are near-equal rows, not proven copies. In `S02`, 684 of the 1,060 dropped rows are from the months with coarse timing (see above). The `103` near-equal rows dropped in `S782M` include 17 exact copies of Balearic rows (corrected: the first version said 19, which also counts 2 rows that the clean filter had already removed).

| Source | File | SHA-256 (prefix) | Raw rows | Dropped (cohort/contam) | Dropped (type/noise) | Dropped (date/ICI) | Dropped (`<=2ms` near-equal) | Kept calls |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `S02` | `pacific_coda_data.csv` | `96bbf264286e...` | 24,237 | 682 | 726 | 83 | 1,060 | 21,686 |
| `S782M` | `data_MedSpermWhales_AnalysedCodas.csv` | `67148f6eed6d...` | 5,291 | 412 | 0 | 1 | 103 | 4,775 |
| `S01` | `DominicaCodas.csv` | `53dd44fbfb00...` | 8,719 | 0 | 600 | 13 | 436 | 7,670 |

## Honest Limitations, Competing Explanations & Caveats

1. **`ln_count` and `date_prevalence` do not agree:** we do not know why. One guess is that types heard on many dates mix more days, groups and situations, which widens their tempo. We did not test this, and `date_prevalence` itself shows no detectable association (tempo `+0.0622`, `p_meta = 0.4070`).
2. **Coda-type clustering circularity caveat (strongest competing explanation):** Coda-type labels in `S02`, `S782M`, and `S01` are outputs of ICI clustering/classification pipelines. High-count canonical archetypes sit at dense cluster cores, while rare types (`n = 15–30`) can act as residual or stray bins that inflate rare-type spread without reflecting biological motor practice. Because `ln_count` is directly tied to cluster size, catalogue-defined types cannot separate motor practice from clustering geometry.
3. **Substantial per-ocean and per-clan heterogeneity:** Even within `ln_count`, individual cohorts diverge sharply — `S01:EC1` (`+0.2950` tempo) and `S782M:BAL` (`+0.1115` tempo, `+0.1056` rhythm) trend positive, while `S01:EC2`, `S02:PALI`, `S02:PO`, `S02:REG`, `S02:SI`, and `S782M:HEL` drive the negative pooled average. A single universal cross-ocean law does not describe all cohorts.
4. **Reanalysis of familiar catalogues:** This study reanalyzes existing catalogues (`S02`, `S782M`, `S01`) and therefore does not provide independent biological replication or advance the translation progress bar.
5. **The 11 cohorts are not 11 independent groups:** 7 of them come from one catalogue (`S02`) with shared type definitions. Its 199 units are only 91 different types. For types that two clans share, the rhythm spread goes together between the clans (mean `r = 0.62` over 21 pairs of clans, each with at least 3 shared types; added after scoring). The clans were also named from their codas ([T-2419](../../theories/current/clan-name-leak.md)). So the sign test and `p_meta` look more certain than they are.
6. **Next step (corrected 2026-12-27):** no test without type labels that works is known to us, and single callers are weak in these tables. See the next section.

## Correction of the Next Step (2026-12-27)

**Wrong text.** Until this correction, limit 6 said: "Test cluster-free local acoustic-neighbourhood density (e.g., k-NN dispersion in relative-ICI space without discrete coda-type labels) and individual-caller longitudinal recordings to separate clustering-boundary artifacts from genuine within-caller motor precision." The first half does not work. The last sentence on the strongest competing explanation in [plan.md](plan.md) hints at the same test. That plan stays as frozen.

**Why.** Where there are more calls, the nearest ones are closer, even if the timing is equally loose. So the distance mostly measures the number of calls, and that is the usage itself. We made up calls with the real numbers of calls and clicks of the 262 types in the 11 groups, and gave all types the same true spread. The right answer is then zero. The distance to the 10th nearest call gave a mean correlation of -0.85 to -0.76, and all 100 sets at each spread looked like clear proof that common types are tighter. When we made common types truly looser, about 1.4 times the spread for four times the calls, it still said tighter (-0.53 to -0.41). A much stronger effect can turn the sign: with twice the spread for four times the calls, k = 3 and k = 10 gave about +0.4, k = 30 stayed negative. This was found in review and is not in the saved output.

| Measure | Needs type labels | Same true spread: mean r | False alarms in 100 sets | Common types truly looser: mean r | Sets that see it | Works |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Distance to the k-th nearest call, k = 3 | no | -0.69 to -0.61 | 100 | -0.22 to -0.16 | 0 | no |
| Distance to the k-th nearest call, k = 10 | no | -0.85 to -0.76 | 100 | -0.53 to -0.41 | 0 | no |
| Distance to the k-th nearest call, k = 30 | no | -0.83 to -0.80 | 100 | -0.73 to -0.65 | 0 | no |
| Distance to the k-th nearest call, k = 20% of the type | yes | +0.23 to +0.32 | 96 to 100 | +0.76 to +0.81 | 100 | no |
| Distance to the k-th nearest call, k = 50% of the type | yes | +0.11 to +0.25 | 24 to 96 | +0.81 to +0.90 | 100 | no |
| Samples of 10 in true types | yes | 0.00 to +0.03 | 3 to 6 | +0.95 | 100 | yes |
| Samples of 10 in regions, radius 0.05 | no | 0.00 to +0.16 | 2 to 72 | +0.28 to +0.86 | 100 | no |
| Samples of 10 in regions, radius 0.10 | no | +0.13 to +0.34 | 35 to 100 | +0.49 to +0.78 | 100 | no |

Each cell gives the range over four true spreads (0.005, 0.02, 0.035, 0.055 of the call length), 100 made-up sets each. r is the mean over the groups after adjustment for click count, as in T-3550 but without call length, which was not made up. A false alarm is p < 0.05 of either sign. "Sets that see it" have p < 0.05 with the right sign. The usage of a made-up type is its true number of calls, also for the distances without labels. The rule for "works" was fixed in [knn_plan.md](knn_plan.md) before the run: mean r within 0.10 of zero, at most 10 false alarms, and at least 80 sets that see the looser types, at every spread.

- **Regions instead of types do not work either.** They err in the other direction, probably because a region with many calls more often holds parts of several types. Radius 0.05 gave 0.00 at a true spread of 0.035, but +0.14 and +0.16 at the two spreads beside it. One good value at a spread that nobody knows in advance is no working measure. The program lets only calls that are still unused be the centre of a region, which the plan did not say. With any call as centre, radius 0.05 gave about -0.08 instead at 0.035, and at every spread together -0.08 to +0.14 with 15 to 43 false alarms, so it fails there too (run in review, not in the saved output).
- **Only equal samples of 10 calls inside the true types worked.** This is the idea of the T-3550 score. It needs type borders that do not come from the timing itself. The labels in these tables do come from it, so limit 2 stays.
- **What this does not show.** It is a check of methods. It does not say whether common types are timed more tightly, and it does not change the T-3550 numbers. The places of the made-up types are random. Real types may lie closer together or have other shapes. We tried only these measures, so another one may work.
- **Single callers are weak.** The `S01` table has 31 whales with one clear number. 8 of them have 10 or more calls of both `1+1+3` and `5R1`, 2 of these on one date only. None has the 5 types of 15 calls that the T-3550 score needs. So these tables can compare two types in a few whales, but cannot test usage against tightness inside a whale.
- **Checks with a known answer.** For points at random on a circle the mean distance to the k-th nearest is exactly k / (2n). The program gives 0.10019 for 0.1 and 0.00625 for 0.00625. The pair distance of one made-up type is right within 0.4%. There is no second program.

Program [knn_sim.py](knn_sim.py), output [knn_sim.json](knn_sim.json). Plan and program were committed before the scoring run. What we had seen before is in the plan.

## Reproduce & Verify

Python 3.11+, standard library only. Place the three pinned CSV files outside git under `$INPUTS_DIR` (or `~/whales2human-inputs`).

```sh
python3 -I experiments/frequency-precision-law/score.py \
  --s02 "$INPUTS_DIR/S02/pacific_coda_data.csv" \
  --s782m "$INPUTS_DIR/S782M/data_MedSpermWhales_AnalysedCodas.csv" \
  --s01 "$INPUTS_DIR/S01/DominicaCodas.csv" \
  --out experiments/frequency-precision-law/results.json

python3 -I experiments/frequency-precision-law/check.py \
  --s02 "$INPUTS_DIR/S02/pacific_coda_data.csv" \
  --s782m "$INPUTS_DIR/S782M/data_MedSpermWhales_AnalysedCodas.csv" \
  --s01 "$INPUTS_DIR/S01/DominicaCodas.csv" \
  --results experiments/frequency-precision-law/results.json

# analyses added after scoring: needs the same files and results.json
python3 -I experiments/frequency-precision-law/score.py \
  --s02 "$INPUTS_DIR/S02/pacific_coda_data.csv" \
  --s782m "$INPUTS_DIR/S782M/data_MedSpermWhales_AnalysedCodas.csv" \
  --s01 "$INPUTS_DIR/S01/DominicaCodas.csv" \
  --added experiments/frequency-precision-law/results.json --out experiments/frequency-precision-law/added.json
```

Expected verifier output: `CHECK PASS`. [check.py](check.py) imports nothing from `score.py`. It recomputes the planned numbers and derives the verdicts from them. It does not check [added.json](added.json).

The first version of `check.py` compared the verdict with a fixed text instead of deriving it. This was changed on 2026-12-27. The changed program was then run on all three files and gave `CHECK PASS`. Without the `S01` file, `--without-s01` takes the `S01` values from `results.json`, does not check the date-balanced `p_meta`, and gives `PARTIAL CHECK PASS`.

The check of the next step needs NumPy. [Command](../README.md#t-3550-correction--can-the-distance-to-the-nearest-calls-replace-type-labels).

Regenerate this report and the short theory note from [results.json](results.json), [added.json](added.json) and [knn_sim.json](knn_sim.json) with `python3 -I experiments/frequency-precision-law/render_report.py`.
