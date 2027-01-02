# Pre-registered Plan: Repertoire Packing vs. Acoustic Expansion Across Pacific Sperm Whale Clans (`S02`)

- **Status:** Exploratory reanalysis of familiar public catalogue [S02](../../SOURCES.md#s02-pacific-codas) (`pacific_coda_data.csv`), NOT an independent biological replication (the underlying Pacific recordings were previously analyzed in Hersh et al. 2022, [T-1709](../../theories/current/accent.md), [T-2419](../../theories/current/clan-name-leak.md), and other `S02` studies). No discovery status or progress bar changes are proposed.
- **Date frozen:** 2026-12-28 (committed standalone before any scoring or verification code is written or executed).
- **Owner:** @lebedevilya with Antigravity.

## Scientific Question

Across the 7 named Pacific sperm whale vocal clans in `S02`, do clans with **larger coda repertoires** (more distinct coda types $K$ at equalized sampling effort):

1. **Pack their coda types closer together in rhythm–tempo space** (**acoustic crowding**: smaller nearest-neighbor distance `NND` between type centroids as $K$ increases, $\rho(K, \text{NND}) < 0$), OR
2. **Expand their occupied acoustic volume** (**acoustic expansion**: larger dispersion `Spread` of type centroids around the repertoire center as $K$ increases, $\rho(K, \text{Spread}) > 0$, with approximately constant `NND`), OR
3. Show **both / mixed** effects, OR
4. Show **no reliable monotonic relationship** (`NULL_OR_UNDERPOWERED`) across the $n = 7$ clans?

## Strongest Competing Explanations & Controls

1. **Sampling-effort confounding:** Clans with more recorded codas mechanically discover more rare coda types, inflating raw repertoire size $K$ and potentially distorting centroid estimates. *Control:* equal-sample rarefaction without replacement at `N = 500` codas/clan repeated across `B = 200` deterministic draws (plus `N = 300`, stricter type-count threshold `min_type_n = 10`, and full-sample comparison).
2. **Click-count mix confounding:** Comparing coda centroids across different click counts (`nclicks`) introduces cross-dimension metric distortion because $k$-click codas live in different-dimensional ICI spaces. *Control:* primary `NND` and `Spread` are computed strictly **within the same `nclicks` stratum** in exact Euclidean `(ln Duration, normalized ICI rhythm)` space, complemented by an overall 1D `ln Duration` spacing analysis across all types and within-`nclicks` rhythm-only vs. duration-only decompositions.
3. **Timing quantization / pre-1994 recording era:** Earlier `S02` recordings (pre-1994) include coarser digitization grids that can quantize short ICIs. *Control:* post-1993 (`year >= 1994`) sensitivity with equal-sample rarefaction across eligible clans.
4. **Small-$N$ clan-level power & single-clan leverage:** There are only $n = 7$ named Pacific clans in `S02`. With $n = 7$ ($7! = 5,040$ permutations), two-sided exact permutation $p \le 0.05$ requires $|\rho| \ge 0.7857$ (in the untied case, $p = 0.0480$; $|\rho| = 0.7500$ gives $p = 0.0663$). Consequently, power for moderate effects is inherently limited and a single clan can sway $\rho$. *Control:* exact permutation p-values over all $7! = 5,040$ permutations, rarefaction-draw 95% intervals (measuring subsampling uncertainty at fixed $n = 7$), and leave-one-clan-out (LOCO) sensitivity across all 7 six-clan subsets.
5. **Repertoire-level clan-label circularity ([T-2419](../../theories/current/clan-name-leak.md)):** `S02` clan labels derive from repertoire-level coda clustering (Hersh et al. 2022). Any cross-clan pattern in `S02` is exploratory and requires independent non-acoustic clan assignment or out-of-Pacific replication to establish biological generality.

## Pinned Input (never redistributed)

- `S02`: `pacific_coda_data.csv` — SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
- Pre-registration audit: ONLY the SHA-256 hash, column header, and first 3 rows were inspected prior to freezing this plan. Zero clan-level `K`, `NND`, `Spread`, or correlation statistics were computed or viewed before this commit.

## Eligibility & Hygiene Filters (fixed before scoring)

1. Read CSV with UTF-8 BOM handling (`encoding="utf-8-sig"`).
2. Require non-empty `clan_name`, `coda_type`, `grpvar`, and `loc`, none in `{"#N/A", "NA", "UNK", ""}` (case-insensitive after stripping whitespace).
3. Require integer `nclicks >= 3` and `nclicks <= 31` (so $m = \text{nclicks} - 1 \in [2, 30]$ intervals, ensuring non-trivial normalized rhythm vectors).
4. Require integer `year` in `[1900, 2100]`.
5. Require finite numeric `ICI1..ICI_m` strictly within `(0.02, 3.0]` seconds; reject any row with missing/non-finite/non-positive values in `ICI1..ICI_m` or any non-zero value in `ICI_{m+1}..ICI30`.
6. Exact deduplication: deduplicate exact duplicate rows on `(date, grpvar, clan_name, loc, coda_type, nclicks, tuple(round(g, 6) for g in ICIs))`, keeping the first occurrence.
7. Verify exact SHA-256 of `pacific_coda_data.csv` matches `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.

## Acoustic Representation & Clan-Level Metrics

For each eligible coda $i$ with click count $k = \text{nclicks}$ ($m = k - 1 \ge 2$ intervals $g_{i,1}, \dots, g_{i,m}$):
- Total duration: $D_i = \sum_{j=1}^m g_{i,j}$ (computed directly from the intervals).
- Log-duration (tempo coordinate): $\tau_i = \ln(D_i)$.
- Normalized ICI rhythm vector: $r_i = (g_{i,1}/D_i, \dots, g_{i,m}/D_i) \in \mathbb{R}^m$.

Within a given sample (a single rarefaction draw of size $N$, or the full sample) for clan $c$:
- Define each distinct coda type-class by `(coda_type, nclicks)` so every type centroid has a unique, exact dimension $1 + m$.
- Retain established type-classes with count $n_t \ge m_{\min}$ in that draw (primary: $m_{\min} = 5$).
- **Repertoire size:** $K = \text{number of retained type-classes}$ in the draw.
- For each retained type-class $t$ of click count $k$, compute its rhythm–tempo centroid:
  $$c_t = (\bar{\tau}_t,\; \bar{r}_{t,1},\; \dots,\; \bar{r}_{t,m}) \in \mathbb{R}^{1 + m}$$
  where $\bar{\tau}_t = \frac{1}{n_t}\sum_{i \in t} \tau_i$ and $\bar{r}_{t,j} = \frac{1}{n_t}\sum_{i \in t} r_{i,j}$.
- **Within-same-`nclicks` exact Euclidean distance** between two retained types $a, b$ of the same click count $k$:
  $$d(a, b) = \sqrt{(\bar{\tau}_a - \bar{\tau}_b)^2 + \sum_{j=1}^{k-1}(\bar{r}_{a,j} - \bar{r}_{b,j})^2}$$
- Across all click-count strata $k$ with $K_k \ge 2$ retained types in the draw:
  - For each type $a \in T_k$:
    - Nearest-neighbor distance: $\text{NND}_k(a) = \min_{b \in T_k,\; b \neq a} d(a, b)$.
    - Distance to stratum centroid $\mu_k = \frac{1}{K_k}\sum_{b \in T_k} c_b$: $s_k(a) = \|c_a - \mu_k\|_2$.
  - Type-weighted clan summaries across all paired strata ($K_k \ge 2$):
    $$\text{mean\_NND} = \frac{\sum_{k: K_k \ge 2} \sum_{a \in T_k} \text{NND}_k(a)}{\sum_{k: K_k \ge 2} K_k}, \qquad \text{mean\_Spread} = \frac{\sum_{k: K_k \ge 2} \sum_{a \in T_k} s_k(a)}{\sum_{k: K_k \ge 2} K_k}$$
  - Diagnostic secondary spread: type-weighted mean pairwise distance (`mean_MPD`) within paired strata, and $K_{\text{paired}} = \sum_{k: K_k \ge 2} K_k$.
- **Overall 1D `ln Duration` spacing** (across all $K \ge 2$ retained types regardless of `nclicks`):
  - $\text{NND}_{\text{dur}} = \frac{1}{K}\sum_{a=1}^K \min_{b \neq a} |\bar{\tau}_a - \bar{\tau}_b|$.
  - $\text{Spread}_{\text{dur}} = \frac{1}{K}\sum_{a=1}^K |\bar{\tau}_a - \bar{\tau}|$, where $\bar{\tau} = \frac{1}{K}\sum_{a=1}^K \bar{\tau}_a$.
  - Also report total log-duration span $\text{Range}_{\text{dur}} = \max_a \bar{\tau}_a - \min_a \bar{\tau}_a$.

## Rarefaction & Inference Protocol

- **Primary rarefaction:** `N = 500` codas per clan sampled uniformly without replacement (if any clan has fewer than `N` eligible codas in a sensitivity subset, cap at `N_eff = min(N, min_clan_n)`), `B = 200` draws, deterministic PRNG (`random.Random(20261228)`), `min_type_n = 5`.
- For each clan $c$, average $K$, `mean_NND`, and `mean_Spread` across all valid draws (draws with at least one paired stratum $K_k \ge 2$) to obtain $\bar{K}_c$, $\overline{\text{NND}}_c$, and $\overline{\text{Spread}}_c$.
- **Primary estimands across the $n = 7$ clans:**
  1. `rho_NND` = Spearman rank correlation $\rho(\bar{K}, \overline{\text{NND}})$ (crowding predicts $\rho < 0$).
  2. `rho_Spread` = Spearman rank correlation $\rho(\bar{K}, \overline{\text{Spread}})$ (expansion predicts $\rho > 0$).
- **Exact permutation p-values:** Enumerate all $7! = 5,040$ permutations of the 7 clans. Report two-sided exact $p = \frac{1}{5040}\sum_{\pi} \mathbb{I}(|\rho_{\pi}| \ge |\rho_{\text{obs}}| - 10^{-12})$ and directional one-sided $p$ ($\rho_{\pi} \le \rho_{\text{obs}} + 10^{-12}$ for `NND`; $\rho_{\pi} \ge \rho_{\text{obs}} - 10^{-12}$ for `Spread`).
- **Rarefaction-draw 95% intervals:** Compute Spearman $\rho_b$ within each of the $B = 200$ draws and report the 2.5th and 97.5th percentiles (linear interpolation). Note: reflects rarefaction sampling variance at fixed $n = 7$ clans, not clan-level degrees of freedom.
- **Leave-one-clan-out (LOCO) sensitivity:** Recompute both primary Spearman correlations after dropping each of the 7 clans in turn (`n = 6` each); report `[min, max]` and count of subsets matching the primary sign.

## Pre-registered Sensitivity Analyses

1. `N = 300` rarefaction (`B = 200`, `min_type_n = 5`).
2. Stricter type threshold `min_type_n = 10` at `N = 500` (`B = 200`).
3. Full-sample (unrarefied, all eligible codas per clan, `min_type_n = 5`).
4. Overall 1D `ln Duration` spacing (`N = 500`, `B = 200`, `min_type_n = 5`).
5. Within-same-`nclicks` decomposition: rhythm-only (`r_i`) vs. duration-only (`ln D_i`) (`N = 500`, `B = 200`, `min_type_n = 5`).
6. Post-1993 (`year >= 1994`) timing sensitivity: retain clans with $\ge 100$ eligible post-1993 codas and rarefy at `N_eff = min(500, min_retained_clan_n)` (`B = 200`, `min_type_n = 5`), with exact permutation p-value over all $n_{\text{post}}!$ permutations.
7. Fine-grid timing sensitivity: retain codas whose ICIs are not all exact multiples of 10 ms (at least one ICI with `abs(round(g * 1000) % 10) != 0`), keeping clans with $\ge 100$ eligible fine-grid codas and rarefying at `N_eff = min(500, min_retained_clan_n)` (`B = 200`, `min_type_n = 5`).

## Decision Rules & Destination

- **Crowding support** holds iff ALL of:
  1. Primary `rho_NND <= -0.75` AND two-sided exact permutation `p_two_sided <= 0.05`;
  2. `N = 300` sensitivity has `rho_NND < 0`;
  3. Full-sample sensitivity has `rho_NND < 0`;
  4. At least 6 of 7 LOCO subsets have `rho_NND < 0`.
- **Expansion support** holds iff ALL of:
  1. Primary `rho_Spread >= +0.75` AND two-sided exact permutation `p_two_sided <= 0.05`;
  2. `N = 300` sensitivity has `rho_Spread > 0`;
  3. Full-sample sensitivity has `rho_Spread > 0`;
  4. At least 6 of 7 LOCO subsets have `rho_Spread > 0`.
- **Verdict:**
  - `CROWDING`: crowding support = True, expansion support = False.
  - `EXPANSION`: expansion support = True, crowding support = False.
  - `BOTH_OR_MIXED`: crowding support = True, expansion support = True.
  - `NULL_OR_UNDERPOWERED`: crowding support = False, expansion support = False.
- **Summary destination:**
  - `theories/current/clan-acoustic-packing.md` if verdict is `CROWDING`, `EXPANSION`, or `BOTH_OR_MIXED`.
  - `theories/failed/clan-acoustic-packing.md` if verdict is `NULL_OR_UNDERPOWERED`.
