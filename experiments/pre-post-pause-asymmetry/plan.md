# Pre-Registered Plan: Pre-Coda Planning Latency vs. Post-Coda Recovery Period Asymmetry

**Owner:** `@lebedevilya`  
**Date:** 2026-12-26  
**Status:** Frozen pre-registration (committed before writing or running any scoring code)  
**Scope:** Exploratory reanalysis of familiar public Dominica sperm whale catalogues (`S19A`, with `S01` overlap check). No discovery-table rows or progress-bar metrics (`README.md`, `assets/progress.json`) are changed by this study.

---

## 1. Scientific Question

Within contiguous within-whale coda bouts, does the silent inter-coda interval **before** a coda (`gap_pre = onset_i - offset_{i-1}`) scale with the **upcoming** coda's duration or click count (motor/cognitive planning latency, as observed in human speech and birdsong), **or** does the silent interval **after** a coda (`gap_post = onset_{i+1} - offset_i`) scale with the **preceding** coda's duration or click count (post-utterance recovery / refractory period)?

To compare pre-coda and post-coda coupling on the **exact same set of codas** and guard against coda-to-coda temporal autocorrelation, we restrict to interior bout codas (having both a valid `gap_pre` and a valid `gap_post`) and compare:
- `r_pre = corr(ln gap_pre, ln Duration_i)` vs. `r_post = corr(ln gap_post, ln Duration_i)` (and secondary `nClicks_i`),
- their asymmetry `Delta_asym = r_pre - r_post`,
- their autocorrelation-controlled partial-correlation asymmetry `Delta_asym_partial = r_pre_partial - r_post_partial`, where `r_pre_partial` controls for `ln Duration_{i-1}` and `r_post_partial` controls for `ln Duration_{i+1}`,
- and a within-`(Date, Tag, guy_coda_type)` guard that separates between-type duration scaling from within-type tempo rubato.

### Explicit Scope, Limitations, and Competing Explanations
1. **Exploratory reanalysis of familiar catalogues:** `S19A` (Dominica 2014–2016 DTAG focal codas) and `S01` (`sperm-whale-dialogues.csv`, Dominica 2014–2016) have been analyzed extensively in this repository and overlap by ~96%. `S01` is treated strictly as an internal consistency / overlap check, **not** an independent-population replication.
2. **No listener or semantic claim:** This study examines single-caller within-bout timing structure only.
3. **Known catalogue caveats (from `tools/known-faults.csv`):**
   - `coda-two-dates`: `S19A` contains Hebrew month strings in `Date` on several 2015–2016 tags; dates are normalized to canonical ISO `yyyy-mm-dd` before grouping.
   - `coda-two-wearers`: ~51 codas are credited to `Focal == 1` on both tags of simultaneous pairs (`sw14_119a/b`, `sw15_090a/b`, `sw15_091a/b`). We pre-register both keep-one and drop-both cross-tag deduplication sensitivities.
   - `s19a-133b-focal`: `sw16_133b` has empty `Focal` in all rows and is naturally excluded by `Focal == 1`.
   - `s06-skipped-seconds`: `sw15_091a` skips 11.23 s at 6,432 s and `sw15_078c` skips 9–17 s at 16,346 s. Under the primary `10 s` bout cap (and `5 s`), an 11.23 s jump breaks contiguity automatically; we also include a sensitivity dropping `sw15_091a` and `sw15_078c`.
   - `coda-loudness-label` and `coda-surface-gap`: On tags with audio, `Focal == 1` behaves like a loudness label, and surface periods (< 2 m depth) can miss codas. Silent gaps could therefore occasionally include missed codas, though such symmetric recording dropouts should not selectively inflate `r_pre` over `r_post` or vice versa.
   - `dialogue-133a-clock`: `sw16_133a` carries a constant +7,446.3 s offset in `S01`, which cancels exactly in within-tag differences `TsTo_i - (TsTo_{i-1} + Duration_{i-1})`.
4. **Strongest competing explanation:** Positive coda-to-coda autocorrelation in `Duration` (e.g., bouts of long codas vs. bouts of short codas) can make a purely post-coda recovery effect bleed into `r_pre` (via `Duration_{i-1}`), or a purely pre-coda planning effect bleed into `r_post` (via `Duration_{i+1}`). Controlling `r_pre` for `ln Duration_{i-1}` and `r_post` for `ln Duration_{i+1}` (and demeaning within `(Date, Tag)` and within `(Date, Tag, guy_coda_type)`) directly isolates directional coupling.

---

## 2. Pinned Inputs, SHA-256 Verification, and Structural Eligibility

All input CSVs are read from outside the Git checkout (via `--input-root` / `$WHALES2HUMAN_INPUTS`) and verified by exact SHA-256 before any calculation. No source rows are committed to Git.

| Corpus | File | SHA-256 | Onset Timestamp (`TsTo`) | Role |
| --- | --- | --- | --- | --- |
| `S19A` | `S19A/dswp-2014-2016-retagged-maor-2025.csv` | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` | Yes (`TsTo`, `Duration`) | **Primary** (`Focal == 1`) |
| `S01` (dialogues) | `S01/sperm-whale-dialogues.csv` | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` | Yes (`TsTo`, `Duration`) | **Overlap consistency check** (`Whale == 1`) |
| `S01` (DominicaCodas) | `S01/DominicaCodas.csv` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` | **No** | Structurally ineligible (no onset timestamps; 2005–2010 sorted by `nClicks`) |
| `S02` (Pacific) | `S02/pacific_coda_data.csv` | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` | **No** | Structurally ineligible (no onset timestamps) |
| `S03` (Galápagos) | `S03/codasp.galapagos.20260423.csv` | `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d` | **No** | Structurally ineligible (no onset timestamps) |
| `S782M` (Mediterranean) | `S782M/data_MedSpermWhales_AnalysedCodas.csv` | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` | **No** | Structurally ineligible (no onset timestamps) |

---

## 3. Deterministic Hygiene, Bout Construction, and Deduplication Rules

### 3.1 `S19A` Parsing and Filtering
- Columns read: `Tag`, `Date`, `TsTo`, `Duration`, `nClicks`, `Focal`, `Name`, `IDN`, `guy_coda_type`, `ICI1`–`ICI40`.
- **Focal filter:** Parse `Focal` as float; retain `Focal == 1.0`.
- **Date normalization:** Strip whitespace; replace Hebrew month names (`ינואר`→`01`, `פברואר`→`02`, `מרץ`→`03`, `אפריל`→`04`, `מאי`→`05`, `יוני`→`06`, `יולי`→`07`, `אוגוסט`→`08`, `ספטמבר`→`09`, `אוקטובר`→`10`, `נובמבר`→`11`, `דצמבר`→`12`); replace `/` with `-`; parse `dd-mm-yyyy` or `yyyy-mm-dd` to canonical ISO `yyyy-mm-dd`. Exclude rows with empty `Tag` or unparseable dates.
- **Timing & click-count filter:** Require finite `TsTo`, finite `Duration > 0.0`, and finite integer-valued `nClicks >= 2`.
- **Classified coda type (for within-type guard and per-type breakdown):** `ctype = (guy_coda_type or "").strip()`. Classified iff `ctype.lower()` is not in `{"", "noise", "-noise", "i", "na", "#n/a"}` and does not end with `"-noise"`.
- **Whale identity (for per-whale breakdown):** `whale_label = Name.strip()` if non-empty (falling back to `IDN` if `Name` is empty).

### 3.2 `S01` (`sperm-whale-dialogues.csv`) Parsing and Filtering
- Columns read: `REC`, `TsTo`, `Duration`, `nClicks`, `Whale`.
- **Focal filter:** Parse `Whale` as float; retain `Whale == 1.0`.
- **Stream & date-cluster keys:** Stream key is `REC.strip()` (non-empty). Date-cluster key is `rec_day = REC[:-1]` if `len(REC) >= 2 and REC[-1].isalpha()` else `REC` (grouping simultaneous deployments on the same day into one date cluster, matching `S19A`'s `tag_day`).
- **Timing & click-count filter:** Require finite `TsTo`, finite `Duration > 0.0`, and finite integer-valued `nClicks >= 2`.

### 3.3 Contiguous Bout Construction and Interior Codas
- Within each stream (`(canonical_date, Tag)` in `S19A`; `REC` in `S01`), sort all eligible rows by `(TsTo, csv_row_index)`.
- Define each coda's offset as `offset_k = TsTo_k + Duration_k`.
- For each index `i` with `1 <= i <= n - 2` in the sorted stream:
  - `gap_pre(i) = TsTo_i - offset_{i-1}`
  - `gap_post(i) = TsTo_{i+1} - offset_i`
- **Overlapping / non-positive gap exclusion:** Any pair with `gap <= 0.0` s is invalid (breaks contiguity).
- **Bout cap:** Primary `CAP = 10.0` s (`0.0 < gap_pre(i) <= CAP` and `0.0 < gap_post(i) <= CAP`). Pre-registered sensitivities: `CAP = 5.0` s and `CAP = 20.0` s.
- **Interior bout codas:** A coda `i` enters the matched analysis iff BOTH `0.0 < gap_pre(i) <= CAP` AND `0.0 < gap_post(i) <= CAP`. Thus `r_pre` and `r_post` are always estimated on the exact same codas.

### 3.4 `S19A` Cross-Tag Duplicate Sensitivities (`DUP_TOL_S = 0.002` s)
- On `S19A`, define `tag_day = Tag[:-1]` if `len(Tag) >= 2 and Tag[-1].isalpha()` else `Tag`.
- Among all eligible `Focal == 1` rows that have valid finite `ICI1..ICI_{nClicks-1}` (each `>= 0.015` s), two rows `(a, b)` with `tag_day_a == tag_day_b`, `Tag_a != Tag_b`, and `nClicks_a == nClicks_b` form a cross-tag duplicate pair if `max(|ICI_k^(a) - ICI_k^(b)| for k = 1..nClicks-1) <= 0.002` s.
- Connected components of duplicate pairs define duplicate clusters:
  - **`S19A_PRIMARY`:** No cross-tag exclusion (preserves full within-tag sequences).
  - **`S19A_DEDUP_KEEP_ONE`:** Within each duplicate cluster, mark every row except the smallest 1-based CSV row index as a duplicate; exclude any interior coda `i` whose triple `(i-1, i, i+1)` contains a marked duplicate (preserving exact adjacency without bridging across deleted codas).
  - **`S19A_DEDUP_DROP_BOTH`:** Mark all rows participating in any duplicate pair; exclude any interior coda `i` whose triple `(i-1, i, i+1)` contains any marked row.
  - **`S19A_NO_SKIP_TAGS`:** Exclude tags `sw15_091a` and `sw15_078c` (the two tags with known `s06-skipped-seconds` clock jumps).

---

## 4. Pre-Registered Estimands, Guards, and Inference

All calculations are deterministic in Python 3.11+ standard library only.

### 4.1 Variables
For each valid interior coda `i`:
- `g_pre = ln(gap_pre(i))`
- `g_post = ln(gap_post(i))`
- Primary size metric: `d_curr = ln(Duration_i)`, with neighbor controls `d_prev = ln(Duration_{i-1})` and `d_next = ln(Duration_{i+1})`.
- Secondary size metric: `c_curr = nClicks_i`, with neighbor controls `c_prev = nClicks_{i-1}` and `c_next = nClicks_{i+1}`.

### 4.2 Within-Stratum Demeaning and Estimands
1. **Primary demeaning (`WITHIN_DATE_TAG`):** Group interior codas by `(Date, Tag)` (in `S19A`) or `REC` (in `S01`), keeping strata with `n >= 2`. Subtract each stratum's mean from `g_pre`, `g_post`, `d_curr`, `d_prev`, `d_next`, `c_curr`, `c_prev`, `c_next` to obtain demeaned variables (`~` denotes demeaned).
2. **Within-type guard (`WITHIN_DATE_TAG_TYPE`, `S19A` only):** Restrict to interior codas with classified `guy_coda_type`, group by `(Date, Tag, guy_coda_type)` keeping strata with `n >= 2`, and demean within each `(Date, Tag, guy_coda_type)` stratum.
3. **Pooled within-stratum Pearson correlations:**
   - `r_pre = corr(g_pre~, d_curr~)`
   - `r_post = corr(g_post~, d_curr~)`
   - `Delta_asym = r_pre - r_post`
   - Analogous `r_pre_clicks`, `r_post_clicks`, `Delta_asym_clicks` for `c_curr~`.
4. **Autocorrelation-controlled partial correlations:**
   - Regress `g_pre~` on `d_prev~` (through origin, since both are zero-mean) to obtain residual `e_gpre`, and regress `d_curr~` on `d_prev~` to obtain residual `e_dcurr_prev`; define `r_pre_partial = corr(e_gpre, e_dcurr_prev)`.
   - Regress `g_post~` on `d_next~` to obtain residual `e_gpost`, and regress `d_curr~` on `d_next~` to obtain residual `e_dcurr_next`; define `r_post_partial = corr(e_gpost, e_dcurr_next)`.
   - `Delta_asym_partial = r_pre_partial - r_post_partial`.
   - Same definition for `nClicks` controlling for `c_prev~` and `c_next~`.
   - Also report lag-1 duration autocorrelation `r_autocorr_dur = corr(d_curr~, d_prev~)` and gap autocorrelation `r_autocorr_gap = corr(g_pre~, g_post~)`.
5. **Within-date paired asymmetry (`Delta_asym_date_mean`):**
   - For each date `d` with `>= 10` interior codas (after within-`(Date, Tag)` demeaning) and positive variance in all required variables, compute `r_pre(d)`, `r_post(d)`, `Delta_asym(d) = r_pre(d) - r_post(d)`, and `Delta_asym_partial(d) = r_pre_partial(d) - r_post_partial(d)`. Report the equal-date mean and the count of dates with `Delta > 0`.

### 4.3 Uncertainty, Permutation Null, and Robustness
1. **Date-cluster refit bootstrap (`B = 2000`, `random.Random(20261226)`):**
   - Let `D` be the sorted list of all canonical dates (or `rec_day`s in `S01`) with `>= 1` interior coda.
   - For `b = 1..2000`, draw `|D|` dates with replacement from `D`. Give each sampled copy `k` its own resampled stratum key `(k, stratum_key)` so demeaning is recomputed cleanly within each sampled deployment, then refit `r_pre`, `r_post`, `Delta_asym`, `r_pre_partial`, `r_post_partial`, `Delta_asym_partial` (for both `ln Duration` and `nClicks`) from scratch.
   - Report 95% percentile CIs `[p2.5, p97.5]` via linear interpolation (`idx = p * (B - 1)`).
2. **Within-date time-reversal sign-flip permutation test (`P = 2000`, `random.Random(20261227)`):**
   - Reversing the time order of all bouts within a date `d` swaps `(g_pre, d_prev, c_prev)` with `(g_post, d_next, c_next)` for every interior coda on date `d`, preserving marginal distributions, within-bout autocorrelation, and date-cluster structure while nulling directional asymmetry.
   - For each draw `p = 1..2000`, sample `s_d in {+1, -1}` independently per date `d in D`; when `s_d == -1`, swap `(g_pre, d_prev, c_prev) <-> (g_post, d_next, c_next)` for all interior codas on date `d`, then recompute `Delta_asym^(p)` and `Delta_asym_partial^(p)`.
   - Two-sided p-value: `p_rev = (1 + count(|Delta^(p)| >= |Delta_obs|)) / (P + 1)`.
3. **Leave-One-Date-Out (LODO) sensitivity:**
   - Drop each date `d in D` one at a time and recompute `r_pre`, `r_post`, `Delta_asym`, `r_pre_partial`, `r_post_partial`, `Delta_asym_partial`. Report min, max, most influential date, and whether the sign is preserved across all drops.
4. **Per-whale and per-coda-type breakdown (`S19A`):**
   - Report `n`, `r_pre`, `r_post`, `Delta_asym`, `r_pre_partial`, `r_post_partial`, `Delta_asym_partial` for every whale (`Name`) with `>= 30` interior codas and every classified `guy_coda_type` with `>= 30` interior codas (using within-`(Date, Tag)` demeaned variables).

---

## 5. Pre-Registered Decision Rules and Destination

Evaluated on `S19A_PRIMARY` (`CAP = 10.0` s, within-`(Date, Tag)` demeaned, `ln Duration`):

- **`PLANNING_DOMINANT`** → destination `theories/current/pre-post-pause-asymmetry.md`:
  1. `Delta_asym > 0`, date-cluster bootstrap 95% CI strictly `> 0`, and two-sided time-reversal `p_rev < 0.01`; AND
  2. `Delta_asym_partial > 0`, date-cluster bootstrap 95% CI strictly `> 0`, and two-sided time-reversal `p_rev_partial < 0.01`; AND
  3. Both `Delta_asym > 0` and `Delta_asym_partial > 0` hold across bout caps `5.0 s` and `20.0 s`, cross-tag dedup sensitivities (`S19A_DEDUP_KEEP_ONE`, `S19A_DEDUP_DROP_BOTH`), and every LODO single-date drop.

- **`RECOVERY_DOMINANT`** → destination `theories/current/pre-post-pause-asymmetry.md`:
  1. `Delta_asym < 0`, date-cluster bootstrap 95% CI strictly `< 0`, and two-sided time-reversal `p_rev < 0.01`; AND
  2. `Delta_asym_partial < 0`, date-cluster bootstrap 95% CI strictly `< 0`, and two-sided time-reversal `p_rev_partial < 0.01`; AND
  3. Both `Delta_asym < 0` and `Delta_asym_partial < 0` hold across bout caps `5.0 s` and `20.0 s`, cross-tag dedup sensitivities (`S19A_DEDUP_KEEP_ONE`, `S19A_DEDUP_DROP_BOTH`), and every LODO single-date drop.

- **`SYMMETRIC_OR_NULL`** → destination `theories/failed/pre-post-pause-asymmetry.md`:
  Any outcome that fails the criteria above (e.g., 95% CI spanning 0, `p_rev >= 0.01`, sign reversal after autocorrelation control, or failure across bout-cap / dedup / LODO sensitivities).

Within-type (`WITHIN_DATE_TAG_TYPE`), click-count (`nClicks`), `S19A_NO_SKIP_TAGS`, and `S01` (`Whale == 1`) overlap checks are reported alongside the primary verdict as mechanistic and robustness diagnostics.
