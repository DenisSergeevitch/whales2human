# Pre-registered plan: Cross-ocean small-integer rhythm-ratio quantization in sperm whale codas

Date: 2026-12-26 · Owner: `@lebedevilya` with Antigravity · Track: `[NEW]` (W2-2)

## 1. Research question and framing

Do adjacent inter-click intervals (ICIs) inside individual sperm whale codas across five multi-ocean catalogues cluster around small-integer rhythm ratios (Roeske et al. 2020) more strongly than expected from flanking off-integer ratios and from within-`(date, nClicks)` cross-coda ICI pairing?

For each qualifying coda with `nClicks >= 3` and intervals $\mathrm{ICI}_1, \dots, \mathrm{ICI}_{n-1}$, define the normalized adjacent-click rhythm ratio:

$$r_k = \frac{\mathrm{ICI}_k}{\mathrm{ICI}_k + \mathrm{ICI}_{k+1}} \in (0, 1), \quad k = 1, \dots, n - 2.$$

Small-integer ratios map to:
- `1:3` -> `r = 1/4 = 0.2500`
- `1:2` -> `r = 1/3 = 0.3333`
- `1:1` -> `r = 1/2 = 0.5000` (isochrony)
- `2:1` -> `r = 2/3 = 0.6667`
- `3:1` -> `r = 3/4 = 0.7500`

**Explicit framing (reanalysis of familiar catalogues):** All five local catalogues (`S02`, `S782M`, `S01`, `S03`, `S19A`) have been used extensively in prior `whales2human` studies, and `S01` and `S19A` overlap on Dominica 2014–2016 recordings (while `S02` and `S03` both include Galápagos recordings from different eras). Accordingly, this study is a **pre-registered cross-catalogue reanalysis**, not an independent biological replication.

**Relation to prior work:** [T-1644 (`theories/failed/ratios.md`)](../../theories/failed/ratios.md) tested coda-type medians in `S02`, `S782M`, and `S01` against a shifted-grid null for `{3:2, 2:1, 3:1}` and found no excess (`15%` vs `24%` in Pacific; `24%` vs `23%` in Mediterranean and Dominica). Here we test individual-coda Roeske et al. (2020) normalized ratios $r_k$ across all five local catalogues, separating 1:1 isochrony from non-isochronous small-integer ratios `{1/4, 1/3, 2/3, 3/4}` on non-regular codas, and testing against both local flanking off-integer bands and a within-`(date, nClicks)` cross-coda ICI-pairing null.

## 2. Strongest competing explanations

1. **Isochrony dominance (`1:1` at `0.50`):** Regular codas (e.g., `3R`, `4R`, `5R`) trivially concentrate near `r = 0.50`. A pooled 5-target score can therefore appear positive even when non-isochronous ratios show zero integer quantization. We isolate this by scoring the **non-isochronous 4-target grid** `{1/4, 1/3, 2/3, 3/4}` exclusively on **non-regular codas** (`max(ICI) / min(ICI) >= 1.3`).
2. **Marginal ICI distributions without within-coda ratio locking:** A repertoire with distinct short and long ICI modes can place ratios near `1/3` or `2/3` purely from marginal interval lengths rather than coordinated within-coda integer timing. The within-`(date, nClicks)` cross-coda ICI-pairing null preserves exact marginal ICI distributions at every click position while breaking within-coda pairing.
3. **Encounter / date clustering:** Correlated codas from a single busy recording day can dominate pooled averages. We use equal-date weighting, equal-date cluster bootstrap 95% confidence intervals (`B = 1000`), and leave-largest-date-out sensitivity checks.

## 3. Datasets, checksums, and exact inclusion rules

All CSVs are read with `encoding="utf-8-sig"` and verified against their exact SHA-256 checksums before scoring. Across all datasets, a coda qualifies only if `nClicks >= 3` and every required interval `ICI_1 .. ICI_{nClicks-1}` is finite and `>= 0.015 s`.

| Source ID | File | Expected SHA-256 | Exact cleaning and date-unit rules |
| --- | --- | --- | --- |
| `S02` | `pacific_coda_data.csv` | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` | Require valid ISO `YYYY-MM-DD` in `date`; require non-empty `clan_name` not in `{"#N/A", "NA"}` (7 Pacific clans); integer `3 <= nclicks <= 31`; all `nclicks - 1` ICIs finite and `>= 0.015 s`. Date unit: `date`. |
| `S782M` | `data_MedSpermWhales_AnalysedCodas.csv` | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` | Require `codacontam.strip().lower() == "clean"`; construct valid `YYYY-MM-DD` from integer `year`, `month`, `day`; integer `3 <= nclicks <= 10` (`ICI1..ICI9`); all `nclicks - 1` ICIs finite and `>= 0.015 s`. Deduplicate within `(date, loc, nclicks)` in file order: drop any coda with `max_k |ICI_k - prev_ICI_k| <= 0.002 s` against an already-kept coda in the same `(date, loc, nclicks)` group. Date unit: `date`. |
| `S01` | `DominicaCodas.csv` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` | Parse `Date` accepting `dd/mm/yyyy`, `dd-mm-yyyy`, and `yyyy-mm-dd` into valid `YYYY-MM-DD`; exclude rows where `CodaType.strip().lower()` is in `{"", "noise", "-noise", "i", "na", "#n/a"}` or ends with `"-noise"`; integer `3 <= nClicks <= 10` (`ICI1..ICI9`); all `nClicks - 1` ICIs finite and `>= 0.015 s`. Date unit: `date`. |
| `S03` | `codasp.galapagos.20260423.csv` | `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d` | Parse `date` as `YYYYMMDD` into valid `YYYY-MM-DD`; extract contiguous non-empty `ICI1..ICI25` starting at `ICI1` and reject any row with an intermediate empty ICI hole, non-finite value, or value `< 0.015 s`; set `nClicks = len(ICIs) + 1`, require `nClicks >= 3`. Date unit: `date`. |
| `S19A` | `dswp-2014-2016-retagged-maor-2025.csv` | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` | Require `Focal` parses to `1.0` (`abs(val - 1.0) < 1e-9`); normalize Hebrew month names in `Date` (`ינואר`..`דצמבר` -> `01`..`12`) and parse to valid `YYYY-MM-DD`; integer `3 <= nClicks <= 41` (`ICI1..ICI40`); all `nClicks - 1` ICIs finite and `>= 0.015 s`. Define `tag_day = Tag[:-1]` if `len(Tag) >= 2 and Tag[-1].isalpha()` else `Tag`. Deduplicate by `tag_day`: keep only the single `Tag` per `tag_day` with the most qualifying codas (tie-break lexicographically by `Tag`). Date unit: `tag_day`. |

No rows are dropped for extreme `r_k` values once `ICI >= 0.015 s` is satisfied.

## 4. Exact scoring bins and primary metrics

Define non-overlapping bins of fixed width `W = 0.040` (half-width `delta = 0.020`) on `(0, 1)`:

- **On-integer bins** `[t - 0.020, t + 0.020]` for target $t$:
  - `1:3` (`t = 1/4 = 6/24`): `[0.230000, 0.270000]`
  - `1:2` (`t = 1/3 = 8/24`): `[0.313333, 0.353333]`
  - `1:1` (`t = 1/2 = 12/24`): `[0.480000, 0.520000]`
  - `2:1` (`t = 2/3 = 16/24`): `[0.646667, 0.686667]`
  - `3:1` (`t = 3/4 = 18/24`): `[0.730000, 0.770000]`
- **Flanking off-integer bins** for each target $t$, centered at $t - 1/24$ (left) and $t + 1/24$ (right), each of identical width `0.040` (`[center - 0.020, center + 0.020]`):
  - Centers: `{5/24, 7/24, 9/24, 11/24, 13/24, 15/24, 17/24, 19/24}`. All 5 on-integer bins and 8 flanking bins are strictly disjoint (`1/24 - 0.040 = 0.001667` guard gap between adjacent bins).

For any subset of codas (and its date units $d = 1, \dots, D$, where each qualifying date unit has $\ge 1$ ratio) and target set $T$:
- For date unit $d$ and target $t \in T$:
  - $p_{\text{on}, d}(t)$ = fraction of ratios on date $d$ falling in `[t - 0.020, t + 0.020]`.
  - $p_{\text{flank}, d}(t)$ = mean of the fractions of ratios on date $d$ falling in `[t - 1/24 - 0.020, t - 1/24 + 0.020]` and `[t + 1/24 - 0.020, t + 1/24 + 0.020]`.
  - Date-$d$ total excess probability mass: $e_{T, d} = \sum_{t \in T} \big(p_{\text{on}, d}(t) - p_{\text{flank}, d}(t)\big)$.
- **Primary dataset score (equal-date weighted):**
  $$\bar{e}_T = \frac{1}{D}\sum_{d=1}^{D} e_{T, d}.$$
  We also report the corresponding mean density excess $\Delta\bar{\rho}_T = \bar{e}_T / (0.040 \cdot |T|)$, the pooled ratio-weighted excess $E_T^{\text{pooled}}$, the pooled on/off density ratio $\frac{\sum_{t \in T} p_{\text{on}}(t)}{\sum_{t \in T} p_{\text{flank}}(t)}$, and per-target equal-date excesses for `1:3`, `1:2`, `1:1`, `2:1`, `3:1`.

We evaluate two pre-registered subsets per dataset:
1. **H1 (`all_5`):** All qualifying `nClicks >= 3` codas, target set $T_{\text{all}} = \{1/4, 1/3, 1/2, 2/3, 3/4\}$.
2. **H2 (`noniso_4`, primary test of music-like integer quantization):** Non-regular codas only (`max(ICI) / min(ICI) >= 1.3`), target set $T_{\text{noniso}} = \{1/4, 1/3, 2/3, 3/4\}$.

## 5. Null model, uncertainty, and sensitivity checks

- **Within-`(date, nClicks)` cross-coda ICI-pairing null (`199` draws, seed `20261226`):**
  - Evaluated separately on the `all_5` coda set and the `noniso_4` coda set.
  - Within each `(date_unit, nClicks)` stratum containing $m \ge 2$ codas, on each draw $b \in \{1, \dots, 199\}$, independently permute each click-interval column `ICI_k` ($k = 1, \dots, n - 1$) across the $m$ codas in that stratum using a deterministic PRNG (`random.Random(20261226)`), keeping strata with $m = 1$ unchanged. Recompute all ratios $r_k^*$ and the exact equal-date score $\bar{e}_T^{(b)}$ over the same set of codas and date units.
  - One-sided empirical p-value: $p_{\text{null}} = (1 + \#\{\bar{e}_T^{(b)} \ge \bar{e}_T^{\text{obs}}\}) / 200$.
  - Report null mean, null 95th percentile, and null-adjusted excess $\Delta_{\text{null}} = \bar{e}_T^{\text{obs}} - \text{mean}(\bar{e}_T^{(b)})$.
- **Equal-date cluster bootstrap 95% CIs (`B = 1000`, seed `20261226`):**
  - Resample $D$ date units with replacement (`B = 1000` draws), refitting $\bar{e}_T$ (and $E_T^{\text{pooled}}$) on every draw; report the `[2.5%, 97.5%]` percentile interval.
- **Sensitivity checks:**
  - Leave-largest-date-out (drop the single date unit with the most qualifying codas; tie-break lexicographically).
  - Per-clan breakdown across the 7 named Pacific clans in `S02`.
  - Half-width sensitivity at `delta = 0.015` and `delta = 0.025` (secondary diagnostic only; does not alter verdict).

## 6. Pre-registered decision criteria

- **Per-dataset H1 (`all_5`) pass:** $\bar{e}_{\text{all}} > +0.020$ (+2.0 pp), equal-date bootstrap 95% CI lower bound $> 0$, and $p_{\text{null}} \le 0.05$.
- **Per-dataset H2 (`noniso_4`, primary) pass:** $\bar{e}_{\text{noniso}} > +0.010$ (+1.0 pp), equal-date bootstrap 95% CI lower bound $> 0$, and $p_{\text{null}} \le 0.05$.
- **Overall verdict:**
  - **`SUPPORTED`:** H2 passes in $\ge 4$ of 5 datasets spanning $\ge 3$ ocean basins (Pacific `S02`/`S03`, Mediterranean `S782M`, Caribbean `S01`/`S19A`) and stays positive in leave-largest-date-out -> file report in `theories/current/rhythm-ratio-quantization.md`.
  - **`ISOCHRONY_ONLY` / `MIXED` / `NULL`:** H2 passes in $\le 3$ of 5 datasets (or fails cross-coda null / bootstrap CI) -> file report in `theories/failed/rhythm-ratio-quantization.md`.

## 7. Verification plan

1. Commit this plan in its own standalone commit before writing any scoring code.
2. Implement stdlib-only `experiments/rhythm-ratio-quantization/score.py` to generate `experiments/rhythm-ratio-quantization/results.json`.
3. Implement an independent stdlib-only `experiments/rhythm-ratio-quantization/check.py` (zero imports from `score.py`) that independently re-parses all 5 CSVs, recomputes all counts, equal-date and pooled excesses, bootstrap CIs, and null p-values, and asserts exact agreement (`CHECK PASS`).
4. Programmatically generate the theory report from `results.json` so every reported number matches `results.json` verbatim.
