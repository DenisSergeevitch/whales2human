# Pre-Registered Plan: Time-Irreversibility and Off-Diagonal Markov Structure in Coda Sequences

**Owner:** `@lebedevilya`  
**Date:** 2026-12-26  
**Status:** Frozen pre-registration (committed before writing or running any scoring code)

---

## 1. Scientific Question and Scope Framing

### Question
Once trivial self-repetition (`A -> A`) is removed from contiguous sperm whale coda sequences/bouts (yielding the **run-collapsed jump chain** of off-diagonal transitions `X_t != X_{t+1}`):
1. **Time-irreversibility (broken detailed balance):** Are coda-type transitions directional (`P(A -> B) != P(B -> A)`) beyond what arises by chance under an exact **date-cluster time-reversal sign-flip null**?
2. **Off-diagonal 1st-order Markov structure:** Does the empirical off-diagonal 1st-order mutual information `I(X_t; X_{t+1} | X_t != X_{t+1})` exceed a **within-bout run-collapsed sequence permutation null** (which preserves each bout's exact run-type multiset, bout-specific vocabulary, and the `X_t != X_{t+1}` exclusion)?

### Explicit Scope and Framing (Pre-Specified)
1. **Exploratory reanalysis of familiar public catalogues:** All four input catalogues (`S19A`, `S782M`, `S01`, `S02`) are familiar public datasets previously analysed in this repository. This study does **not** claim an independent-sample discovery, makes **no** listener or semantic-meaning claim, and leaves `README.md` (discovery table) and `assets/progress.json` unchanged.
2. **Strongest competing explanations:**
   - *Self-repetition dominance:* Sperm whales frequently repeat the same coda type (`A -> A`). Removing all `A -> A` transitions before scoring ensures repetition cannot inflate mutual information.
   - *Bout-specific vocabulary / dialect mixture:* If different bouts or dates draw from different subsets of coda types, naive `I(X_t; X_{t+1} | X_t != X_{t+1})` is positive even when within-bout order is completely random. The within-bout run-collapsed permutation null holds every bout's exact run-type multiset fixed.
   - *Single-date or single-bout autocorrelation:* If one whale alternates `A -> B -> C -> A` repeatedly on one day, transition-level chi-square tests severely overstate significance. The date-cluster time-reversal sign-flip null treats each calendar date as an independent cluster, and leave-one-date-out (LODO) + date-cluster bootstrapping guard against single-date leverage.
   - *Data hygiene artefacts:* Cross-tag duplicates in `S19A` (using tag-day `Tag[:-1]` to avoid the Hebrew-month `Date` trap), 19 exact-duplicate Balearic rows and contaminated rows in `S782M`, mixed date formats and `*-NOISE` labels in `S01`, and missing timestamps in `S01`/`S02` are handled explicitly below.

---

## 2. Pinned Inputs and Deterministic Hygiene Rules

No source rows are committed to Git. All CSVs are read from outside the checkout (`$D`, e.g. via CLI arguments) and verified by SHA-256 byte-for-byte before parsing:

1. **`S19A` (`dswp-2014-2016-retagged-maor-2025.csv`)** — [SOURCES.md#s19a-retagged-deployment](../../SOURCES.md#s19a-retagged-deployment)
   - Expected SHA-256: `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
   - Role: **Primary Cohort 1 (Dominica / Atlantic, within-whale DTAG timestamped sequences)**.
   - Columns read: `Tag`, `TsTo`, `Focal`, `nClicks`, `ICI1`–`ICI40`, `Date`, `guy_coda_type`.
   - **Focal filter:** Parse `Focal` as float; require `Focal == 1.0`.
   - **Date normalization:** Strip whitespace; replace Hebrew month names (`ינואר`->`01`, `פברואר`->`02`, `מרץ`->`03`, `אפריל`->`04`, `מאי`->`05`, `יוני`->`06`, `יולי`->`07`, `אוגוסט`->`08`, `ספטמבר`->`09`, `אוקטובר`->`10`, `נובמבר`->`11`, `דצמבר`->`12`); replace `/` with `-`; parse `dd-mm-yyyy` (or `yyyy-mm-dd`) to canonical ISO `yyyy-mm-dd`. Drop rows with unparseable dates.
   - **Timestamp & click/ICI filter:** Require finite float `TsTo`, integer `nClicks >= 3`, and all `m = nClicks - 1` intervals `ICI1..ICI_m` finite and `>= 0.015` s.
   - **Type filter:** `type = guy_coda_type.strip()`. Exclude unclassified/noise labels where `type.lower()` is in `{"", "noise", "-noise", "i", "na", "#n/a", "nan", "none"}` or ends with `"-noise"`.
   - **Cross-tag duplicate detection (`DUP_TOL_S = 0.002` s):**
     - `tag_day = Tag[:-1]` if `len(Tag) >= 2 and Tag[-1].isalpha()` else `Tag`.
     - Two valid focal rows `(i, j)` with `Tag_i != Tag_j`, `tag_day_i == tag_day_j`, and `nClicks_i == nClicks_j` form a cross-tag duplicate pair if `max(|ICI_k^(i) - ICI_k^(j)| for k = 1..m) <= 0.002` s.
     - **Keep-one dedup (`S19A_FOCAL_DEDUP`, primary):** Build connected components of duplicate pairs; retain only the row with the smallest 1-based CSV row index in each component.
     - **Drop-both dedup (`S19A_FOCAL_DROP_BOTH`, sensitivity):** Drop every row participating in any cross-tag duplicate pair.
     - **No-dedup (`S19A_FOCAL_RAW`, sensitivity):** Retain all valid focal rows.
   - **Bout segmentation:** Group retained rows by `(date, Tag)` and sort by `(TsTo, csv_row_index)`. Start a new bout whenever `TsTo[k] - TsTo[k-1] > 60.0` s (primary) or `> 15.0` s (`S19A_FOCAL_GAP15S` sensitivity).

2. **`S782M` (`data_MedSpermWhales_AnalysedCodas.csv`)** — [SOURCES.md#s782m-mediterranean-dialects](../../SOURCES.md#s782m-mediterranean-dialects)
   - Expected SHA-256: `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`
   - Role: **Primary Cohort 2 (Mediterranean `BAL`/`HEL`, recording-file ordered sequences)**.
   - Columns read: `file`, `codanum`, `loc`, `nclicks`, `ICI1`–`ICI9`, `year`, `month`, `day`, `codatype`, `codacontam`, `codamax`.
   - **Hygiene & contamination filter:** Valid calendar date `(year, month, day)` -> ISO `yyyy-mm-dd`; non-empty `loc`, `file`, and `codatype` (excluding unclassified/noise `"", "na", "#n/a", "noise", "nan", "none"`); integer `3 <= nclicks <= 10`; all `m = nclicks - 1` intervals `ICI1..ICI_m` finite and `> 0`; require `codacontam.strip().lower() == "clean"`.
   - **Exact-duplicate deduplication (19 known Balearic duplicate rows):** Represent each row's exact ICI vector as a tuple of integer nanoseconds (`round(Decimal(ici_str) * 10^9)`). Group clean rows by `(date, loc, nclicks, ici_ns_tuple)` and retain only the row with the smallest 1-based CSV row index per group.
   - **Subsets:**
     - `S782M_CLEAN_DEDUP` (**Primary**): all clean deduplicated rows (`BAL` + `HEL`).
     - `S782M_CLEAN_CONF80` (sensitivity): `S782M_CLEAN_DEDUP` with finite `codamax >= 0.80` (`T-2168` gate).
     - `S782M_BAL` and `S782M_HEL` (dialect splits): `S782M_CLEAN_DEDUP` restricted to `loc == "BAL"` and `loc == "HEL"`, respectively.
   - **Sequence segmentation:** Group retained rows by `(date, loc, file)` and sort by `(int(codanum), csv_row_index)` (falling back to `csv_row_index` if `codanum` is non-integer).

3. **`S01` (`DominicaCodas.csv`)** — [SOURCES.md#s01-dominica-dialogues](../../SOURCES.md#s01-dominica-dialogues)
   - Expected SHA-256: `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`
   - Note: `S01/sperm-whale-dialogues.csv` (`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`) does not contain a `CodaType` column, so `S01` uses `DominicaCodas.csv`. Because `DominicaCodas.csv` lacks `TsTo` onset timestamps and overlaps `S19A` on 2014–2016 dates, `S01` is **secondary**.
   - Columns read: `codaNUM2018`, `Date`, `nClicks`, `ICI1`–`ICI9`, `CodaType`, `Unit`.
   - **Date normalization:** Strip whitespace; replace `/` with `-`; parse `dd-mm-yyyy` (handles mixed `dd/mm/yyyy` and `dd-mm-yyyy` formats) to ISO `yyyy-mm-dd`.
   - **Type & ICI filter:** `3 <= nClicks <= 10`, all `ICI1..ICI_{nClicks-1}` finite and `>= 0.015` s; exclude unclassified/noise `CodaType` (empty, `na`, `#n/a`, `noise`, or ending with `-noise`).
   - **Subsets:** `S01_ALL` (all valid rows) and `S01_PRE2014` (strictly `date < "2014-01-01"`, disjoint in calendar dates from `S19A`).
   - **Sequence segmentation:** Group by `(date, Unit)` (encounter-level unit sequence) and sort by `(int(codaNUM2018), csv_row_index)`.

4. **`S02` (`pacific_coda_data.csv`)** — [SOURCES.md#s02-pacific-clans](../../SOURCES.md#s02-pacific-clans)
   - Expected SHA-256: `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`
   - Role: **Secondary / Exploratory (Pacific clans, encounter-level order only; no onset timestamps or recording-file IDs)**.
   - Columns read: `clan_name`, `coda_type`, `grpvar`, `date`, `coda_number`, `nclicks`, `ICI1`–`ICI30`.
   - **Hygiene filter:** Valid ISO `yyyy-mm-dd` calendar date; non-empty `clan_name` and `coda_type` (excluding `#N/A`, `NA`, `noise`, `nan`, `none`); integer `3 <= nclicks <= 31`; all `ICI1..ICI_{nclicks-1}` finite and `>= 0.015` s; exact-duplicate dedup within `(date, grpvar, nclicks, ici_ns_tuple)` keeping smallest 1-based CSV row index.
   - **Sequence segmentation:** Group by `(date, grpvar)` and sort by `(int(coda_number), csv_row_index)` (falling back to `csv_row_index` if `coda_number` is non-integer). Also compute per-clan summaries for clans with `>= 5` dates and `>= 50` off-diagonal transitions.

---

## 3. Off-Diagonal Transition Statistics, Null Models, and Uncertainty

For every cohort/subset:
1. **Run-collapse (removing `A -> A`):** For each bout sequence `[c_0, c_1, ..., c_{L-1}]`, collapse consecutive identical types to form the run-collapsed sequence `R = [r_0, r_1, ..., r_{M-1}]` (`r_k != r_{k+1}`). All consecutive pairs `(r_k, r_{k+1})` are **identical** to the off-diagonal transitions `(c_j, c_{j+1})` with `c_j != c_{j+1}` in the raw bout. Let `N_offdiag` be the total number of off-diagonal transitions across all bouts, and `N(a, b)` be the transition count from type `a` to type `b` (`a != b`).
2. **Time-Irreversibility Metrics (Directional Asymmetry):**
   - **Normalized Total-Variation Asymmetry:**
     `TV_asym = sum_{a < b} |N(a, b) - N(b, a)| / N_offdiag`
   - **Bowker / Pearson Asymmetry Chi-Square:**
     `Chi2_asym = sum_{a < b, N(a,b)+N(b,a) > 0} (N(a, b) - N(b, a))^2 / (N(a, b) + N(b, a))`
   - **Primary Null — Date-Cluster Time-Reversal Sign-Flip (`B = 1000`, `random.Random(20261226)` reset per cohort):**
     For each date `d` (sorted canonically), let `D_d(a, b) = N_d(a, b) - N_d(b, a)` for `a < b`. Reversing all bouts on date `d` negates `D_d` while leaving `S_d(a, b) = N_d(a, b) + N_d(b, a)` invariant. In each draw `r = 1..1000`, draw `s_d in {-1, +1}` independently per date `d` (`rng.choice((-1, 1))`), form `D^{(r)}(a, b) = sum_d s_d * D_d(a, b)`, and compute `TV_asym^{(r)}` and `Chi2_asym^{(r)}`.
     - One-sided upper-tail p-values: `p_rev_tv = (1 + count(TV^{(r)} >= TV_obs)) / 1001`, `p_rev_chi2 = (1 + count(Chi2^{(r)} >= Chi2_obs)) / 1001`.
     - Excess statistics: `excess_TV_asym = TV_obs - mean(TV^{(r)})`, `excess_Chi2_asym = Chi2_obs - mean(Chi2^{(r)})`.
   - **Date-Cluster Bootstrap 95% CI (`B = 1000`, `random.Random(20261227)` reset per cohort):**
     Resample `|D|` dates with replacement (`rng.randrange(|D|)`), pool date matrices with multiplicity, recompute `TV_asym^{(b)}`, and pair with 1 cluster-level random sign-flip `s_d in {-1, +1}` (shared across all resampled copies of date `d`) to obtain `excess_TV_asym^{(b)} = TV_asym^{(b)} - TV_asym_rev^{(b)}`. Report 2.5th and 97.5th percentiles via linear interpolation (`idx = p * (B - 1)`).
3. **Off-Diagonal 1st-Order Markov Mutual Information (`I_off`, bits):**
   - `I_off = sum_{a != b, N(a,b) > 0} p(a, b) * log2( p(a, b) / (p_out(a) * p_in(b)) )` where `p(a, b) = N(a, b) / N_offdiag`, `p_out(a) = sum_b N(a, b) / N_offdiag`, `p_in(b) = sum_a N(a, b) / N_offdiag`.
   - **Primary Null — Within-Bout Run-Collapsed Permutation (`B = 1000`, `random.Random(20261228)` reset per cohort):**
     In each draw, for every bout with run-collapsed length `M >= 2` (in deterministic sorted bout order), shuffle a copy of its run-collapsed sequence `R`, extract all consecutive pairs `(x_k, x_{k+1})` with `x_k != x_{k+1}`, and compute `I_off^{(r)}`.
     - `excess_I_off_run = I_off_obs - mean(I_off^{(r)})`
     - `p_mi_run = (1 + count(I_off^{(r)} >= I_off_obs)) / 1001`.
   - **Secondary Null — Within-Bout Raw-Sequence Permutation (`B = 1000`, `random.Random(20261229)` reset per cohort):**
     Same as above, but shuffling each bout's raw (uncollapsed) sequence `[c_0, ..., c_{L-1}]` before taking consecutive pairs with `x_k != x_{k+1}`.
   - **Date-Cluster Bootstrap 95% CI (`B = 1000`, `random.Random(20261230)` reset per cohort):**
     Resample `|D|` dates with replacement, concatenate all bouts from sampled dates (with multiplicity), compute `I_off^{(b)}` and 1 paired within-bout run-collapsed permutation `I_off_null_run^{(b)}` on those resampled bouts, giving `excess_I_off_run^{(b)} = I_off^{(b)} - I_off_null_run^{(b)}`. Report 95% CIs for both `I_off` and `excess_I_off_run`.
4. **Leave-One-Date-Out (LODO) Sensitivity:**
   - For each date `d in D` (when `|D| >= 2`), omit date `d` and recompute `TV_asym_{-d}`, `Chi2_asym_{-d}`, and `I_off_{-d}`.
   - Report `[min, max]` ranges and identify the top-leverage date for `TV_asym` (date whose removal minimizes `TV_asym_{-d}`) and for `I_off` (date whose removal minimizes `I_off_{-d}`).
   - Re-run the full 1,000-draw date-reversal null without the top-leverage `TV_asym` date (`p_rev_tv_drop_top`, `p_rev_chi2_drop_top`) and the full 1,000-draw run-collapsed permutation null without the top-leverage `I_off` date (`p_mi_run_drop_top`, `excess_I_off_run_drop_top`).
5. **Per-Pair Asymmetry Breakdown:**
   - For each cohort, rank unordered pairs `{A, B}` (`A < B`) by `(N(A,B) - N(B,A))^2 / (N(A,B) + N(B,A))` (tie-break by `|N(A,B) - N(B,A)|` desc, then `(A, B)` asc) and report the top 10 pairs with `N(A->B)`, `N(B->A)`, pairwise `Chi2`, and date-level directional counts (`n_dates_forward`, `n_dates_reverse`, `n_dates_tied_nonzero`).

---

## 4. Pre-Registered Verdict and Destination Rules

Evaluated strictly on the **two primary cross-ocean sequential cohorts** (`S19A_FOCAL_DEDUP` and `S782M_CLEAN_DEDUP`):

- A cohort **passes Time-Irreversibility** iff ALL four hold:
  1. `n_dates >= 10` and `n_offdiag >= 100`;
  2. `p_rev_tv < 0.05` AND `p_rev_chi2 < 0.05`;
  3. `excess_TV_asym > 0` AND date-cluster bootstrap 95% CI lower bound of `excess_TV_asym > 0`;
  4. Survives top-leverage-date LODO (`p_rev_tv_drop_top < 0.05` OR `p_rev_chi2_drop_top < 0.05`).

- A cohort **passes Off-Diagonal Markov Structure** iff ALL four hold:
  1. `n_dates >= 10` and `n_offdiag >= 100`;
  2. `p_mi_run < 0.05` AND `excess_I_off_run > 0`;
  3. Date-cluster bootstrap 95% CI lower bound of `excess_I_off_run > 0`;
  4. Survives top-leverage-date LODO (`p_mi_run_drop_top < 0.05`).

**Overall Verdict:**
- **`SUPPORTED_CROSS_OCEAN`**:
  - BOTH `S19A_FOCAL_DEDUP` and `S782M_CLEAN_DEDUP` pass **Time-Irreversibility** (and neither `S19A_FOCAL_DROP_BOTH` nor `S782M_CLEAN_CONF80` collapses to `p_rev_tv >= 0.10` and `p_rev_chi2 >= 0.10`), OR
  - BOTH pass **Off-Diagonal Markov Structure** AND at least one passes **Time-Irreversibility**.
  - Destination: `theories/current/coda-transition-irreversibility.md`.
- **`PARTIAL_SINGLE_OCEAN_OR_SYMMETRIC_MARKOV`**:
  - Not `SUPPORTED_CROSS_OCEAN`, AND either (a) exactly one of `S19A_FOCAL_DEDUP` / `S782M_CLEAN_DEDUP` passes Time-Irreversibility, OR (b) BOTH pass Off-Diagonal Markov Structure while NEITHER passes Time-Irreversibility (symmetric 1st-order Markov coupling with detailed balance).
  - Destination: `theories/current/coda-transition-irreversibility.md`.
- **`HETEROGENEOUS_OR_NULL`**:
  - NEITHER `S19A_FOCAL_DEDUP` nor `S782M_CLEAN_DEDUP` passes Time-Irreversibility, AND fewer than two primary cohorts pass Off-Diagonal Markov Structure.
  - Destination: `theories/failed/coda-transition-irreversibility.md`.

---

## 5. Planned Verification and Replay

- `experiments/coda-transition-irreversibility/score.py`: Python 3.11+ stdlib-only scorer verifying SHA-256 of all four input CSVs, computing all cohorts, sensitivities, null tests, date-cluster bootstraps, LODO checks, per-pair breakdowns, and pre-registered verdict, writing `results.json`.
- `experiments/coda-transition-irreversibility/check.py`: Independent Python 3.11+ stdlib-only verifier with **zero imports from `score.py`**, reading the raw CSVs directly, re-verifying SHA-256 hashes, and asserting exact agreement with `results.json`.
- `experiments/coda-transition-irreversibility/render_report.py`: Programmatically generates `report.md` and the concise summary note in `theories/current/` or `theories/failed/` directly from `results.json` (zero hand-copied numbers).
