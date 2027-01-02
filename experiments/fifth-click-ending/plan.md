# Pre-registered plan: Does four-gap chronological order add to tempo-normalized shares when forecasting call termination at click five?

- **Date frozen:** 2026-12-25 (before running `--score` or inspecting any real cue–outcome association)
- **Branch:** `research/fifth-click-ending`
- **Owner:** `@apodgaiko` (prepared with Antigravity, Gemini 4 Carbon, effort `high`)
- **Stage:** Stage 2 · Pattern (*"Forecast the sound itself: how a call continues and ends"*), paired with a Stage 1/2 precision and millisecond-quantization measurement audit. Zero listener, movement, or semantic claims.

---

## 1. Scientific question, closest prior work, and competing explanations

At **click five** of any sperm whale coda that has reached at least five clicks (`nClicks >= 5`), four inter-click intervals $(g_1, g_2, g_3, g_4)$ have elapsed with prefix span $s = g_1 + g_2 + g_3 + g_4$. Nothing after click five is observable. We ask:

> **Does the chronological sequence of all four relative gap shares $(g_1/s, g_2/s, g_3/s, g_4/s)$ improve out-of-group probability forecasts of immediate call termination at click five ($y = 1$ if $\text{nClicks} = 5$, $y = 0$ if $\text{nClicks} \ge 6$) by at least $K^* = 0.015$ Equal-Group Brier units beyond the strongest simple baseline — explicitly including the fourth gap's relative share $g_4/s$ alone and the sorted multiset of shares $\text{sort}(g_1/s, g_2/s, g_3/s, g_4/s)$?**

### Closest prior studies and shared encounters
1. **[W01 · Closing slowdown](../../discoveries/closing.md)** (and sensitivity checks [#786](https://github.com/DenisSergeevitch/whales2human/pull/786), [#1299](https://github.com/DenisSergeevitch/whales2human/pull/1299)): fires only from click nine onward (`click >= 9`) in rapid sequences. Most multi-click codas (`5` to `8` clicks) end before click nine and are outside `W01`.
2. **[W04 · Fourth-click forecast](../../discoveries/fourth-click.md)** ([#557](https://github.com/DenisSergeevitch/whales2human/pull/557)) and **[W04 fifth-click follow-up](../../discoveries/fourth-click-fifth.md)** ([#1342](https://github.com/DenisSergeevitch/whales2human/pull/1342)): restricted to slow `1+1+...` openings ($g_1 \ge 220\text{ ms}, g_2 \ge 220\text{ ms}$; 35 primary sharp calls in `#1342`, zero eligible calls in the Mediterranean) predicting $\text{nClicks} \ge 7$ from a raw millisecond cut ($g_4 < 130\text{ ms}$). Here all rhythm classes enter at click five, the target is immediate termination ($\text{nClicks} = 5$ vs $\ge 6$), and a pre-registered sensitivity removes all $g_1, g_2 \ge 220\text{ ms}$ openings.
3. **[T-1996 · Four-click archive attribution](../../theories/current/four-gap-order.md)** ([#1996](https://github.com/DenisSergeevitch/whales2human/pull/1996)): classified source archive (`BAL` vs `CAR`) on completed four-click calls (`nClicks == 4`) in `S19`. Post-score review showed that a single tempo-normalized share ($g_3/s$) outperformed raw ordered gaps (`89.08%` vs `84.63%`) and left only `+0.35 pp` for all three ordered shares (`89.42%`), while `BAL` and `CAR` differed sharply in `1 ms` grid membership. Here zero four-click calls enter (`nClicks >= 5` only), archive attribution is never predicted (every forecast is strictly within-ocean out-of-group), and tempo-normalized single-share, sorted-share, and millisecond-quantization baselines are frozen in advance.
4. **Open [#99](https://github.com/DenisSergeevitch/whales2human/pull/99)** (click-four prefix vs raw total span on `S01` + `S02`), **[T-1048 · Sixth-abroad](../../theories/failed/sixth-abroad.md)** (same-clan vs pooled-clan oracle `12-NN` on `S02`), **[T-1762 · Rhythm universals](../../theories/current/rhythm-universals.md)** (retrospective terminal-gap lengthening across `S02`, `S782M`, `S28V`), and **open [#2850](https://github.com/DenisSergeevitch/whales2human/pull/2850)** (length-conditioned scalar $\log \text{ICI}_{\text{last}}$ vs mean opening tempo). None tests whether 4-gap prefix order beats $g_4/s$ or sorted shares when forecasting click-five termination.

### Prediction–rival matrix

| Explanation | Prediction for `ORD_SHARE` vs `B_simple` | Disagreement observation |
| --- | --- | --- |
| **`H_order` (Ordered 4-gap prefix trajectory)** | `ORD_SHARE` lowers Equal-Group Brier error by $\ge K^* = 0.015$ (`95% CI` lower bound $> 0$, upper bound $\ge 0.015$), beats structural decoys ($p < 0.025$), and stays $> 0$ across all 124 full-refit group omissions. | Calls sharing $g_4/s$ or sorted multiset $\text{sort}(g/s)$ (e.g., early-long `1+1+3` vs decelerating or interior-shifted prefixes) differ systematically in stopping at click five. |
| **`H_simple` (Rival 1: Terminal-share or multiset sufficiency)** | Either $g_4/s$ (`LAST_SHARE`, capturing terminal slowdown when click five is final) or $\text{sort}(g_1/s \dots g_4/s)$ (`SORT_SHARE`, capturing unevenness without order) absorbs the signal, leaving `ORD_SHARE` gain upper 95% bound $< K^* = 0.015$ (`REFUTED`). | `ORD_SHARE` improves by $< 0.015$ Brier over $\min_{b \in B_{\text{simple}}} \text{Brier}(b)$, with 95% CI strictly below `0.015`. |
| **`H_grid` (Rival 2: Timestamp quantization / recording habit)** | Apparent order advantage collapses once intervals or cumulative click arrival times are rounded to common `1 ms`, `2 ms`, `5 ms`, or `10 ms` grids, or fires equally on cross-group structural decoys. | Quantization sensitivity suite (`gap_round` and `click_round` at offsets `0` and `grid/2`) and `200` cross-group derangement decoys. |

### Progress-bar status and prior exposure
Because `S28V`, `S782M`, and `S03` have all been used in this repository for other questions (`T-1762`, `T-1852`, `T-962`, `T-2603`), this study is an **exploratory reanalysis of previously studied public catalogues** under a plan frozen before scoring this question; it cannot pass a new biological transfer check on the translation progress bar (`README.md` and `assets/` remain untouched). Before freezing this plan, only file checksums, column headers, unit-consistency diagnostics, group counts, marginal $y$ prevalences, and blind within-group outcome-randomized `--design` simulations (`"real_outcome_scored": false`) were inspected.

---

## 2. Sources, overlap audit, and exact eligibility rules

All raw inputs stay outside Git and are verified by SHA-256 before any row is parsed:

| Panel | Source ID & Credit | File & Pinned SHA-256 | License | Cohort & Overlap Audit |
| --- | --- | --- | --- | --- |
| **`CAR`** | [S28V](../../SOURCES.md#s28v-caribbean-repertoires) · Vachon, Hersh, Rendell, Gero & Whitehead (2022); DSWP & 2019–2020 Caribbean survey teams | `rsos211737_si_002.xlsx` (sheet `FULL`, resolved via `xl/workbook.xml` -> `rId2`) · `0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8` | CC BY 4.0 | Years `2018–2020` only (`7,398` raw rows). **Zero date overlap** with `S01` (`2005–2016`), `S19A` (`2014–2016`), `S04` (`2018-05-20`/`23`), `S782M`, or `S03`. (`1981–1995` Watkins rows, `2,040` raw, scored separately in sensitivity `CAR_HIST`; `2005–2016` rows excluded.) |
| **`MED`** | [S782M](../../SOURCES.md#s782m-mediterranean-dialects) · Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis & Rendell (2026); Balearic & Hellenic survey teams | `s782m_codas.csv` (`hvj6k`) · `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` | CC BY-SA 4.0 | `codacontam == "clean"` (`4,879` of `5,291` raw rows; unfiltered `5,291` checked in sensitivity `MED_ALL`). **Zero date overlap** with `CAR` or `GAL`. Four-click Balearic rows that recur in `S19` (`#1996`) are excluded by `nClicks >= 5`. |
| **`GAL`** | [S03](../../SOURCES.md#s03-galapagos-codas) · Beguš (2026), 2023 Galápagos campaign | `codasp.galapagos.20260423.csv` (`tgn2u`) · `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d` | No separate dataset license listed on OSF (aggregates only) | All `2023-02-15` to `2023-05-04` rows (`687` raw). **Zero date or recording overlap** with `S02` (`1978–2017`), `S19`, `S28V`, `S01`, or `S782M`. |

### Exact parsing, connected-component grouping, and eligibility rules
1. **Nanosecond conversion:** Every non-empty, non-`NA` interval string $v$ with $\text{Decimal}(v) > 0$ is converted to integer nanoseconds via half-even rounding:
   $$G = \text{round\_half\_even}(\text{Decimal}(v) \times 10^9).$$
2. **Connected recording/date/repertoire components (built before length filtering):**
   - In **`CAR`** (over all `7,398` rows in `2018–2020`, and separately over `1981–1995` for `CAR_HIST`), form an undirected graph linking calendar date `D:YYYY-MM-DD` (from `Year`, `Month`, `Day`) to `R:<REC>`, `G:<FVgrp>`, and `O:<FVgvOLD>` whenever non-empty and not in `{"NA", "UNK", "0", "0.0"}`.
   - In **`MED`** (over all `5,291` rows of `S782M`), link calendar date `D:YYYY-MM-DD` (from `year`, `month`, `day`) to `F:<file>` and `G:<grpvar>` whenever non-empty and $\ne \text{"NA"}$.
   - In **`GAL`** (no separate file/repertoire columns), normalize `YYYYMMDD` to `YYYY-MM-DD`; each calendar date forms one component `GAL/YYYY-MM-DD`.
   - Name each component `<OCEAN>/<earliest_date>` (breaking any same-earliest-date tie by `_<min_csv_row>`).
3. **Call eligibility (strictly causal at click five):**
   - **Click count and integrity:**
     - `CAR`: `NumClicks >= 5` and exact count of positive `ICI1..ICI40` equals `NumClicks - 1` (excludes `707` rows with `< 5` clicks and `3` count-mismatch rows in `S28V`).
     - `MED`: `codacontam == "clean"`, `nclicks >= 5`, and exact count of positive `ICI1..ICI9` equals `nclicks - 1` (excludes `3,714` clean rows with `< 5` clicks and `1` count-mismatch row).
     - `GAL`: contiguous positive `ICI1..ICI_{n-1}` with zero interior empty cells and $n \ge 5$ (excludes `302` rows with `< 5` clicks; `0` interior-hole rows exist).
   - **Physical minimum opening spacing:** All four prefix intervals observed by click five must satisfy $G_1, G_2, G_3, G_4 \ge 15{,}000{,}000\text{ ns}$ (`15 ms`, screening sub-millisecond artifacts and double marks without inspecting `ICI5+`, which lie after prediction time; excludes `4` rows in `CAR`, `0` in `MED`, `5` in `GAL`).
   - **Target label:** $y = 1$ if total clicks $= 5$ (call ends at click five); $y = 0$ if total clicks $\ge 6$ (at least one more click follows). Zero abstentions among eligible calls.
4. **Component support floor:** Retain connected components $g$ with $n_g \ge 5$ eligible calls for primary evaluation (`57` `CAR` + `45` `MED` + `22` `GAL` = **`124` independent groups**, **`8,193` calls**: `5,534` ending at click five, `2,659` continuing; unthresholded $n_g \ge 1$, `144` groups / `8,231` calls, is scored in sensitivity `unthresholded_min1`).

---

## 3. Exact representations, out-of-group estimator, and scoring metrics

For each eligible call with prefix $(G_1, G_2, G_3, G_4)$ in nanoseconds, let $S = G_1 + G_2 + G_3 + G_4$ (computed directly from the four intervals, never from the rounded/full-call `TotalDur`/`duration`/`codadur` column, which the blind unit audit showed differs by $> 1\text{ ms}$ on `203` `S28V`, `7` `S782M`, and `1` `S03` rows and includes future clicks). Define integer share nanounits (`SHARE_SCALE = 10^9`):
$$q_i = \left\lfloor \frac{G_i \times 10^9 + \lfloor S / 2 \rfloor}{S} \right\rfloor \quad (i = 1, 2, 3, 4).$$

### Primary candidate and 9 simple baselines (`B_simple`)
- **Candidate `ORD_SHARE`:** $(q_1, q_2, q_3, q_4)$ — all four relative shares in chronological order.
- **Simple baseline pool `B_simple` (9 baselines):**
  1. `LAST_SHARE`: $(q_4,)$ — fourth gap's share of elapsed prefix duration ($g_4/s$).
  2. `FIRST_SHARE`: $(q_1,)$ — first gap's share ($g_1/s$).
  3. `MAX_SHARE`: $(\max(q_1, q_2, q_3, q_4),)$ — largest gap's share.
  4. `SORT_SHARE`: $\text{sort}(q_1, q_2, q_3, q_4)$ — all four relative shares sorted ascending (tempo-normalized multiset, zero order).
  5. `RAW_SORT`: $\text{sort}(G_1, G_2, G_3, G_4)$ — raw nanosecond intervals sorted ascending (tempo + multiset, zero order).
  6. `SPAN`: $(S,)$ — total four-gap prefix span in nanoseconds.
  7. `RAW_LAST`: $(G_4,)$ — fourth gap in nanoseconds.
  8. `RAW_FIRST`: $(G_1,)$ — first gap in nanoseconds.
  9. `PREVALENCE`: training-pool mean $\bar{y}_{\text{train}}$ (0-feature constant baseline).

### Secondary mechanistic and permutation comparators
- `RAW_ORD`: $(G_1, G_2, G_3, G_4)$ — raw ordered intervals without tempo normalization.
- `EDGE_SHARES`: $(q_1, q_4)$ — ordered first and fourth gap shares only.
- `SORT3_PLUS_LAST`: $(\text{sort}(q_1, q_2, q_3), q_4)$ — unordered multiset of the first three shares plus the ordered fourth share (isolating pure ordering of the opening three gaps at fixed $q_4$ and fixed multiset).
- `PERM24_MEAN`: mean loss across all $4! = 24$ test-time permutations $(q_{\pi(1)}, q_{\pi(2)}, q_{\pi(3)}, q_{\pi(4)})$ against the `ORD_SHARE` training library.
- `PERM6_FIX_Q4`: mean loss across all $3! = 6$ test-time permutations of $(q_1, q_2, q_3)$ holding $q_4$ fixed against the `ORD_SHARE` training library.
- `REVERSED`: time-reversed test shares $(q_4, q_3, q_2, q_1)$ against the `ORD_SHARE` training library.

### Exact permutation-invariant Leave-One-Group-Out (`LOGO`) $k$-NN estimator ($k = 25$)
Within each ocean $o \in \{\text{CAR}, \text{GAL}, \text{MED}\}$, each retained component $g$ is predicted strictly from the training library $\mathcal{T}_{o,-g} = \bigcup_{g' \in o,\, g' \ne g} g'$ (zero shared dates, files, or repertoires). For query feature vector $x_i$ and every training call $j \in \mathcal{T}_{o,-g}$ with feature $x_j$ and label $y_j \in \{0, 1\}$:
1. Compute exact integer Manhattan distance $d_{i,j} = \sum_{c} |x_{i,c} - x_{j,c}|$.
2. Let $k_{\text{eff}} = \min(k, |\mathcal{T}_{o,-g}|)$ ($k = 25$) and let $d^*$ be the $k_{\text{eff}}$-th smallest distance among $\{d_{i,j}\}$.
3. Let $n_{<} = |\{j : d_{i,j} < d^*\}|$, $\text{pos}_{<} = \sum_{d_{i,j} < d^*} y_j$, $n_{=} = |\{j : d_{i,j} = d^*\}|$, and $\text{pos}_{=} = \sum_{d_{i,j} = d^*} y_j$. Split remaining $k_{\text{eff}} - n_{<}$ slots equally across the boundary tie shelf:
   $$\hat{p}_i = \frac{\text{num}_i}{\text{den}_i}, \quad \text{num}_i = \text{pos}_{<} \cdot n_{=} + (k_{\text{eff}} - n_{<}) \cdot \text{pos}_{=}, \quad \text{den}_i = k_{\text{eff}} \cdot n_{=}.$$
   For `PREVALENCE`, $\text{num}_i = \sum_{j \in \mathcal{T}_{o,-g}} y_j$ and $\text{den}_i = |\mathcal{T}_{o,-g}|$.
4. **Group Brier loss:** $B_g(r) = \frac{1}{n_g} \sum_{i \in g} (y_i - \hat{p}_i)^2$.
5. **Primary benchmark score (Equal-Group Brier across all $G = 124$ groups):**
   $$\overline{B}(r) = \frac{1}{G} \sum_{g=1}^{G} B_g(r), \qquad \Delta_{\text{obs}} = \min_{b \in B_{\text{simple}}} \overline{B}(b) - \overline{B}(\text{ORD\_SHARE}).$$
   Positive $\Delta_{\text{obs}}$ means `ORD_SHARE` lowers squared probability error below **every** simple baseline in $B_{\text{simple}}$. Equal-Ocean Brier ($\frac{1}{3}\sum_{o} \overline{B}_o(r)$), per-ocean Brier, and Balanced Accuracy ($\frac{1}{2}(\text{TPR}_o + \text{TNR}_o)$, predicting $1$ if $2\,\text{num}_i > \text{den}_i$, $0$ if $2\,\text{num}_i < \text{den}_i$, and $0.5$ credit if $2\,\text{num}_i = \text{den}_i$) are reported alongside.

---

## 4. Explicit PRNG specification, uncertainty, structural decoys, and decision rule

### Portable 64-bit SplitMix64 PRNG (no library RNG used anywhere)
Let $\text{MASK64} = 2^{64} - 1$. Initialize $\text{state} \leftarrow \text{seed} \bmod 2^{64}$. Each call `next_u64()`:
1. $\text{state} \leftarrow (\text{state} + \text{0x9E3779B97F4A7C15}) \mathbin{\&} \text{MASK64}$
2. $z \leftarrow (((\text{state} \oplus (\text{state} \gg 30)) \times \text{0xBF58476D1CE4E5B9}) \mathbin{\&} \text{MASK64})$
3. $z \leftarrow (((z \oplus (z \gg 27)) \times \text{0x94D049BB133111EB}) \mathbin{\&} \text{MASK64})$
4. Return $(z \oplus (z \gg 31)) \mathbin{\&} \text{MASK64}$.

`rand_int(n)` draws $x = \text{next\_u64()}$ repeatedly until $x < \lfloor 2^{64} / n \rfloor \cdot n$, then returns $x \bmod n$ (exact uniform, zero modulo bias). `shuffle(A)` applies Fisher–Yates from $i = |A| - 1$ down to $1$ swapping $A[i] \leftrightarrow A[\text{rand\_int}(i + 1)]$. `derangement(n)` draws `shuffle([0..n-1])` until $\pi[u] \ne u$ for all $u$.

### Uncertainty, leave-one-group-out refits, and structural decoys
1. **Conservative adaptive 4,000-draw group bootstrap (`BOOT_SEED = 2026122501`):** Order the $G = 124$ groups lexicographically by `group_id`. For $b = 0, \dots, 3999$, draw $I_b = [\text{rand\_int}(G) \text{ for } \_ \text{ in } 1..G]$ and compute the adaptive gain
   $$\Delta^{(b)}_{\text{adapt}} = \min_{m \in B_{\text{simple}}}\left(\frac{1}{G}\sum_{i \in I_b} B_i(m)\right) - \frac{1}{G}\sum_{i \in I_b} B_i(\text{ORD\_SHARE}),$$
   re-selecting the winning simple baseline inside every resample (paired bootstrap against the fixed full-sample winner $b^*$ is reported beside it). Sort the 4,000 values $\Delta_{(0)} \le \dots \le \Delta_{(3999)}$; the 95% CI is $[L, U] = [\Delta_{(100)}, \Delta_{(3899)}]$.
2. **Exact full-refit Leave-One-Group-Out (`L1O`, all 124 groups):** For each omitted group $g^* \in \{1, \dots, 124\}$, remove $g^*$ completely from **both** its ocean's $k$-NN training pools and the evaluation average across the remaining $123$ groups, and compute $\Delta_{-g^*} = \min_{b \in B_{\text{simple}}} \overline{B}_{-g^*}(b) - \overline{B}_{-g^*}(\text{ORD\_SHARE})$. Let $\Delta_{\text{L1O,min}} = \min_{g^*} \Delta_{-g^*}$.
3. **Cross-group structural decoy derangements (`M_DECOY = 200`, `DECOY_SEED = 2026122502`):** In each replicate $r = 1, \dots, 200$, for each ocean $o$ in alphabetical order `("CAR", "GAL", "MED")` with lexicographically sorted groups $g_0, \dots, g_{G_o - 1}$, draw $\pi = \text{derangement}(G_o)$ and pair group $u$'s first $m = \min(n_u, n_{\pi(u)})$ real 4-gap prefixes with group $\pi(u)$'s first $m$ real outcomes $y$ (preserving real rhythm geometry and real within-day bout autocorrelation while breaking call-level alignment). Score LOGO $k$-NN across all 124 decoy groups ($m \ge 5$ holds for all 124 groups in every draw) and compute $p_{\text{decoy}} = \frac{1 + |\{r : \Delta_{\text{decoy}}^{(r)}(b^*) \ge \Delta_{\text{obs}}\}|}{201}$ alongside decoy call counts, mean, SD, and range (plus adaptive-min decoy $p$).

### Frozen three-state decision rule ($K^* = 0.015$ Equal-Group Brier units)
- **`REFUTED`:** $U < 0.015$ (the 95% adaptive bootstrap upper bound lies strictly below $K^* = 0.015$, ruling out a $\ge 0.015$ Brier reduction over the simple baselines).
- **`CONFIRMED`:** $U \ge 0.015$, $L > 0$, $p_{\text{decoy}} < 0.025$, and $\Delta_{\text{L1O,min}} > 0$.
- **`INCONCLUSIVE`:** $U \ge 0.015$ while $L \le 0$, $p_{\text{decoy}} \ge 0.025$, or $\Delta_{\text{L1O,min}} \le 0$.

These three states are mutually exclusive and exhaustive.

---

## 5. Blind `--design` power calibration and pre-scoring log (`design.json`)

Before running `--score`, `python3 -I experiments/fifth-click-ending/run.py --design "$D"` shuffled outcomes $y$ within each group on load (`DESIGN_SEED = 2026122500`, `"real_outcome_scored": false`), verified all column units/signs (`0` negative ICIs, `0` cross-ocean shared dates), confirmed `124` independent groups (`57 CAR`, `45 MED`, `22 GAL`; $45.7\%\text{–}72.4\%$ positive prevalence; maximum single-group weight $1/124 = 0.81\%$), and ran blind Monte Carlo calibration:

- **Pre-scoring calibration note (2026-12-25, before any real outcome score existed):** An initial blind `--design` run at $k = 15, K^* = 0.010$ gave median adaptive 95% CI half-widths of `0.00531` (sharp order-invariant null) and `0.00718` (white-noise $y$-permutation null against zero-variance `PREVALENCE`), exceeding $0.5 \times 0.010 = 0.0050$. Setting primary $k = 25$ (keeping $k \in \{15, 35\}$ as pre-registered sensitivities) and $K^* = 0.015$ ($\sim 6.6\%$ of baseline Brier variance; $0.5\,K^* = 0.0075$) before unblinding gave:
  - `null_within_group_y_perm` (`30` worlds): median half-width **`0.006983`** ($0.4655\,K^* < 0.5\,K^*$), **`30/30` `REFUTED`**, `0` `CONFIRMED`, `0` `INCONCLUSIVE`.
  - `null_sharp_order_invariant` (`30` worlds): median half-width **`0.004313`** ($0.2875\,K^* < 0.5\,K^*$, max `0.005560`), **`30/30` `REFUTED`**, `0` `CONFIRMED`, `0` `INCONCLUSIVE`.
  - Pure interior-order witnesses `(a, d, b, c)` vs `(a, b, d, c)` (identical $q_1, q_4$, max share, `SORT_SHARE`, and `SPAN`; `30` worlds each at mean planted gains `+0.0313` and `+0.1020`): **`30/30` `CONFIRMED`** in both, `0` `INCONCLUSIVE`.

---

## 6. Pre-registered precision, quantization, and robustness checks

1. **Native grid and quantization suite (`1 ms`, `2 ms`, `5 ms`, `10 ms`):**
   - Count exact integer-grid membership of $(G_1, G_2, G_3, G_4)$ in each ocean.
   - Re-run full LOGO scoring after (a) rounding each gap independently (`round_half_even_int`) to `1, 2, 5, 10 ms` and (b) rounding cumulative click timestamps $T_0 \dots T_4$ to `1, 2, 5, 10 ms` at grid offsets `0` and `grid/2`.
2. **Robustness sensitivities:**
   - Neighbor count $k \in \{15, 35\}$;
   - Within-date `2 ms` full-coda near-copy deduplication;
   - Excluding all `W04` slow openings ($G_1 \ge 220\text{ ms}$ and $G_2 \ge 220\text{ ms}$);
   - Strict causal chronological past-only training ($\max\text{date}(g_{\text{train}}) < \min\text{date}(g_{\text{test}})$, $\ge 25$ training calls);
   - Unthresholded group floor $n_g \ge 1$ (`144` groups);
   - Unfiltered `S782M` (`clean + contam`);
   - Standalone historical Watkins Caribbean `S28V 1981–1995` (`CAR_HIST`);
   - All 6 directed zero-shot cross-ocean transfers (`A -> B`).
3. **Independent verification:** A second standalone script `recount.py` (no imports from `run.py`, separate parser, exact `Fraction`/`Decimal` arithmetic) must reproduce cohort counts, all representation scores, bootstrap CI, full-refit L1O bounds, structural decoys, quantization checks, and verdict (`PASS`).

## 7. Exact commands

```sh
python3 -I experiments/fifth-click-ending/run.py --self-test
python3 -I experiments/fifth-click-ending/run.py --design "$D" --out experiments/fifth-click-ending/design.json
python3 -I experiments/fifth-click-ending/run.py --score "$D" --out "$D/results.json"
```
