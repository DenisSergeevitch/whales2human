# T-950 · Cross-whale rubato (coda-to-coda tempo drift) did not improve the next-coda forecast

**Verdict: Failed (retire on these data).** Across **757** scored cross-role transitions on the seven Dominica development dates, adding caller *a*'s coda-to-coda tempo drift ($\Delta_A$) to recipient *b*'s own tempo history changed equal-date mean absolute error by only **+0.00026 $\log_{10}$ units** (date-bootstrap 95% CI **[-0.00015, +0.00090]**), far short of the 1,000-shuffle 95th percentile (**+0.00107**, $p = 0.2867$). Pooled error worsened slightly (**-0.00013**), only **4 of 7** development dates improved, and the exploratory transfer across **217** transitions on seven later dates was flat (**-0.00002**, **3 of 7** positive). Simply repeating recipient *b*'s own last pace ($\hat{y} = 0$) beat both fitted models on **6 of 7** development dates and **7 of 7** later dates.

Plan committed before downloading or viewing [S19A](../../SOURCES.md#s19a-retagged-deployment): [`experiments/rubato-drift-plan.md`](../../experiments/rubato-drift-plan.md) (commit `bb7d4d8`, [PR #950](https://github.com/DenisSergeevitch/whales2human/pull/950), owner `@hstlx`). No thresholds or eligibility rules were changed after scoring. Two independent standard-library Python implementations ([`rubato_drift.py`](../../experiments/rubato_drift.py) using normal-equation OLS and [`rubato_drift_check.py`](../../experiments/rubato_drift_check.py) using Modified Gram-Schmidt QR-OLS) matched on every count and metric.

## Question and competing explanations

Sharma et al. (2024, *Nature Communications*, [S01](../../SOURCES.md#s01-dominica-dialogues)) reported **rubato** in Eastern Caribbean sperm whale exchanges: smooth modulation of coda duration across consecutive codas, with exchanging whales appearing to track each other's speeding up or slowing down. Earlier tests in this repository retired forecasts from absolute opening duration ([recipient-pace](recipient-pace.md), [duration-before-entry](duration-before-entry.md)) and within-coda gap difference ([gap-change](gap-change.md)).

Here we tested **coda-to-coda tempo drift** directly:

- **Cue ($\Delta_A$):** $\log_{10}(\text{pace}(A_2) / \text{pace}(A_1))$, where $\text{pace}(c) = \text{duration}(c)/(n_{\text{clicks}}(c)-1)$, computed at $t_0 = \text{end}(A_2)$ (1 ns precision via `math.fsum`).
- **Target ($y = \Delta_B$):** $\log_{10}(\text{pace}(B_2) / \text{pace}(B_1))$, where $B_1$ is the active other local role's most recent coda finished at or before $t_0$ (within 15 s) and $B_2$ is its next coda starting strictly after $t_0$ within $(t_0, t_0 + 15\text{ s}]$.
- **Competing explanations:** (1) Recipient *b*'s own tempo inertia and mean reversion (`Repeat` $\hat{y}=0$ or `History` OLS using $\log_{10}\text{pace}(B_1)$, $\Delta_{B,\text{prev}}$, wait since $B_1$, and prior interval $s_{B_1} - s_{B_0}$); (2) shared slow bout-level drift, tested by replacing $\Delta_A$ with caller *a*'s unheard future drift $\Delta_{A,\text{future}} = \log_{10}(\text{pace}(A_3)/\text{pace}(A_2))$ where $s_{A_3} > s_{B_2}$.

## Accounting, exclusions, and coverage

All **2,423** coda rows across the seven primary development tags (`sw106a`, `sw114b`, `sw119b`, `sw061b`, `sw078a`, `sw085a`, `sw090b`) in [S19A](../../SOURCES.md#s19a-retagged-deployment) are reconciled:

| Step | Rows | Notes |
| --- | ---: | --- |
| Total rows on 7 development primary tags | 2,423 | One tag per date |
| Invalid coda timing (`nClicks < 2` or missing/non-positive ICI) | 12 | Excluded |
| No caller prior coda $A_1$ within 15 s | 314 | Excluded |
| No other local role finished by $t_0$ | 189 | Excluded |
| Recipient $B_1$ ended $> 15$ s before $t_0$ | 218 | Excluded |
| Recipient prior history $B_0$ missing or $> 30$ s before $B_1$ | 136 | Excluded |
| Recipient already active at $t_0$ or started during $A_2$ | 611 | Response already underway |
| No recipient coda $B_2$ in $(t_0, t_0 + 15\text{ s}]$ | 181 | **Unknown** (partial annotation, not silence) |
| Follow-up $B_2$ had invalid timing | 5 | Excluded |
| **Scored transitions (DEV)** | **757** | 3 of 757 touch a cross-tag disputed role-1 row |

Across all S19A tag views, the cross-tag duplicate screen flagged **109** disputed role-1 rows (equal click count $\ge 2$ and every ICI within 2 ms on simultaneous same-day tags). Because [S05](../../SOURCES.md#s05-birth-encounter) `SegmentWhale` labels are reproduced by overlap order alone ([#159](https://github.com/DenisSergeevitch/whales2human/pull/159)), S05 was excluded as recipient evidence.

## Primary LODO results (7 development dates)

Errors are MAE in $\log_{10}(\text{pace ratio})$ units (lower is better). Gain = $\text{MAE}_{\text{History}} - \text{MAE}_{\text{Full}}$.

| Tag | N | Repeat ($\hat{y}=0$) | History | Full (+$\Delta_A$) | Gain | Fitted $\hat{\beta}_{\Delta_A}$ | Level+Drift |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `sw106a` | 27 | 0.21466 | 0.22796 | 0.22772 | +0.00024 | +0.0265 | 0.21978 |
| `sw114b` | 14 | 0.02120 | 0.04683 | 0.04709 | −0.00026 | +0.0220 | 0.04000 |
| `sw119b` | 7 | 0.18949 | 0.18587 | 0.18379 | +0.00208 | +0.0158 | 0.17301 |
| `sw061b` | 429 | 0.06421 | 0.06783 | 0.06814 | −0.00030 | +0.0376 | 0.07438 |
| `sw078a` | 66 | 0.04854 | 0.06682 | 0.06698 | −0.00016 | +0.0244 | 0.06363 |
| `sw085a` | 134 | 0.03312 | 0.04789 | 0.04780 | +0.00009 | +0.0082 | 0.04654 |
| `sw090b` | 80 | 0.06334 | 0.09967 | 0.09952 | +0.00015 | +0.0209 | 0.09718 |
| **Equal-date** | **757** | **0.09065** | **0.10612** | **0.10586** | **+0.00026** | **7/7 pos** | **0.10207** |

- **Pooled Gain:** **−0.00013**.
- **Date-bootstrap 95% CI (2,000 draws, seed `20261221`):** **[-0.00015, +0.00090]**.
- **Within-`(Tag, REC)` shuffle control (1,000x):** 95th percentile **+0.00107**; **286 of 1,000** shuffles matched or beat the observed gain ($p = 0.2867$).
- **Without dominant date (`sw061b`, N = 328 across 6 dates):** Equal-date Gain **+0.00017** (4/6 positive dates, 6/6 positive $\hat{\beta}_{\Delta_A}$), shuffle 95th percentile **+0.00100**, $p = 0.1429$.

## Controls, sensitivity checks, and exploratory transfer

- **Future-drift placebo ($N = 646$):** Heard $\Delta_A$ gave equal-date Gain **+0.00036** (3/7 positive dates, 7/7 positive $\hat{\beta}$) versus unheard future $\Delta_{A,\text{future}}$ **−0.00031** (3/7 positive dates, 0/7 positive $\hat{\beta}$).
- **Pre-cue placebo (predicting $\Delta_{B,\text{prev}}$ before $t_0$):** Equal-date Gain **−0.00032** (1/7 positive dates, 0/7 positive $\hat{\beta}$).
- **Same-click-count rubato ($N = 503$, exact log total-duration drift):** Equal-date Gain **+0.00031** (Repeat **0.03134**, History **0.03530**, Full **0.03499**; 5/7 positive dates, 7/7 positive $\hat{\beta}$). Repeat still outperformed both OLS models.
- **Uncontested wearer as recipient ($N = 298$, role 1 with disputed rows removed):** Equal-date Gain **+0.00113** (Repeat **0.06049**, History **0.08177**, Full **0.08064**; 3/7 positive dates, 6/7 positive $\hat{\beta}$).
- **Exploratory transfer on 7 later S19A dates ($N = 217$, fit once on all 7 DEV dates, full-DEV $\hat{\beta}_{\Delta_A} = +0.02110$):** Equal-date Gain **−0.00002** (**3/7** positive: `sw091b` +0.00028, `sw097a` −0.00037, `sw100b` −0.00018, `sw115b` +0.00036, `sw133b` −0.00062, `sw134a` +0.00045, `sw103a` −0.00004). Repeat beat both History and Full on all 7 later dates.
- **Post-hoc diagnostic (1-parameter Repeat + $\beta \Delta_A$ vs Repeat):** To check whether OLS overfitting of the four history features masked a real rubato signal, `rubato_drift_check.py` compared $\hat{y} = 0$ directly against $\hat{y} = \hat{\beta}\Delta_A$ via LODO. Equal-date MAE moved from **0.09065** to **0.09035** (Gain **+0.00030**, **4/7** positive dates) — confirming that history overfitting did not hide a useful forecast.

## Counterexamples

When caller *a* made a large tempo shift, recipient *b* typically held its own pace almost unchanged, causing the rubato cue to push predictions away from the outcome. The five largest cue misses on development dates (all on `sw061b`):

| Recording | S19A rows ($A_1, A_2, B_0, B_1, B_2$) | Caller $\Delta_A$ | Recipient $y$ | History err | Full err |
| --- | --- | ---: | ---: | ---: | ---: |
| `sw061b002_14375` | 353, 356, 352, 355, 358 | −0.7022 | +0.1022 | 0.0788 | 0.1058 |
| `sw061b001_124` | 34, 38, 36, 37, 40 | −0.5781 | −0.0047 | 0.0047 | 0.0274 |
| `sw061b002_14375` | 356, 360, 357, 359, 361 | +0.8278 | +0.0120 | 0.0044 | 0.0261 |
| `sw061b00` | 958, 969, 966, 968, 971 | +0.5522 | −0.0308 | 0.0481 | 0.0679 |
| `sw061b002_14375` | 409, 411, 408, 410, 413 | +0.5288 | +0.0064 | 0.0074 | 0.0265 |

## Frozen decision rule check

| Criterion | Result | Pass? |
| --- | --- | :---: |
| (a) Equal-date Gain $> 0$ and $>$ shuffle 95th pct | +0.00026 vs +0.00107 | No |
| (b) Positive Gain on $\ge 5/7$ development dates | 4/7 | No |
| (c) Positive $\hat{\beta}_{\Delta_A}$ in $\ge 5/7$ LODO folds | 7/7 | Yes |
| (d) Condition (a) holds without `sw061b` | +0.00017 vs +0.00100 | No |
| (e) Heard Gain $>$ future-drift placebo Gain | +0.00036 vs −0.00031 | Yes |

## Limits and next decisive test

- **Local roles are not proven identities:** S19A `Whale` labels are local to a recording, and 181 triggers had no annotated follow-up within 15 s (unknown, not silence).
- **Non-overlapping constraint:** 611 candidate triggers were excluded because recipient *b* was already calling during $A_2$ or at $t_0$. If cross-whale rubato operates primarily during overlapping choruses rather than non-overlapping turn-taking, this design excludes those moments by necessity (since an already-started coda cannot be causally forecasted from $A_2$'s completion).
- **Next decisive test:** Test whether slow multi-coda tempo trends (averaged over 3+ prior codas) or acoustic onset-to-onset phase adjustments predict a recipient's tempo drift on **independently localized, synchronized paired-tag recordings** with continuous audio coverage.

## Reproduce

```sh
python3 -I experiments/rubato_drift.py "$D" --shuffles 1000 --details
python3 -I experiments/rubato_drift_check.py "$D"
```

[Plan](../../experiments/rubato-drift-plan.md) · [Inputs and credit](../../SOURCES.md#s19a-retagged-deployment) · [Log](../../LOG.md)
