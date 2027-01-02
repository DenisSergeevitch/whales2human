# T-2990 · Tempo-normalized four-gap order loses to raw gap multiset when forecasting call termination at click five

- **Track / PR:** `T-2990` · [#2990](https://github.com/DenisSergeevitch/whales2human/pull/2990)
- **Owner:** `@apodgaiko` (with Antigravity, Gemini 4 Carbon, effort `high`)
- **Stage:** Stage 2 · Pattern (paired with a Stage 1/2 millisecond-quantization measurement audit; zero listener, movement, or semantic claims)
- **Frozen plan:** [experiments/fifth-click-ending/plan.md](../../experiments/fifth-click-ending/plan.md) ([`514b83aa2`](https://github.com/apodgaiko/whales2human/commit/514b83aa2823ab55a39c5596a6b13b6e3d411ae7)) · [Blind design check](../../experiments/fifth-click-ending/design.json) · [Derived 124-group summary](../../experiments/fifth-click-ending/groups.csv)
- **Verdict:** **`REFUTED`** (`ORD_SHARE` Equal-Group Brier `0.182892` vs strongest simple baseline `RAW_SORT` `0.140071`; observed gain **`-0.042821`**, adaptive 95% group-bootstrap CI **`[-0.055628, -0.030293]`**, strictly below $K^* = +0.015$ and negative across **124 / 124** full-refit group omissions `[-0.044433, -0.041168]`, structural decoy $p = 1.0000$).

---

## Plain-English summary

At click five of any sperm whale coda that has reached at least five clicks (`8,193` calls across `124` disjoint `(date, recording/file, repertoire)` connected components spanning `134` calendar dates in the Eastern Caribbean, Mediterranean, and 2023 Galápagos), forecasting whether click five is the final click from the chronological sequence of four tempo-normalized gap shares $(g_1/s, g_2/s, g_3/s, g_4/s)$ (`ORD_SHARE`) **failed decisively** against the simple baseline pool (`0.182892` vs `0.140071` Equal-Group Brier, `69.62%` vs `77.78%` Equal-Ocean Balanced Accuracy). Within scale-free share space alone, chronological order *did* beat both the final gap's share $g_4/s$ (`0.208600`, `+0.025708` gain, `89/124` components) and sorted shares (`0.207973`, `+0.025081` gain, `90/124` components), **but dividing by prefix span $s = g_1 + g_2 + g_3 + g_4$ erased absolute click pace** — the dominant signal separating slower terminating five-click codas from faster continuing six-plus-click codas, so even scalar duration `SPAN` (`0.172662`) and unordered raw intervals `RAW_SORT` (`0.140071`) beat `ORD_SHARE` in all three oceans.

---

## Why we tested this and how it contrasts with `#1996`, `W01`, and `W04`

In [T-1996 · Four-click archive attribution](../current/four-gap-order.md) ([#1996](https://github.com/DenisSergeevitch/whales2human/pull/1996)), post-score review showed that dividing a completed four-click coda by its total duration made a single relative share ($g_3/s$, `89.08%`) outperform raw ordered intervals (`84.63%`) for `BAL`-vs-`CAR` archive attribution, leaving only `+0.35 pp` for all three ordered shares (`89.42%`). Meanwhile, [W01 · Closing slowdown](../../discoveries/closing.md) fires only from click nine onward (`click >= 9`), and [W04 · Fourth-click forecast](../../discoveries/fourth-click.md) / [fifth-click follow-up](../../discoveries/fourth-click-fifth.md) ([#1342](https://github.com/DenisSergeevitch/whales2human/pull/1342)) cover only slow `1+1+...` openings ($g_1, g_2 \ge 220\text{ ms}$, zero Mediterranean calls).

We pre-registered a causal within-ocean out-of-group forecast at **click five** across all rhythm classes (`nClicks >= 5`), placing both tempo-normalized baselines (`LAST_SHARE`, `FIRST_SHARE`, `MAX_SHARE`, `SORT_SHARE`) and scale-preserving simple baselines (`RAW_SORT`, `SPAN`, `RAW_LAST`, `RAW_FIRST`, `PREVALENCE`) inside the frozen simple baseline pool $B_{\text{simple}}$ before viewing any real outcome score.

### Cohort counts and exclusions

| Panel & Source | Raw rows in file | Primary era / filter rows | Excluded `< 5` clicks | Excluded count mismatch | Excluded prefix gap `< 15 ms` | Eligible calls ($n \ge 5$ clicks) | Disjoint components ($n_g \ge 1$) | Retained components ($n_g \ge 5$) | Retained calls ($y=1$ stops / $y=0$ continues) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **`CAR`** · [S28V](../../SOURCES.md#s28v-caribbean-repertoires) (`2018–2020`, `FULL` sheet) | 18,063 | 7,398 | 707 | 0 (3 outside era) | 4 | 6,687 | 57 | **57** (66 dates) | **6,687** (`4,843` / `1,844`, `72.42%`) |
| **`MED`** · [S782M](../../SOURCES.md#s782m-mediterranean-dialects) (`codacontam == clean`) | 5,291 | 4,879 | 3,714 | 1 | 0 | 1,164 | 64 | **45** (46 dates) | **1,130** (`516` / `614`, `45.66%`) |
| **`GAL`** · [S03](../../SOURCES.md#s03-galapagos-codas) (`2023`) | 687 | 687 | 302 | 0 | 5 | 380 | 23 | **22** (22 dates) | **376** (`175` / `201`, `46.54%`) |
| **Total primary benchmark** | **24,041** | **12,964** | **4,723** | **1** | **9** | **8,231** | **144** | **124** (134 dates) | **8,193** (`5,534` / `2,659`, `67.55%`) |

Zero calendar dates or recordings are shared across `CAR` (`2018–2020`), `MED` (`2004–2021` Mediterranean), and `GAL` (`2023` Galápagos), and zero eligible calls were abstained on.

---

## Primary benchmark results (`k = 25` LOGO $L_1$ $k$-NN across 124 groups)

Lower Brier error and higher Balanced Accuracy are better. `RAW_SORT` is the winning simple baseline in $B_{\text{simple}}$, both overall and separately inside every ocean.

| Representation | Role | Equal-Group Brier (124 g) | Equal-Ocean Brier | `CAR` Brier (57 g) | `GAL` Brier (22 g) | `MED` Brier (45 g) | Equal-Ocean Bal. Acc. | `CAR` / `GAL` / `MED` Bal. Acc. |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **`ORD_SHARE`** $(q_1, q_2, q_3, q_4)$ | **Primary candidate** | **0.182892** | **0.191884** | 0.141913 | 0.214294 | 0.219447 | **69.62%** | 71.15% / 69.38% / 68.32% |
| **`RAW_SORT`** $\text{sort}(G_1 \dots G_4)$ | **Best simple baseline ($b^*$)** | **0.140071** | **0.148134** | **0.097419** | **0.165147** | **0.181837** | **77.78%** | 80.30% / 78.26% / 74.78% |
| `SPAN` $(S,)$ | Simple baseline | 0.172662 | 0.181514 | 0.141164 | 0.208187 | 0.195192 | 72.28% | 72.28% / 75.59% / 68.98% |
| `RAW_FIRST` $(G_1,)$ | Simple baseline | 0.184265 | 0.196261 | 0.138333 | 0.230709 | 0.219741 | 68.89% | 72.99% / 69.01% / 64.68% |
| `RAW_LAST` $(G_4,)$ | Simple baseline | 0.184905 | 0.186327 | 0.183007 | 0.192264 | 0.183711 | 66.58% | 54.67% / 74.82% / 70.26% |
| `SORT_SHARE` $\text{sort}(q_1 \dots q_4)$ | Simple baseline | 0.207973 | 0.212393 | 0.178141 | 0.218351 | 0.240687 | 62.31% | 56.76% / 67.28% / 62.88% |
| `LAST_SHARE` $(q_4,)$ | Simple baseline | 0.208600 | 0.217415 | 0.169661 | 0.240024 | 0.242560 | 61.10% | 63.63% / 58.64% / 61.02% |
| `FIRST_SHARE` $(q_1,)$ | Simple baseline | 0.213800 | 0.225384 | 0.170507 | 0.259205 | 0.246439 | 59.34% | 63.68% / 54.30% / 60.03% |
| `MAX_SHARE` $(\max q,)$ | Simple baseline | 0.218422 | 0.221842 | 0.186853 | 0.222025 | 0.256646 | 58.26% | 51.45% / 67.07% / 56.25% |
| `PREVALENCE` $\bar{y}_{\text{train}}$ | Simple baseline | 0.228193 | 0.235472 | 0.199889 | 0.256151 | 0.250377 | 50.00% | 50.00% / 50.00% / 50.00% |
| `RAW_ORD` $(G_1, G_2, G_3, G_4)$ | Secondary comparator | 0.126450 | 0.137615 | 0.080569 | 0.168048 | 0.164229 | 80.16% | 85.53% / 76.41% / 78.54% |
| `SORT3_PLUS_LAST` $(\text{sort}(q_{1..3}), q_4)$ | Secondary comparator | 0.189808 | 0.198376 | 0.153743 | 0.221277 | 0.220107 | 67.31% | 68.32% / 67.54% / 66.08% |
| `EDGE_SHARES` $(q_1, q_4)$ | Secondary comparator | 0.192614 | 0.203260 | 0.148106 | 0.231882 | 0.229792 | 64.26% | 68.01% / 61.25% / 63.52% |
| `PERM6_FIX_Q4` (mean of 6 test orders fixing $q_4$) | Order stress control | 0.266651 | — | — | — | — | — | — |
| `PERM24_MEAN` (mean of all 24 test orders) | Order stress control | 0.279008 | — | — | — | — | — | — |
| `REVERSED` $(q_4, q_3, q_2, q_1)$ | Reversal stress control | 0.313660 | — | — | — | — | — | — |

### Why `ORD_SHARE` failed: the scale-erasure mechanism

The benchmark separates two distinct structural effects that a normalized-only comparison would conflate:
1. **Within tempo-normalized space, chronological order carries real signal (`+0.0251` to `+0.0257` Brier):** `ORD_SHARE` (`0.182892`) beat `LAST_SHARE` (`0.208600`) in `89` of `124` groups (exact one-sided sign tail $6.70 \times 10^{-7}$) and beat `SORT_SHARE` (`0.207973`) in `90` of `124` groups (sign tail $2.54 \times 10^{-7}$). Even fixing $q_4$ and the unordered multiset of the first three shares (`SORT3_PLUS_LAST`, `0.189808`), ordering the first three gaps lowered Brier error by `+0.006917`, while permuting test order degraded Brier error to `0.266651` (`PERM6_FIX_Q4`), `0.279008` (`PERM24_MEAN`), and `0.313660` (`REVERSED`).
2. **Across codas of different lengths, however, dividing by $s = g_1 + g_2 + g_3 + g_4$ erases absolute click pace, which is far stronger (`-0.042821` loss against `RAW_SORT`):** Consistent with Menzerath-like / coda-type tempo scaling (longer codas click faster from the outset), the `4`-gap prefix duration `SPAN` alone (`0.172662`, `1` scalar feature, zero rhythm) already beat `ORD_SHARE` (`0.182892`), and unordered raw gap multiset `RAW_SORT` (`0.140071`, zero temporal order) beat `ORD_SHARE` in `88` of `124` groups (`36` wins, `88` losses, `0` ties) and in every ocean:
   - **`CAR` (`57` groups, `6,687` calls):** `ORD_SHARE` minus `RAW_SORT` gain = **`-0.044493`** (95% CI `[-0.059707, -0.029732]`), even though `ORD_SHARE` beat `LAST_SHARE` by `+0.027749` (`[+0.014523, +0.043229]`) and `SORT_SHARE` by `+0.036229` (`[+0.022362, +0.050814]`).
   - **`GAL` (`22` groups, `376` calls):** `ORD_SHARE` minus `RAW_SORT` gain = **`-0.049147`** (95% CI `[-0.082578, -0.018316]`); `ORD_SHARE` vs `LAST_SHARE` `+0.025730` (`[-0.004819, +0.057751]`), vs `SORT_SHARE` `+0.004057` (`[-0.026039, +0.032862]`).
   - **`MED` (`45` groups, `1,130` calls):** `ORD_SHARE` minus `RAW_SORT` gain = **`-0.037610`** (95% CI `[-0.066258, -0.015648]`), while beating `LAST_SHARE` by `+0.023113` (`[+0.010478, +0.035298]`) and `SORT_SHARE` by `+0.021240` (`[+0.004498, +0.036329]`).
3. **Once raw scale is retained, adding chronological order adds less than $0.015$ overall and does not transfer across oceans:** Secondary comparator `RAW_ORD` $(G_1, G_2, G_3, G_4)$ (`0.126450`) improved over `RAW_SORT` (`0.140071`) by `+0.013621` Equal-Group Brier (`+0.010519` Equal-Ocean Brier), helping in `CAR` (`0.080569` vs `0.097419`) and `MED` (`0.164229` vs `0.181837`) but slightly *worsening* error in `GAL` (`0.168048` vs `0.165147`).

---

## Uncertainty, full-refit component deletions, and structural decoys

- **4,000-draw component bootstrap (`SplitMix64`, seed `2026122501`):** Both the adaptive 95% CI (re-picking the winning simple baseline in every resample) and the paired 95% CI against `RAW_SORT` are **`[-0.055628, -0.030293]`** (half-width `0.012667`; upper bound `-0.030293 < +0.015 = K*`). Because individual whale identities are unlinked across recording days in all three public catalogues, repeated animals could contribute to multiple disjoint `(date, recording/file, repertoire)` connected components; bootstrap and L1O intervals are therefore conditional on component-level independence rather than demonstrated biological independence across individuals.
- **124 exact full-refit Leave-One-Group-Out (`L1O`) deletions:** Removing each component $g^*$ from both its ocean's training libraries and the evaluation average kept the adaptive gain strictly negative in **124 of 124** omissions, spanning **`[-0.044433, -0.041168]`** (most negative `-0.044433` when omitting `CAR/2019-02-10`, `195` calls: `181` stops / `14` continues, where `ORD_SHARE` had its largest single-component win in `CAR`, `+0.107553`, over `RAW_SORT`; across all 124 components the largest single-component win was `MED/2008-08-15`, `11` calls, `+0.137455`, whose full-refit omission gave `-0.044145`; least negative `-0.041168` when omitting `MED/2006-07-29`, `5` calls: `0` stops / `5` continues, `ORD_SHARE` Brier `0.282880` vs `RAW_SORT` `0.031040`, where `ORD_SHARE` had its largest single-component loss `-0.251840`). See [groups.csv](../../experiments/fifth-click-ending/groups.csv) for all 124 components.
- **200 cross-group structural decoy derangements (`SplitMix64`, seed `2026122502`):** Pairing each group $u$'s real 4-gap prefixes with another within-ocean group $\pi(u)$'s real outcome sequence retained all **`124` decoy groups** in every draw, averaging **`5,206.49` calls** per draw (range `4,704` to `5,770` calls). Against fixed `RAW_SORT`, decoy gains averaged **`+0.001510`** with SD **`0.003054`** and range **`[-0.006001, +0.010005]`** (`200/200` draws exceeded `-0.042821`, **`p = 1.0000`**). Against the adaptive minimum of all 9 simple baselines per draw, decoy gains averaged `-0.012652` with SD `0.002867` and range `[-0.019321, -0.005411]` (`p = 1.0000`).

---

## Precision, millisecond quantization, and robustness audit

### Native integer-grid membership (`G_1..G_4` all exact multiples of grid)

| Ocean | Retained calls | Exact `1 ms` (`all 4 gaps`) | Exact `2 ms` (`all 4 gaps`) | Exact `5 ms` (`all 4 gaps`) | Exact `10 ms` (`all 4 gaps`) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `CAR` (`S28V` `2018–2020`) | 6,687 | `0` (`0.00%`) | `0` (`0.00%`) | `0` (`0.00%`) | `0` (`0.00%`) |
| `GAL` (`S03` `2023`) | 376 | `0` (`0.00%`) | `0` (`0.00%`) | `0` (`0.00%`) | `0` (`0.00%`) |
| `MED` (`S782M` `clean`) | 1,130 | `81` (`7.17%`) | `2` (`0.18%`) | `0` (`0.00%`) | `0` (`0.00%`) |

Unlike `S19` four-click `BAL` (`100%` on the `1 ms` grid in `#1996`), only `7.17%` of `MED` five-plus-click calls and `0%` of `CAR` and `GAL` calls have all four prefix gaps on an exact `1 ms` grid. Also note from the blind unit audit that the tables' full-coda duration columns (`TotalDur`, `duration`, `codadur`) differ from $\sum \text{ICI}$ by $> 1\text{ ms}$ on `203` `S28V`, `7` `S782M`, and `1` `S03` rows (up to `286.35 s` in `S28V` due to 3 metadata/count-corrupted rows), confirming why prefix span $S$ must always be summed directly from $(G_1, G_2, G_3, G_4)$.

### Millisecond-quantization & robustness suite

| Check / Sensitivity | Scored groups | `ORD_SHARE` Brier | Best simple ($b^*$) | $b^*$ Brier | `LAST_SHARE` Brier | `SORT_SHARE` Brier | Gain ($b^* - \text{ORD\_SHARE}$) |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| `gap_round_1ms` / `click_round_1ms_off0` / `off_half` | 124 | 0.183012 / 0.183231 / 0.182541 | `RAW_SORT` | 0.140246 / 0.139971 / 0.140349 | 0.210324 / 0.209959 / 0.207094 | 0.208660 / 0.208797 / 0.208471 | `-0.042766` / `-0.043260` / `-0.042192` |
| `gap_round_2ms` / `click_round_2ms_off0` / `off_half` | 124 | 0.184690 / 0.183741 / 0.181704 | `RAW_SORT` | 0.140151 / 0.140630 / 0.140177 | 0.207675 / 0.206111 / 0.207272 | 0.207776 / 0.207534 / 0.209407 | `-0.044539` / `-0.043111` / `-0.041527` |
| `gap_round_5ms` / `click_round_5ms_off0` / `off_half` | 124 | 0.184015 / 0.183240 / 0.184287 | `RAW_SORT` | 0.140018 / 0.139482 / 0.141012 | 0.207248 / 0.208665 / 0.207001 | 0.198551 / 0.200499 / 0.201043 | `-0.043997` / `-0.043758` / `-0.043275` |
| `gap_round_10ms` / `click_round_10ms_off0` / `off_half` | 124 | 0.184033 / 0.183555 / 0.182243 | `RAW_SORT` | 0.141050 / 0.142090 / 0.142690 | 0.204653 / 0.205305 / 0.200097 | 0.193811 / 0.191771 / 0.195060 | `-0.042983` / `-0.041465` / `-0.039553` |
| Neighbor count $k = 15$ | 124 | 0.186356 | `RAW_SORT` | 0.141057 | 0.212100 | 0.213133 | `-0.045299` |
| Neighbor count $k = 35$ | 124 | 0.181768 | `RAW_SORT` | 0.140733 | 0.205823 | 0.206801 | `-0.041036` |
| `2 ms` within-date near-copy dedup (`29` copies dropped) | 124 | 0.182733 | `RAW_SORT` | 0.139913 | 0.208082 | 0.208225 | `-0.042821` |
| Exclude `W04` slow openings ($G_1, G_2 \ge 220\text{ ms}$; `3,573` dropped) | 120 | 0.193728 | `RAW_SORT` | 0.168779 | 0.220953 | 0.220258 | `-0.024949` |
| Strict causal chronological past-only training | 121 | 0.201723 | `RAW_SORT` | 0.156028 | 0.219744 | 0.221288 | `-0.045695` |
| Unthresholded group support floor ($n_g \ge 1$) | 144 | 0.196631 | `RAW_SORT` | 0.157473 | 0.224868 | 0.214015 | `-0.039158` |
| Unfiltered `S782M` (`clean + contam`)* | 128 | 0.184483 | `RAW_SORT` | 0.143679 | 0.211819 | 0.211261 | `-0.040804` |
| Historical Watkins Caribbean `S28V` `1981–1995` (`1,973` calls) | 15 | 0.127166 | `RAW_SORT` | 0.134901 | 0.149477 | 0.155011 | `+0.007735` (`< 0.015`) |
| Zero-shot cross-ocean transfers (`6` directed pairs `A -> B`, `4`-baseline subset)** | 22–57 | `0.2995–0.4640` | `SORT_SHARE` or `SPAN` | `0.2260–0.2984` | `0.2457–0.5149` | `0.2495–0.3288` | `-0.061941` to `-0.238046` |

*\*Dated implementation note (2026-12-25):* In frozen plan commit `514b83aa2`, line 690 of `run.py` passed `ocean_tag="MED_ALL"` instead of `"MED"` when building the auxiliary `MED_ALL` sensitivity panel, causing `filter_supported_groups` (which iterates `OCEANS = ("CAR", "GAL", "MED")`) to omit `MED_ALL` in Sensitivity #6 before finishing `--score`. Changing that single tag string to `"MED"` left every primary rule, cohort, and score untouched and yielded the `128`-group `med_include_contam` row above (`-0.040804`).

*\*\*Cross-ocean baseline pool note (2026-12-26):* `_score_cross_ocean_transfer` in `run.py` compares `ORD_SHARE` against the four-baseline subset `{LAST_SHARE, SORT_SHARE, SPAN, PREVALENCE}` printed in the row above (`-0.061941` on `GAL -> MED` to `-0.238046` on `MED -> CAR`). In a post-score check across all nine `SIMPLE_BASELINES` (adding `RAW_SORT`, `RAW_LAST`, `RAW_FIRST`, `FIRST_SHARE`, and `MAX_SHARE`), `ORD_SHARE` loses on all 6 directed pairs by **`-0.071242` (`GAL -> CAR`, best `SORT_SHARE` `0.249456` vs `ORD_SHARE` `0.320699`) to `-0.289989` (`MED -> CAR`, best `RAW_SORT` `0.174041` vs `ORD_SHARE` `0.464030`)** (`CAR -> GAL` `-0.127752` vs `SORT_SHARE` `0.294341`; `CAR -> MED` `-0.166815` vs `RAW_LAST` `0.265807`; `GAL -> MED` `-0.076856` vs `RAW_SORT` `0.222606`; `MED -> GAL` `-0.119252` vs `RAW_SORT` `0.218126`).

---

## Individual call counterexamples (with exact source row locators)

1. **Fast regular opening continuing past click five (`CAR/2019-02-20`, `rsos211737_si_002.xlsx` sheet `FULL` row `12477`, `2019-02-20`, `NumClicks = 7`, $y = 0$):** Prefix gaps `(160.624, 162.829, 163.401, 172.995) ms` (`SPAN = 659.849 ms`). Dividing by `659.849 ms` gives shares `(0.2434, 0.2468, 0.2476, 0.2622)`, nearly identical to a slower terminating `5R` regular five-click coda with a slight final uptick. `ORD_SHARE` predicts $\hat{p} = 0.8800$ (squared error `0.7744`) and `LAST_SHARE` predicts `0.8000`, whereas `RAW_SORT` sees the rapid `~163 ms` raw intervals and predicts $\hat{p} = 0.0400$ (squared error `0.0016`).
2. **Slow five-click call terminating at click five (`CAR/2019-04-02`, `rsos211737_si_002.xlsx` sheet `FULL` row `13789`, `2019-04-02`, `NumClicks = 5`, $y = 1$; same pattern in `MED/2009-07-16`, `s782m_codas.csv` row `4804`, `nclicks = 5`, $y = 1$):** In `CAR` row `13789`, prefix gaps `(449.515, 415.134, 402.930, 401.774) ms` (`SPAN = 1,669.353 ms`) have shares `(0.2693, 0.2487, 0.2414, 0.2407)` that mimic an accelerating multi-click opening (`ORD_SHARE` $\hat{p} = 0.0400$, error `0.9216`), whereas `RAW_SORT` and `SPAN` both see the `1.67 s` slow pace and predict $\hat{p} = 1.0000$ (error `0.0000`). Likewise in `MED` row `2943` (`s782m_codas.csv`, `MED/2007-07-27`, `nclicks = 6`, $y = 0$), ultra-fast `(36.088, 25.709, 35.044, 46.267) ms` (`SPAN = 143.107 ms`, exact `143.1069 ms` from raw `(36.0876, 25.7085, 35.0439, 46.2669) ms`) has $q_4 = 0.3233$, fooling `ORD_SHARE` into $\hat{p} = 0.9200$ while `RAW_SORT` and `SPAN` predict `0.1200`.
3. **Where chronological share order *does* beat unordered shares (`MED/2013-07-15`, `s782m_codas.csv` row `1287`, `nclicks = 6`, $y = 0$; `GAL/2023-04-08`, `codasp.galapagos.20260423.csv` row `399`, `6` clicks, $y = 0$):** In `MED` row `1287`, gaps `(118.004, 90.002, 76.000, 82.005) ms` give shares `(0.3224, 0.2459, 0.2076, 0.2241)`. Sorting erases whether the `0.3224` share was an opening pause ($q_1$) or a terminal slowdown ($q_4$), so `SORT_SHARE` predicts $\hat{p} = 0.8000$ while `ORD_SHARE` predicts `0.0800`. This explains `ORD_SHARE`'s `+0.0251` lead over `SORT_SHARE`, even though discarding raw tempo costs far more overall.

---

## Limits, credits, and what to preserve

- **What this settles and what stays open:** Tempo-normalized four-gap prefix order is retired as a competitive standalone predictor of click-five call termination against raw-interval baselines. Any future Stage 2 prefix-ending test must include **both** scale-free (`LAST_SHARE`, `SORT_SHARE`) and scale-preserving (`SPAN`, `RAW_SORT`) baselines in its primary pool, because dividing by prefix span can create an apparent sequence-order win inside normalized space while throwing away the dominant tempo predictor. Whether raw chronological order (`RAW_ORD`, `0.126450` vs `0.140071` `RAW_SORT`, `+0.013621`) reflects within-caller motor planning beyond coda-type mixture requires independently localized single-caller continuous audio with blind boundary checks ([T03 · Endings](../current/endings.md)), since catalogue click counts depend on human/automated coda segmentation and carry zero listener or semantic evidence.
- **Researcher credits:** Eastern Caribbean codas from [S28V](../../SOURCES.md#s28v-caribbean-repertoires) (Vachon, Hersh, Rendell, Gero & Whitehead 2022, *R. Soc. Open Sci.* 9:211737, CC BY 4.0, Dominica Sperm Whale Project & 2019–2020 Caribbean survey teams); Mediterranean codas from [S782M](../../SOURCES.md#s782m-mediterranean-dialects) (Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis & Rendell 2026, OSF `hvj6k`, CC BY-SA 4.0, Balearic & Hellenic survey teams); 2023 Galápagos codas from [S03](../../SOURCES.md#s03-galapagos-codas) (Beguš 2026, OSF `tgn2u`; no separate dataset license listed on OSF — aggregate statistics only, zero raw rows redistributed).

## Reproduction

Place `rsos211737_si_002.xlsx`, `s782m_codas.csv`, and `codasp.galapagos.20260423.csv` in an external directory `$D` outside the repository checkout (pinned SHA-256 digests in [fifth-click-ending.sha256](../../experiments/fifth-click-ending/fifth-click-ending.sha256)):

```sh
python3 -I experiments/fifth-click-ending/run.py --self-test
python3 -I experiments/fifth-click-ending/run.py --score "$D" --out "$D/results.json"
python3 -I experiments/fifth-click-ending/recount.py "$D" "$D/results.json"
```

Expect `SELF_TEST PASS` and `PASS 8193 calls 124 groups ORD_SHARE=0.182892 RAW_SORT=0.140071 gain=-0.042821 CI95=[-0.055628,-0.030293] L1O=[-0.044433,-0.041168] decoy_p=1.0000 REFUTED`. `recount.py` independently verifies (`< 1e-12` exact `Fraction` agreement) cohort eligibility and disjoint connected-component counts, all 13 primary representations, all 124 per-component Brier scores, all 124 full-refit L1O deletions, the 4,000-draw adaptive and fixed component-bootstrap CIs, the 24 test-order permutations and reversal, native integer-grid counts, all 12 millisecond-quantization runs, and all 200 cross-group structural decoys; the auxiliary robustness rows ($k \in \{15, 35\}$, `2 ms` near-copy deduplication, excluding `W04` slow openings, strict chronological past-only training, unthresholded $n_g \ge 1$, unfiltered `S782M` `clean + contam`, historical Watkins `S28V` `1981–1995`, and the `6` cross-ocean transfers) are single-implementation sensitivity checks in `run.py`.
