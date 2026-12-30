# T-1297 · Does a tag wearer join another whale's coda selectively after hearing a matching opening?

Owner: @Against61 · [#1297](https://github.com/DenisSergeevitch/whales2human/pull/1297) · Parent track: [T02 shared rhythm](../current/shared-rhythm.md) · Related: [T-889 content-match](../current/content-match.md), [T-737 wearer joining](../current/wearer-join.md), [T-737 May 2018 holdout](../current/may-wearer-join.md), [T-548 other-voice joining](../current/join-cycle.md), [T-1099 last round](last-round.md), [T-959 matched replies](matched-wearer.md) · [Frozen plan](../../experiments/join-opening-match-plan.md) (`b8bef347e`, committed before downloading inputs) · [Checks & blind recount](../../experiments/join-opening-match-checks.md) · [Replay](../../experiments/README.md#opening-matched-wearer-joining) · **exploratory on reused Dominica tag recordings**

**No acoustic opening-gated joining was established. On 2014–2016 tags, the planned pre- vs post-click-2 causal gate was not passed — the point estimates before and after click 2 were nearly identical, but the wide confidence interval on their difference neither detected nor excluded a genuine post-click-2 contrast — held-out forecast gain was effectively zero, and May 2018 transfer gave negative point estimates with a wide interval.**

- **2014–2016 tags ([S19A](../../SOURCES.md#s19a-retagged-deployment), 14 dates, 1,002 silences, 959 starts):** After another voice's second click arrived, an opening gap matching the wearer's own previous coda within $\pm 25\%$ gave $\beta_{\text{match\_post}} = +0.333$ (HR **1.395**, date-jackknife 95% CI `0.959–2.027`; wearer-IDN jackknife CI `0.900–2.160`; within-tag permutation $p_{\text{upper}} = 0.044$), with leave-one-date-out held-out gain **+0.000018 nats/event** (and **−0.00042 nats/event** leave-one-wearer-IDN-out).
- **The planned causal timing gate was not passed (difference neither detected nor excluded):** In the non-causal pre-click-2 oracle comparison (`M_oracle`), the point estimate *before* click 2 arrived on the tag — when the first inter-click interval $g_1(C_A)$ did not yet exist — was $\beta_{\text{match\_pre}} = +0.337$ (HR `1.401`, date-jackknife 95% CI `0.821–2.392`, permutation $p_{\text{upper}} = 0.150$) versus $\beta_{\text{match\_post}} = +0.334$ (HR `1.397`) after click 2 ($\Delta_{\text{causal}} = -0.003$, SE `0.375`, 95% CI `-0.738 to +0.732`, permutation $p_{\text{upper}} = 0.456$). That interval allows a post-click-2 match effect roughly twice as strong or half as strong as pre-click-2; moreover, the pre-click-2 effect is not established on its own ($p = 0.150$), and the raw S19A pre-click-2 ratios run in the opposite direction (`1.84×` matched vs `2.10×` mismatched). Stratifying inside the same 30 s activity cluster (`tag × cluster`) halved the post-click-2 estimate to `+0.143` (HR `1.154`), below pre-click-2 (`+0.250`, $\Delta = -0.107$). **Frozen S19A verdict: `Supported shared-bout pattern (H_shared, fails causal gate)`** (the planned causal gate for $H_{\text{gate}}$ was not passed).
- **May 2018 tags ([S04](../../SOURCES.md#s04-may-recordings), 2 dates, 244 silences, 234 starts, frozen transfer):** Zero-shot transfer of the S19A model **worsened** held-out partial log-likelihood by **−0.002743 nats/event** (`+0.001245` on 20 May, `−0.007644` on 23 May). Fitted directly on S04, post-click-2 opening match ran in the **opposite** direction ($\beta_{\text{match\_post}} = -0.323$, HR **0.724**, clip-jackknife 95% CI `0.180–2.921`, permutation $p_{\text{upper}} = 0.642$), while pre-click-2 match was strongly positive ($\beta_{\text{match\_pre}} = +0.721$, HR `2.056`, 20 of 21 pre-click-2 joins matched; $\Delta_{\text{causal}} = -0.967$, 95% CI `-2.048 to +0.114`, permutation $p_{\text{upper}} = 0.900$). **Frozen S04 transfer verdict: `Inconclusive`** (corrected from an initial buggy `Fails transfer` after the blind verifier caught a clip-jackknife risk-set bug; disclosed below).
- **Schulz (2008) content-matching audit on joined codas ($W'$ vs $C_A$):** In both collections, a joining coda $W'$ matched $C_A$'s opening *more* often when the wearer started **before** click 2 (`70.8%` on S19A, `90.5%` on S04) than **after** click 2 (`63.5%` on S19A, `66.7%` on S04). Whenever $C_A$ disagreed with the wearer's own previous coda $W$ in full rhythm (T-131 rule), post-click-2 joiners repeated $W$ (**44/67 = 65.7%** on S19A; **20/22 = 90.9%** on S04) and switched to copy $C_A$ no more often than pre-click-2 joiners (**8/67 = 11.9%** vs **7/46 = 15.2%**, Fisher $p = 0.779$ on S19A; **1/22 = 4.5%** vs **0/17 = 0.0%**, $p = 1.000$ on S04) or unjoined starts (`10.2%` on both).

## Plain-language summary

Sperm whales often start clicking inside the first second of another whale's coda — about twice as often as their own calling rhythm predicts ([T-737](../current/wearer-join.md)). Earlier research ([Schulz et al. 2008](../../SOURCES.md#s131s-coda-matching-study)) also noticed that overlapping codas tend to share the same rhythm type. A natural hypothesis is that a listening whale hears the opening interval of a neighbor's coda (which becomes audible only when the second click arrives) and decides to join in — or copies the rhythm — when it matches.

We tested that by splitting the first second after another whale's first click into two windows: **before click 2 arrives** (when the first gap does not exist yet, so matching cannot be heard) and **after click 2 arrives** (when the opening gap is audible on the tag). Across 14 recording days from 2014–2016, the planned before-versus-after gate was not passed: the fitted match estimates before and after click 2 were nearly equal, though the wide uncertainty interval (`−0.738` to `+0.732`) neither detects nor excludes a real difference between them, and held-out forecasting added essentially no accuracy. On 2 days from May 2018, transferring the 2014–2016 rule slightly worsened forecasts (`−0.0027` nats/event) and the local post-click-2 estimate was negative with a wide interval. When the neighbor's coda differed from what the tagged whale had just called, post-click-2 joiners usually repeated their own previous rhythm (`44/67 = 65.7%` in 2014–2016; `20/22 = 90.9%` in May 2018) and copied the neighbor no more often than before click 2 (`11.9%` vs `15.2%` in 2014–2016). Overall, these data do not establish real-time opening-gated joining or rhythm copying, and are consistent with whales repeating common coda types within a shared calling bout, while leaving a moderate post-click-2 difference neither detected nor excluded.

## Design (frozen before reading inputs)

- **Cohorts:**
  - Primary: [S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero, Paradise & Diamant 2026; DSWP recordings; dates from [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` by `codaNUM2018`). Exact T-737 cohort plus requiring a valid opening gap $g_1(W) > 0$ on the wearer's prior coda $W$: **1,002** retained silences, **959** starts, **43** censored across 20 focal tags, 14 dates, and 15 wearer `IDN` groups (0 rows lost to `no opening gap`; 457 duplicate-flagged rows, 363 excluded intervals, 5 flag-censored).
  - Frozen transfer: [S04](../../SOURCES.md#s04-may-recordings) (Gubnitsky et al. 2025; 27 launch worksheets plus 3 overlapping `sw140b` views `19, 21, 26` read strictly for the cross-view duplicate screen, never scored). Exact T-738/T-516 cohort: **244** retained silences, **234** starts, **10** censored across 18 active clips, 3 tags, and 2 dates (`2018-05-20`, `2018-05-23`; 41 duplicate-flagged rows, 17 excluded intervals, 1 flag-censored).
- **Strictly causal cue at time $t = E + e$:** For the latest eligible non-wearer coda $C_A$ with first click in $(t - 1\,\text{s}, t]$, `has_c2 = 1` iff its second click arrived by $t$ ($t_{A,2} = t_{A,1} + g_1(C_A) \le t$). Primary cue `z_match_post = 1` iff `has_c2 == 1` and $g_1(C_A)/g_1(W) \in [4/5, 5/4]$ (exact rational comparison).
- **Base model ($M_{\text{base}}$, 11 covariates):** Onset-age bins `on_0` $[0, 0.25)$, `on_1` $[0.25, 0.55)$, `on_2` $[0.55, 1.00)$ s (absorbing the full T-737 joining excess and its lag shape), `has_c2`, centered opening main effects `c2_log_g1_A` (strictly 0 when `has_c2 == 0`), `c2_log_g1_W`, `log_g1_W`, plus T-737's `z_end`, `a`, `b`, `w`. Stratified Cox partial likelihood by `tag`, Breslow ties, L2 ridge $\lambda = 1.0$.
- **Causal controls:** (1) Non-causal pre-click-2 oracle model $M_{\text{oracle}}$ adding `z_match_pre`, `pre_log_g1_A`, `pre_log_g1_W` for $t_{A,1} \le t < t_{A,2}$, testing $\Delta_{\text{causal}} = \beta_{\text{match\_post}} - \beta_{\text{match\_pre}}$; (2) 499 within-tag permutations shuffling $g_1(W)$ across each tag's retained silences (seed `20261222`); (3) older-wearer-coda placebo $W_{\text{old}}$ ended $\ge 60\text{ s}$ before $E$ on the shared subset; (4) `tag × cluster` strata (comparing each start only inside the same 30 s bout); (5) zero-shot S19A→S04 transfer.

## Primary results: timing-gated joining

| Quantity | S19A (2014–2016, 14 dates) | S04 (May 2018, 2 dates, frozen transfer) |
| --- | ---: | ---: |
| Retained silences / starts | 1,002 / 959 | 244 / 234 |
| Any onset in $(t - 1, t]$ ($O$ / $E_{\text{own}}$) | 262 / 135.90 (1.93×) | 51 / 27.54 (1.85×) |
| Post-click-2 match ($O$ / $E_{\text{own}}$) | 96 / 45.24 (2.12×) | 19 / 9.73 (1.95×) |
| Post-click-2 mismatch ($O$ / $E_{\text{own}}$) | 60 / 35.33 (1.70×) | 11 / 7.13 (1.54×) |
| Pre-click-2 match ($O$ / $E_{\text{own}}$) | 73 / 39.62 (1.84×) | 20 / 8.57 (2.33×) |
| Pre-click-2 mismatch ($O$ / $E_{\text{own}}$) | 33 / 15.72 (2.10×) | 1 / 2.11 (0.47×) |
| **$M_{\text{full}}$ $\beta_{\text{match\_post}}$ (HR)** | **+0.3325 (1.395)** | **−0.3226 (0.724)** |
| Jackknife 95% HR CI (date on S19A; clip on S04) | 0.959–2.027 (IDN: 0.900–2.160) | 0.180–2.921 |
| Within-tag permutation $p_{\text{upper}}$ (499 draws) | 0.044 (median null +0.053) | 0.642 (median null −0.205) |
| Held-out CV gain (LODO on S19A; LOCO on S04) | **+0.000018** nats/event (9/12 dates > 0; IDN −0.00042) | **−0.007496** nats/event |
| Zero-shot S19A → S04 gain | — | **−0.002743** nats/event (20 May +0.00125; 23 May −0.00764) |
| Without dominant group (`2015-03-02`; `sw140b_Coda_25`) | +0.4465 (HR 1.563) | −0.9831 (HR 0.374) |
| **$M_{\text{oracle}}$ $\beta_{\text{match\_post}}$ / $\beta_{\text{match\_pre}}$** | **+0.3343 / +0.3372** | **−0.2460 / +0.7209** |
| **$\Delta_{\text{causal}} = \beta_{\text{post}} - \beta_{\text{pre}}$ (95% CI, $p_{\text{upper}}$)** | **−0.0029 (−0.738 to +0.732, p 0.456)** | **−0.9668 (−2.048 to +0.114, p 0.900)** |
| `tag × cluster` strata $\beta_{\text{post}}$ / $\beta_{\text{pre}}$ ($\Delta$) | +0.1428 / +0.2500 (−0.1074) | −0.4857 / +0.8542 (−1.2442) |
| $W_{\text{old}}$ ($\ge 60$ s) shared subset: real vs placebo | +0.2344 (pre +0.4971) vs +0.0713 (810 ev) | +0.0348 (pre +0.4559) vs −0.0858 (87 ev) |
| **Frozen verdict** | **`Supported shared-bout pattern (H_shared, fails causal gate)`** | **`Inconclusive`** |

### S19A date breakdown (14 dates; 12 scored with $\ge 10$ events)

| Date | Events | Post match | Post mis | LODO gain (nats/event) |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 73 | 4 | 3 | −0.008432 |
| 2014-04-24 | 23 | 0 | 0 | +0.000801 |
| 2014-04-29 | 2 | 0 | 0 | +0.000239 (unscored) |
| 2015-03-02 | 378 | 53 | 30 | +0.000150 |
| 2015-03-19 | 60 | 4 | 1 | +0.002001 |
| 2015-03-26 | 184 | 15 | 6 | −0.002785 |
| 2015-03-31 | 59 | 4 | 2 | −0.007178 |
| 2015-04-01 | 21 | 3 | 5 | +0.010557 |
| 2015-04-07 | 13 | 4 | 2 | +0.061226 |
| 2015-04-10 | 67 | 4 | 6 | +0.000018 |
| 2016-04-12 | 40 | 3 | 0 | +0.003668 |
| 2016-04-24 | 6 | 0 | 0 | +0.015878 (unscored) |
| 2016-05-12 | 18 | 0 | 1 | +0.005523 |
| 2016-05-13 | 15 | 2 | 4 | +0.000827 |

Three dates with substantial post-click-2 counts (`2014-04-16`, `2015-03-26`, `2015-03-31`) lost on held-out scoring; the dominant date (`2015-03-02`, 378/959 events) gained only `+0.000150` nats/event.

### Pre-registered sensitivities

| Sensitivity | S19A $\beta_{\text{post}}$ (HR, 95% CI) | S19A $\beta_{\text{pre}}$ / $\Delta$ | S04 $\beta_{\text{post}}$ (HR, 95% CI) | S04 $\beta_{\text{pre}}$ / $\Delta$ |
| --- | ---: | ---: | ---: | ---: |
| Shared-click screen (1 ms; +echo on S04) | +0.349 (1.418, 1.03–1.95) | +0.417 / −0.087 | −0.323 (0.724, 0.18–2.92) | +0.721 / −0.967 |
| IPI-far cues ($> 0.10$ ms; 97 S19A, 9 S04 post-c2) | +0.462 (1.588, 1.00–2.52) | +0.187 / +0.275 | +0.424 (1.528, 0.69–3.39) | +0.828 / −0.318 |
| Continuous similarity ($-\lvert\log(g_{1,A}/g_{1,W})\rvert$) | −0.290 (0.749, 0.41–1.35) | +0.405 / −0.679 | +0.164 (1.179, 0.58–2.41) | +0.423 / −0.266 |
| Tighter match ($\pm 15\%$, factor 1.15) | +0.063 (1.065, 0.69–1.64) | +0.141 / −0.077 | −0.213 (0.809, 0.33–1.99) | +0.524 / −0.690 |
| Wider match ($\pm 40\%$, factor 1.40) | +0.543 (1.721, 0.90–3.29) | +0.552 / −0.007 | −0.165 (0.848, 0.23–3.08) | +0.825 / −0.875 |
| Latest click-2-arrived cue | +0.345 (1.412, 0.99–2.01) | +0.308 / +0.036 | −0.322 (0.725, 0.18–2.92) | +0.721 / −0.967 |
| Suspected tag-release trim (−30 s; 937 S19A ev) | +0.359 (1.432, 0.93–2.21) | +0.328 / +0.035 | — | — |

On S19A, restricting to IPI-far cues (`> 0.10 ms`, 60/97 post-click-2 matches) is the sole sensitivity with a modest positive $\Delta$ (`+0.275`, LODO gain `+0.00210`), but on S04 the same IPI-far screen again has $\beta_{\text{pre}} > \beta_{\text{post}}$ (`+0.828` vs `+0.424`, $\Delta = -0.318$, only 9 post-click-2 events). Under continuous similarity on S19A, $\beta_{\text{post}}$ flips negative (`−0.290`) while $\beta_{\text{pre}}$ remains `+0.405` ($\Delta = -0.679$).

## Secondary diagnostic: Schulz (2008) content matching of joined codas

On all retained events with a complete target coda $W'$ (`957/959` on S19A, `234/234` on S04), we compared **pre-click-2 joins** ($S' < t_{A,2}$), **post-click-2 joins** ($S' \ge t_{A,2}$), and **unjoined starts** (paired with the latest complete other-voice coda ending within 10 s):

| Cohort & Join Timing | $n$ | $W'$ matches $C_A$ (opening $\pm 25\%$) | $W'$ matches $C_A$ (T-131 rhythm) | Opening disagrees ($C_A \neq W$): copy $C_A$ (only / both) vs repeat $W$ | Rhythm disagrees ($C_A \neq W$): copy $C_A$ vs repeat $W$ |
| --- | ---: | ---: | ---: | --- | --- |
| **S19A Pre-click-2 joins** | 106 | **75/106 (70.8%)** | 59/105 (56.2%) | 33: **11 (33.3%; 5 only, 6 both)** vs 26 (78.8%) | 46: **7 (15.2%)** vs 28 (60.9%) |
| **S19A Post-click-2 joins** | 156 | **99/156 (63.5%)** | 91/155 (58.7%) | 60: **11 (18.3%; 4 only, 7 both)** vs 50 (83.3%) | 67: **8 (11.9%)** vs 44 (65.7%) |
| S19A Unjoined ($\le 10$ s) | 497 | 305/497 (61.4%) | 271/497 (54.5%) | 201: 26 (12.9%) vs 164 (81.6%) | 226: 23 (10.2%) vs 134 (59.3%) |
| **S04 Pre-click-2 joins** | 21 | **19/21 (90.5%)** | 4/21 (19.0%) | 1: **0 (0.0%)** vs 1 (100.0%) | 17: **0 (0.0%)** vs 15 (88.2%) |
| **S04 Post-click-2 joins** | 30 | **20/30 (66.7%)** | 6/30 (20.0%) | 11: **1 (9.1%; 1 only, 0 both)** vs 9 (81.8%) | 22: **1 (4.5%; 0 only, 1 both)** vs 20 (90.9%) |
| S04 Unjoined ($\le 10$ s) | 108 | 63/108 (58.3%) | 21/108 (19.4%) | 44: 4 (9.1%) vs 36 (81.8%) | 88: 9 (10.2%) vs 57 (64.8%) |

- **Fisher exact tests (Post-click-2 vs Pre-click-2):**
  - S19A: overall opening match $p = 0.233$ (higher *before* click 2), opening disagreements $p = 0.129$ (copy-only $p = 0.272$), overall T-131 rhythm $p = 0.703$, rhythm disagreements $p = 0.779$.
  - S04: overall opening match $p = 0.091$ (higher *before* click 2), opening disagreements $p = 1.000$, overall T-131 rhythm $p = 1.000$, rhythm disagreements $p = 1.000$.
- **Note on non-transitivity:** On opening-gap disagreements ($|g_1(C_A)/g_1(W)| > 1.25$), an intermediate $g_1(W')$ can fall within $1.25\times$ of *both* $W$ and $C_A$ (`6/33` pre-c2 and `7/60` post-c2 on S19A). Counting strictly exclusive copies (`W'` matches `C_A` and not `W`) leaves just **4/60 (6.7%)** post-click-2 vs **5/33 (15.2%)** pre-click-2 on S19A.
- **Counterexamples (S19A & S04 row lines, header = 1):**
  - Post-click-2 persistence despite sharp disagreement: on `sw061b` (2015-03-02), rows `59 -> 60 -> 61` ($g_1(W)=0.0999\text{ s}$, $g_1(C_A)=0.1960\text{ s}$, $g_1(W')=0.0928\text{ s}$) and `119 -> 120 -> 121` ($0.0368\text{ s}$, $0.3098\text{ s}$, $0.0403\text{ s}$); on `sw140b_Coda_12` (2018-05-20), rows `4 -> 7 -> 6` ($0.2362\text{ s}$, $0.0989\text{ s}$, $0.2421\text{ s}$) and `8 -> 10 -> 11` ($0.2483\text{ s}$, $0.0904\text{ s}$, $0.2348\text{ s}$).
  - Pre-click-2 apparent "copy" before click 2 could be heard: on `sw061b`, rows `236 -> 237 -> 238` ($g_1(W)=0.0977\text{ s}$, $g_1(C_A)=0.2156\text{ s}$, $g_1(W')=0.2278\text{ s}$ — the wearer switched before $C_A$'s second click even arrived).

## Independent verification and disclosed bug fix

A separate agent received **only** the frozen plan ([join-opening-match-plan.md](../../experiments/join-opening-match-plan.md)) without reading `join_opening_match.py` or its outputs, and implemented [join_opening_match_check.py](../../experiments/join_opening_match_check.py) from scratch (with an independent Cholesky linear solver verified against its fast solver to `< 1e-11`).

- **Exact agreement:** Every S19A and S04 reconciliation count, `O`, `E_own`, `M_base`/`M_full`/`M_oracle` coefficient, `W_old` placebo, `tag × cluster` fit, zero-shot S19A→S04 gain, all 499-draw permutation p-values, and every Schulz content-matching count and Fisher p-value agreed to all six printed decimals ([join-opening-match-checks.md](../../experiments/join-opening-match-checks.md)).
- **Bug caught and corrected openly:** On S04, `join_opening_match.py` (`167f0adab`) initially performed clip jackknife by dropping the withheld clip's events from pre-built tag risk sets while leaving its silences inside the other clips' risk sets (`SE = 0.3496`, HR CI `0.365–1.437`, reading `Fails transfer`). The blind verifier rebuilt risk sets strictly without the withheld clip's intervals (`SE = 0.7115`, HR CI `0.180–2.921`, reading `Inconclusive`). We fixed `cv_and_jackknife` in `join_opening_match.py`, re-ran S04, matched the blind verifier to six decimals, and adopted the corrected `Inconclusive` S04 transfer verdict while preserving the original flawed S04 numbers transparently above.

## Relation to prior T-889 (#889)

[T-889](../current/content-match.md) ([PR #889](https://github.com/DenisSergeevitch/whales2human/pull/889), `@YevgeniyMovsesov`) has priority on splitting heard onsets in the [T-737](../current/wearer-join.md) own-cycle Cox model by whether the first inter-click interval matches the wearer's own previous coda (`±15%` primary band against an unheard `(t, t + 1]` placebo: `HR_match / HR_unmatch = 1.10`, 95% CI `0.53–2.27` on S19A [959 starts], inconclusive; `1.16`, `0.39–3.93` on S04 [248 starts], evidence gap; `1.22` on S19A and `1.09` on S04 at a `25%` band). `PR #889` merged into `main` while this branch was already executing after plan freeze (`b8bef347e`).

Our pre-registered `±15%` sensitivity independently reproduces T-889's near-null on S19A (`HR 1.065`, 95% CI `0.69–1.64`, $\beta_{\text{post}} = +0.063$). Beyond T-889, `T-1297` adds five checks on these tags, while likewise neither detecting nor excluding a moderate post-click-2 contrast:

1. **Direct pre-click-2 causal oracle (`M_oracle`):** Instead of pooling all pre-click-2 onsets into a single "content not yet known" class, we split pre-click-2 onsets into matching vs non-matching. Even at wider bands (`±25%`, `±40%`) where post-click-2 HR has a positive point estimate (`1.395`, `1.721`), the planned pre- vs post-click-2 gate is not passed (`+0.337` pre vs `+0.334` post, $\Delta = -0.003$, 95% CI `-0.738 to +0.732`, $p = 0.456$ on S19A; `+0.721` pre vs `−0.246` post on S04), although the wide S19A interval and near-simultaneous pre-click-2 lags prevent excluding a real post-click-2 difference.
2. **Bout and opening-gap controls:** Controlling for onset-age bins (`on_0/1/2`), opening-gap main effects ($\log g_{1,A}$, $\log g_{1,W}$), `tag × cluster` 30 s bout strata (halving S19A $\beta_{\text{post}}$ to `+0.143`, below $\beta_{\text{pre}} = +0.250$), and the older-wearer-coda $W_{\text{old}} \ge 60\text{ s}$ placebo.
3. **Held-out forecast scoring and strict zero-shot transfer:** Leave-one-date-out (`+0.000018` nats/event) and leave-one-wearer-IDN-out (`−0.00042` nats/event) log-likelihood gains on S19A, plus zero-shot S19A→S04 scoring (`−0.002743` nats/event) on the stricter 30-sheet cross-view-screened S04 cohort (234 starts).
4. **Schulz (2008) content-matching audit on joined codas ($W'$ vs $C_A$):** On full-rhythm disagreements ($C_A \neq W$), post-click-2 joiners more often repeated their own prior coda $W$ (`44/67 = 65.7%` S19A; `20/22 = 90.9%` S04) than switched to copy $C_A$ (`8/67 = 11.9%`; `1/22 = 4.5%`).
5. **Strictly blind independent verification:** Separate implementation (`experiments/join_opening_match_check.py`) matching every reported metric to six decimals.

## Limits and next decisive test

- **Reused Dominica tags:** Both S19A and S04 are reused Eastern Caribbean DSWP tags already scored in T-737 and T-1099; this is not a biological replication on a new population.
- **Wide before/after interval and near-simultaneous pre-click-2 lags:** On S19A, $\Delta_{\text{causal}} = -0.003$ has a 95% CI from `-0.738` to `+0.732`, which allows a post-click-2 match effect roughly twice as strong or half as strong as pre-click-2; a before/after difference is therefore neither detected nor excluded. The pre-click-2 match estimate is not established on its own ($p = 0.150$, CI `0.821–2.392`), and the raw S19A pre-click-2 $O/E_{\text{own}}$ ratios run in the opposite direction (`1.84×` matched vs `2.10×` mismatched). Moreover, pre-click-2 starts occur almost simultaneously with the other whale's first click (median lag `0.115 s` from click 1 on S19A, with `43%` within `0.1 s`, as noted in [T-889](../current/content-match.md) and the maintainer's review recount), inside the near-coincident zone where heard and unheard starts cannot be cleanly separated.
- **Precision on S04:** With 30 post-click-2 events across 18 clips on 2 dates, S04's clip-jackknife CI (`0.180–2.921`) is wide even though both zero-shot gain (`−0.002743`) and S04's own post-click-2 slope (`−0.323`) are negative.
- **Unverified audio & single-tag clocks:** Non-wearer annotations are incomplete and unlocalized; a missed first click on $C_A$ could misclassify a post-click-2 join as pre-click-2.
- **What this leaves open:** The planned causal gate for $H_{\text{gate}}$ was not passed on S19A and zero-shot transfer to S04 lost `−0.002743` nats/event, so these Dominica tags provide no positive evidence for acoustic opening-gated joining or rhythm copying; however, because both $\Delta_{\text{causal}}$ on S19A (`−0.738 to +0.732`) and S04's clip CI (`0.180–2.921`) are wide, a moderate post-click-2 difference is neither detected nor excluded. A decisive future test needs new, independently localized paired recordings with audio-verified first clicks, cleaner separation from near-coincident lags, and frequent within-bout switches between distinct coda types (not dominated by homogeneous `1+1+3` stretches), freezing the pre-click-2 vs post-click-2 contrast in advance.
