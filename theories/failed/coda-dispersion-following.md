# Does another whale's within-coda rhythmic dispersion predict the listener's next-coda rhythmic dispersion?

**Verdict: `NOT_SUPPORTED` (retire this cross-whale dispersion forecast on `S01`).** Adding another role's scale-invariant within-coda rhythmic dispersion discrepancy $z = V(H) - V(P)$ to a baseline of the listener's own prior dispersion, duration, elapsed gap, local bout activity, and click counts **worsened** leave-one-date-out (LODO) squared error by **−2.754%** across **332** cross-tag-screened events on the 7 `S01` development dates (`MSE0 = 0.00774053` → `MSE1 = 0.00795372`, equal-date gain `−0.00021319`, positive on **2/7** dates). Within-recording shuffles (*p* = `0.9261`, `926/1,000` ≥ observed) and cyclic rotations (*p* = `0.8991`, `899/1,000` ≥ observed) both rejected a positive effect, and on the matched time-mirror subset (`n = 253`), an unheard future coda from the same caller role (`−0.00021784`) outperformed the heard past coda (`−0.00028765`).

2026-12-29 · Exploratory on reused `S01` development dates + independent transfer check on `S05` · `@hstlx` with Gemini · [Frozen plan](../../experiments/coda-dispersion-following/plan.md) (committed before scoring in `82830b189d2c7a614642069b97f19af48b1cb685`) · [Scorer](../../experiments/coda-dispersion-following/score.py) · [Independent checker](../../experiments/coda-dispersion-following/check.py) · [Output](../../experiments/coda-dispersion-following/output.txt) · [Recount](../../experiments/coda-dispersion-following/recount.txt) · [Replay](../../experiments/coda-dispersion-following/README.md) · Parent: [AGENTS.md](../../AGENTS.md) recipient goal, [T02 shared rhythm](../current/shared-rhythm.md), [coda choice summary](../current/coda-choice-summary.md).

This moves no translation progress-bar check.

## Question and method

For any coda with $n \ge 4$ clicks ($m = n - 1 \ge 3$ positive inter-click intervals), define scale-invariant within-coda rhythmic dispersion as the population standard deviation of its log intervals:

$$V(c) = \sqrt{\frac{1}{m}\sum_{k=1}^{m}\left(\ln \text{ICI}_k - \overline{\ln \text{ICI}}\right)^2}$$

$V(c) = 0$ for an isochronous coda and increases with internal interval contrast, independently of uniform tempo scaling (rubato). At prediction time $\tau = s(T)$, we forecast $y = V(T) - V(P)$ for role $B$ (`Whale == 1` in `S01`; every `SegmentWhale` in turn in `S05`) from a ridge baseline (`M0`, $\lambda = 1.0$, training-fold standardized): $V(P)$, $\ln(\text{dur}(P))$, $\ln(s(T) - s(P))$, $\ln(1 + n_{\text{other}})$, $n_{\text{clicks}}(P)$, and $n_{\text{clicks}}(H)$. Model `M1` adds $z = V(H) - V(P)$, where $H$ is the latest-ending valid other-role coda starting after $P$ and finishing within 10 s before $s(T)$.

Closest prior studies: [T-34](rubato-following.md) tested total duration ($\ln \text{dur}$) on `S01` (failed), [T-214](pace-following.md) tested inter-coda period on `S01` and `S05` (failed), [T-2434](../current/coda-contour-contagion.md) tested linear log-ICI slope on `S19A` (absorbed by coda type), and [T-263](regular-invites.md) tested cue regularity predicting 2 s reply probability (failed).

## Primary `S01` LODO results and controls

| Test / Subset | Events (Units) | Baseline MSE | Update MSE | Equal-unit Gain (rel %) | Positive units | Pass? |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| **Primary `S01` LODO** | 332 (7 dates) | 0.00774053 | 0.00795372 | **−0.00021319 (−2.754%)** | 2/7 dates (`7/7` β_z > 0) | No (a, b) |
| Within-`REC` shuffle null (1,000) | 332 (7 dates) | — | — | median +0.00007391, q95 +0.00040871 | *p* = 0.9261 (`926/1,000`) | No (a) |
| Within-`REC` cyclic rotation (1,000) | 332 (7 dates) | — | — | median +0.00005274, q95 +0.00036768 | *p* = 0.8991 (`899/1,000`) | No (a) |
| Drop dominant (`2015-03-02`) | 154 (6 dates) | — | — | +0.00010284 (+1.619%) | 2/6 dates | Yes (d) |
| Time-mirror: **Past `H`** | 253 (6 dates) | — | — | −0.00028765 (−2.873%) | — | No (e) |
| Time-mirror: **Unheard Future `F`** | 253 (6 dates) | — | — | −0.00021784 (−2.175%) | diff −0.00006981 | — |
| Same-click-count (`n_P = n_H = n_T`) | 186 (6 dates) | — | — | −0.00003507 (−1.739%) | 3/6 dates | Sensitivity |
| 5-click only (`n = 5`) | 186 (6 dates) | — | — | −0.00003507 (−1.739%) | 3/6 dates | Sensitivity |
| Independent `S05` transfer (frozen `S01` fit) | 2,321 (17 recs ≥ 10) | 0.01980717 | 0.01966957 | +0.00013760 (+0.695%) | 13/17 recs (pooled +0.00014763) | Exploratory note |

### Per-date `S01` breakdown

| Date (Tag) | Events | Baseline MSE | Update MSE | Gain | Standardized $\beta_z$ |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 (`106a`) | 17 | 0.036384 | 0.036315 | +0.000069 | +0.009039 |
| 2014-04-24 (`114b`) | 13 | 0.000701 | 0.000757 | −0.000057 | +0.010612 |
| 2014-04-29 (`119b`) | 1 | 0.000545 | 0.000962 | −0.000417 | +0.010376 |
| 2015-03-02 (`061b`) | 178 | 0.008523 | 0.009334 | −0.000810 | +0.018505 |
| 2015-03-19 (`078a`) | 34 | 0.003228 | 0.002792 | +0.000436 | +0.007085 |
| 2015-03-26 (`085a`) | 83 | 0.003377 | 0.003685 | −0.000309 | +0.013691 |
| 2015-03-31 (`090b`) | 6 | 0.001426 | 0.001831 | −0.000405 | +0.010897 |

Even though $\beta_z$ was positive in all 7 training folds (`+0.007085` to `+0.018505`), adding $z$ hurt out-of-sample MSE on 5 of 7 dates, including the two largest dates (`2015-03-02`, `n = 178`, gain `−0.000810`; `2015-03-26`, `n = 83`, gain `−0.000309`). On the independent `S05` 2023 birth encounter (`n = 2,321` across 17 recordings), the frozen `S01` model produced a small positive MSE reduction (`+0.00013760`, `+0.695%`, `13/17` recordings positive). Because `S05` is a single encounter without wearer identity and the primary `S01` test failed criteria (a), (b), and the time-mirror placebo (e), that small `S05` gain is not evidence of causal listener convergence; it is consistent with shared bout-level coda repertoire composition.

## What this study could detect (planted-effect power check)

Injecting synthetic fractional convergence $y' = y + k\,(V(H) - V(P))$ (`seed = 20261229`) through the full 7-date LODO + 1,000-shuffle + 1,000-rotation + drop-dominant pipeline:

| Planted $k$ | Equal-date Gain (rel %) | Positive dates | $p_{\text{shuffle}}$ | $p_{\text{rotation}}$ | Drop-dominant gain | Passes (a)–(d)? |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 0.10 | +0.00035683 (+4.30%) | 2/7 | 0.0100 | 0.0040 | +0.00148816 | No |
| 0.20 | +0.00226951 (+22.21%) | 3/7 | 0.0010 | 0.0010 | +0.00416027 | No |
| 0.25 | +0.00372935 (+31.95%) | 4/7 | 0.0010 | 0.0010 | +0.00597887 | No |
| **0.35** | **+0.00765602 (+49.09%)** | **7/7** | **0.0010** | **0.0010** | **+0.01058117** | **Yes** |

Thus, the frozen 7-date `S01` design rules out strong rhythmic-dispersion convergence ($k \ge 0.35$), while weak-to-moderate convergence ($k \le 0.25$) cannot reliably clear the `>= 5/7` dates gate because small-sample dates (`2014-04-29` `n = 1`, `2015-03-31` `n = 6`, `2014-04-24` `n = 13`) remain noisy under LODO.

## Accounting, exclusions, and independent verification

- **`S01`:** `3,840` total rows = `1,387` unused-tag rows + `2,453` development-tag rows (`1,593` non-role-1 context codas + `860` role-1 candidate targets). The `860` role-1 codas split into **332 retained**, `1` `short_or_invalid_T`, `80` `no_prev_B`, `444` `no_heard_cue`, and `3` `duplicate` (from `58` cross-tag duplicate pairs flagging `109` rows at `<= 2 ms`).
- **`S05`:** `5,731` total rows, each role evaluated in turn = **2,321 retained**, `36` `short_or_invalid_T`, `239` `no_prev_B`, `3,135` `no_heard_cue`.
- **Independent verification:** [`check.py`](../../experiments/coda-dispersion-following/check.py) (standalone stdlib-only, Cholesky solver, zero shared code with `score.py`) reproduced all SHA-256 digests, exclusion counts, LODO folds, coefficients, time-mirror scores, subsets, drop-date refits, and `S05` transfer (`88/88` checks passed, `max_abs_diff = 5.204e-17`, `CHECK_PASS`).

## Limitations and next decisive test

- Local role labels (`Whale`, `SegmentWhale`) do not verify physical caller identity or acoustic receipt at the listener; `S01` development dates are reused across prior studies; `S05` is a single 2023 encounter.
- **Next decisive test:** On untouched multi-encounter recordings with independently localized callers (synchronized paired tags or multi-hydrophone arrays) and continuous coverage, run a pre-registered time-mirror test (`past H` vs `unheard future F`) of within-coda rhythmic dispersion $V(c)$ stratified by coda type, testing whether weak convergence ($k \approx 0.05$–$0.20$) exists beyond shared repertoire drift.

## Sources and ready-to-append ledger rows

*(Large `> 1 MB` ledgers were not modified directly in this PR; ready-to-append rows are provided below for maintainer merge.)*

- **`LOG.md` row:**
  `| 2026-12-29 | NEW | @hstlx | (this PR) | Does another whale's within-coda rhythmic dispersion V(c)=sd(ln ICI) predict listener's next V(T)-V(P)? | S01 LODO n=332 (7 dates): Gain −0.00021319 (−2.754%, 2/7 pos, shuf p=0.9261, rot p=0.8991); past H −0.00028765 vs unheard future F −0.00021784; S05 transfer +0.695% (13/17 recs); planted power k>=0.35 | NOT_SUPPORTED | S01, S05 | Time-mirror dispersion test on untouched localized multi-encounter arrays |`
- **`SOURCES.md` use-log row:**
  `| 2026-12-29 | @hstlx · (this PR) | [coda-dispersion-following](theories/failed/coda-dispersion-following.md) | Reuse [S01](#s01-dominica-dialogues) `sperm-whale-dialogues.csv` (Sharma et al. 2024 / Project CETI / DSWP, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`) and [S05](#s05-birth-encounter) `Haifa_annotations.csv` (Aluma et al., 2023 birth encounter, SHA-256 `a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7`). No source rows redistributed; derived counts and scores only. |`
- **`DISCOVERY_REVIEWS.md` entry:**
  `- **2026-12-29 · @hstlx · (this PR):** No discovery changed. Pre-registered cross-whale within-coda rhythmic dispersion forecast failed on S01 (LODO gain −2.754%, 2/7 dates positive, p_shuf=0.9261, unheard future mirror outperformed heard past); retired in theories/failed/coda-dispersion-following.md.`
- **`experiments/README.md` row:**
  `| coda-dispersion-following | Cross-whale within-coda rhythmic dispersion following (`S01` + `S05`) | `experiments/coda-dispersion-following/README.md` | `NOT_SUPPORTED` (`88/88` independent stdlib checks, `max_abs_diff = 5.204e-17`) |`
