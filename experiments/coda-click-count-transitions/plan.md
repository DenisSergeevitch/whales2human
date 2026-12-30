# Pre-Registered Plan: Click-Count Jump Locality and Up-vs-Down Asymmetry Across Oceans

Date: 2026-12-28
Owner: @lebedevilya with Antigravity
Status: Frozen pre-registration (committed prior to writing or running `score.py`)
Framing: Exploratory reanalysis of familiar public sperm-whale coda catalogues (`S19A`, `S782M`, `S02`); no discovery claim or progress-bar change.

## 1. Scientific Question

When a sperm whale switches coda click count ($n_t \neq n_{t+1}$) within a contiguous sequence or bout—after removing trivial self-repetition ($n_t = n_{t+1}$) via the **run-collapsed jump chain**—we ask two questions across oceans:

1. **Step-size locality:** Is the mean absolute click-count jump $|n_{t+1} - n_t|$ significantly smaller than expected under a within-bout **run-collapsed jump-chain permutation null** that preserves each bout's exact multiset of run-collapsed click-count states while forbidding adjacent equal states?
2. **Up-vs-down directional asymmetry:** Among click-count jumps ($n_t \neq n_{t+1}$), do whales step **up** ($n_{t+1} > n_t$) more often than **down** ($n_{t+1} < n_t$), or vice versa, tested against an exact **within-date time-reversal sign-flip null** ($p_{\text{rev}}$)?

## 2. Inputs and Pinned SHA-256 Hashes

All inputs reside outside the repository under `$D` and are verified by SHA-256 before scoring:

| Role | Source ID | File | SHA-256 |
| --- | --- | --- | --- |
| Primary 1 (chronological, tagged) | `S19A` | `S19A/dswp-2014-2016-retagged-maor-2025.csv` | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| Primary 2 (recording-file ordered) | `S782M` | `S782M/data_MedSpermWhales_AnalysedCodas.csv` | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` |
| Secondary (encounter-ordered, no timestamps) | `S02` | `S02/pacific_coda_data.csv` | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` |

`S01/DominicaCodas.csv` is explicitly excluded because T-3592 proved its row order is sorted by ascending click count.

## 3. Hygiene, Deduplication, and Sequence Construction

### Primary 1: `S19A` (Dominica, Atlantic)
- **Focal filter:** Retain only focal-whale codas (`float(Focal) == 1.0`).
- **Validity:** Require integer `nClicks >= 2` and finite float `TsTo`.
- **Cross-tag deduplication:** Exclude the 1-indexed second-view line numbers listed by `tools/coda-pairs.csv` (matching `tools/coda_pairs.py` `second("S19A")`, where line 1 is the CSV header), so no coda recorded on two simultaneous tags is counted twice.
- **Single-tag duplicate check:** Within each `Tag`, after sorting chronologically by `(TsTo, line_number)`, drop any subsequent row with identical `nClicks` and `|TsTo_i - TsTo_prev| <= 0.05 s` (or identical `TsTo` and all `ICI1..ICI_{n-1}` within `<= 0.002 s`), keeping the first row. Report the count of removed single-tag duplicates.
- **Date cluster key:** Tag-day `Tag[:-1]` (avoiding the `#1290` Hebrew month-name split in raw `Date`).
- **Bout segmentation:** Within each `Tag` in chronological `(TsTo, line_number)` order, split into contiguous bouts whenever the inter-coda onset gap `TsTo_{k+1} - TsTo_k > 10.0 s`. Sensitivity checks also evaluate `5.0 s` and `20.0 s` bout-gap thresholds.

### Primary 2: `S782M` (Mediterranean: `BAL` and `HEL`)
- **Contamination filter:** Retain only rows with `codacontam == "clean"`.
- **Validity:** Require integer `nclicks >= 2` and `loc` in `{"BAL", "HEL"}`.
- **Deduplication:** Exclude the 33 T-3340 second-view `codanum` rows (`135–148, 278, 279, 1029, 1030, 1032–1038, 2976, 3090–3092, 3095, 3096, 5917, 6101`), which removes all 19 exact-duplicate Balearic rows plus 14 near-duplicate re-marked rows while keeping the first row of each pair. Also check for any remaining exact-duplicate `(date, loc, file, nclicks, ICI1..ICI_{n-1})` rows and drop second copies if present.
- **Date cluster key:** `(loc, year, month, day)`.
- **Sequence construction:** Within each recording file `(loc, year, month, day, file)`, order rows by `(int(codanum), line_number)`. Each recording file forms one recording-ordered sequence (no per-coda timestamps exist in `S782M`).
- **Required splits & sensitivity:** Report pooled `S782M`, separate `BAL` (Balearic) and `HEL` (Hellenic) subsets, and a `codamax >= 0.80` high-confidence sensitivity check.

### Secondary: `S02` (Pacific, encounter-order without timestamps)
- **Validity:** Require valid ISO calendar `date` (`YYYY-MM-DD`, rejecting malformed/non-ISO dates) and integer `nclicks >= 2`.
- **Exact deduplication:** Within each `(date, loc, grpvar)` encounter, drop exact-duplicate rows with identical `(nclicks, duration, ICI1..ICI_{n-1})`, keeping the first occurrence.
- **Date cluster key:** `(date, loc)`.
- **Sequence construction:** Within each encounter `(date, loc, grpvar)`, order rows by `(int(coda_number), line_number)`. Explicitly labeled encounter-order without timestamps; reported for secondary comparison only and excluded from the primary cross-ocean verdict.

## 4. Run-Collapsed Jump Chain and Null Models

For each sequence/bout of click counts $c_1, \dots, c_m$:
1. Collapse consecutive identical values into the **run-collapsed jump chain** $r_1, \dots, r_L$ with $r_j \neq r_{j+1}$ for all $1 \le j \le L - 1$.
2. Sequences with $L < 2$ contain zero click-count switches and are excluded. Each eligible sequence contributes $J_b = L_b - 1$ jumps.

### Estimand 1: Step-Size Locality ($\Delta_{\text{step}}$)
- Observed mean absolute step:
  $$\text{obs\_mean\_abs\_step} = \frac{1}{N_{\text{jumps}}} \sum_{b} \sum_{j=1}^{L_b - 1} |r_{b,j+1} - r_{b,j}|$$
- **Run-collapsed valid-jump permutation null ($M = 2000$ permutations, fixed seed `20261228`):**
  For each bout $b$ and permutation $m$:
  - If $L_b = 2$, the multiset has 2 distinct elements and $|r_2 - r_1|$ is invariant under all valid permutations.
  - If $L_b \ge 3$, sample uniformly from the space of valid jump-chain permutations of the multiset $\{r_{b,1}, \dots, r_{b,L_b}\}$ (permutations with no adjacent equal states):
    1. Attempt up to 50 uniform Fisher-Yates shuffles; accept the first shuffle with no adjacent equal states (exact i.i.d. uniform draw).
    2. If 50 shuffles do not yield a valid jump chain (long or high-multiplicity alternating bouts), run $4 L_b$ steps of symmetric Metropolis-Hastings MCMC from the current valid state using three equally weighted symmetric moves—(a) swap $(i, j)$, (b) reverse subarray $[i..j]$, (c) remove index $i$ and reinsert at $p \neq i$—accepting iff no adjacent equal states are created (uniform stationary distribution on valid jump chains).
  - Compute $\text{null\_mean\_abs\_step}_m$ across all bouts in permutation $m$, and $\text{null\_mean\_abs\_step} = \frac{1}{M}\sum_{m=1}^M \text{null\_mean\_abs\_step}_m$.
- Primary locality statistic:
  $$\Delta_{\text{step}} = \text{obs\_mean\_abs\_step} - \text{null\_mean\_abs\_step}$$
  ($\Delta_{\text{step}} < 0$ indicates smaller jumps than expected under the run-collapsed null).
- Two-sided permutation p-value:
  $$p_{\text{step}} = \frac{1 + \sum_{m=1}^M \mathbf{1}\big(|\text{null}_m - \overline{\text{null}}| \ge |\text{obs} - \overline{\text{null}}|\big)}{M + 1}$$
  (Also report one-sided locality p-value $p_{\text{local}} = \frac{1 + \sum_{m=1}^M \mathbf{1}(\text{null}_m \le \text{obs})}{M + 1}$.)
- **Date-cluster bootstrap 95% CI ($B = 2000$ draws, refit on each draw):** Resample date clusters with replacement and recompute the jump-weighted ratio $\Delta_{\text{step}}^{(b^*)} = \frac{\sum_d w_d \sum_{b \in d} (S_{b,\text{obs}} - S_{b,\text{null}})}{\sum_d w_d \sum_{b \in d} J_b}$ on every draw; take 2.5th and 97.5th percentiles.
- **LODO sensitivity:** Recompute $\Delta_{\text{step}}$ dropping each date cluster $d$ in turn; report `[min_LODO, max_LODO]`.

### Estimand 2: Up-vs-Down Directional Asymmetry ($A_{\text{up}}$)
- Count $N_{\text{up}} = \sum \mathbf{1}(r_{b,j+1} > r_{b,j})$ and $N_{\text{down}} = \sum \mathbf{1}(r_{b,j+1} < r_{b,j})$, with $N_{\text{jumps}} = N_{\text{up}} + N_{\text{down}}$.
- Primary asymmetry statistic:
  $$A_{\text{up}} = \frac{N_{\text{up}} - N_{\text{down}}}{N_{\text{up}} + N_{\text{down}}}$$
- **Within-date time-reversal sign-flip null ($p_{\text{rev}}$):**
  Reversing time within date cluster $d$ negates $D_d = N_{\text{up}, d} - N_{\text{down}, d} \to -D_d$ while leaving $N_{\text{jumps}, d}$ unchanged. Let $K = |\{d : D_d \neq 0\}|$.
  - If $K \le 20$, enumerate all $2^K$ sign flips exactly:
    $$p_{\text{rev}} = \frac{\sum_{s \in \{-1,+1\}^K} \mathbf{1}\left(\left|\sum_d s_d D_d\right| \ge \left|\sum_d D_d\right|\right)}{2^K}$$
  - If $K > 20$, run $R = 20{,}000$ deterministic Monte Carlo sign flips with Phipson-Smyth $+1/(R+1)$ correction:
    $$p_{\text{rev}} = \frac{1 + \sum_{r=1}^R \mathbf{1}\left(\left|\sum_d s_{r,d} D_d\right| \ge \left|\sum_d D_d\right|\right)}{R + 1}$$
- **Date-cluster bootstrap 95% CI ($B = 2000$ draws, refit on each draw):** Resample date clusters with replacement and recompute $A_{\text{up}}^{(b^*)} = \frac{\sum_d w_d D_d}{\sum_d w_d N_{\text{jumps}, d}}$; take 2.5th and 97.5th percentiles.
- **LODO sensitivity:** Recompute $A_{\text{up}}$ dropping each date cluster $d$ in turn; report `[min_LODO, max_LODO]`.

## 5. Pre-Registered Decision Rules and Destination

For each primary ocean (`S19A` and `S782M`):
- **Locality replicated** iff $\Delta_{\text{step}} < 0$, $p_{\text{step}} < 0.01$, date-cluster bootstrap 95% CI upper bound $< 0$, and LODO max $< 0$.
- **Asymmetry replicated** iff $p_{\text{rev}} < 0.01$, date-cluster bootstrap 95% CI excludes $0$, and LODO `[min, max]` preserves the same sign as $A_{\text{up}}$.

Overall cross-ocean verdict (evaluated strictly on the two primary oceans `S19A` and `S782M`):
- **`LOCAL_ASYMMETRIC`**: Both `S19A` and `S782M` satisfy **locality replicated** AND both satisfy **asymmetry replicated** with the **same sign** of $A_{\text{up}}$. Destination: `theories/current/coda-click-count-transitions.md`.
- **`LOCAL_SYMMETRIC`**: Both `S19A` and `S782M` satisfy **locality replicated**, while directional asymmetry is not replicated in the same direction across both primary oceans. Destination: `theories/current/coda-click-count-transitions.md`.
- **`HETEROGENEOUS_OR_NULL`**: At least one of `S19A` or `S782M` fails **locality replicated**. Destination: `theories/failed/coda-click-count-transitions.md`.
