# Cross-whale within-coda tempo-contour slope following (`coda-tempo-slope-following`)

- **Owner:** `@hstlx` (with Gemini)
- **Date:** 2026-12-29
- **Status:** Open / Qualified (`S01` pre-registered gates passed; **rival shared-drift explanation not ruled out** because `S01` unheard-future mirror captures ~80% of the gain and `S05` frozen transfer fails within-recording shuffle)
- **Experiment & frozen plan:** [`experiments/coda-tempo-slope-following/plan.md`](../../experiments/coda-tempo-slope-following/plan.md) (Commit 1: `9b09da9be104b5fbe2ca49a0554bac6c6756ef66`) · [`README.md`](../../experiments/coda-tempo-slope-following/README.md) · [`results.json`](../../experiments/coda-tempo-slope-following/results.json)

## Question

When sperm whale $B$ has just produced a coda $P$ ($n \ge 4$ clicks) and another whale $A \neq B$ completes an intervening coda $O$ before $B$ begins its next coda $T$, does $A$'s **scale-invariant directional tempo-contour slope** $S(O)$ (OLS slope of $\ln(\text{ICI}_k)$ on normalized position $x_k = (k-1)/(m-1) \in [0, 1]$) predict $B$'s next-coda slope change $\Delta S = S(T) - S(P)$ beyond $B$'s own prior slope $S(P)$?

Unlike overall duration/rubato (`#950`), closing-deceleration latency (`#4949`, `#4979`), or unsigned rhythmic dispersion $V(c) = \text{sd}(\ln \text{ICI})$ (`#4982`), $S(c)$ is strictly invariant to uniform tempo scaling and captures the signed direction of acceleration ($S < 0$) versus deceleration ($S > 0$).

## What the Data Showed

1. **`S01` Dominica dialogues (`1,415` events, `13` deployment dates, LODO):**
   - Adding $S(O)$ ($\beta_O = +0.156486$) reduced pooled LODO MSE from `0.20890315` to `0.20193370` ($\Delta\text{MSE} = +0.00696945$, **`+3.3362%`**), improving **`11/13`** dates (counterexamples: `sw133` `-13.942%`, `sw134` `-5.374%`).
   - Both within-date permutation nulls rejected chance: shuffle `p = 0.0010` (`0/1000`), circular rotation `p = 0.0010` (`0/1000`).
   - Survived leave-largest-date-out (`-sw061`, `n = 834`, `+3.1254%`) and acoustic arrival margin $\ge 0.5\text{ s}$ (`n = 1,231`, `+3.4893%`).
2. **Why the strongest rival explanation (shared bout/repertoire drift) is NOT ruled out:**
   - **Time-reversal (unheard future mirror, `n = 1,227`):** Although heard past (`+3.6894%`, $\Delta\text{MSE} = +0.00753742$) narrowly beat unheard future (`+2.9525%`, $\Delta\text{MSE} = +0.00603184$), roughly **80%** of the gain is symmetric in time, leaving only `+0.7369` pp directional excess.
   - **Fixed click count (`n_T == n_P`, `n = 1,151`):** Holding $B$'s click count constant shrank the `S01` gain from `+3.3362%` to **`+1.0828%`**, showing that roughly two-thirds of the headline gain comes from coarse click-count / coda-type co-switching.
   - **Independent `S05` frozen transfer (`2,217` events, `17` recordings, 2023 Dominica birth encounter):** Frozen `S01` weights reduced MSE by **`+2.6115%`** (`0.20036954` $\to$ `0.19513685`, `14/17` recordings positive), **but failed the within-recording shuffle control (`p = 0.2587`)**. Because shuffling $S(O)$ within each recording preserves recording-level mean slope, the `S05` gain reflects recording-level mean/intercept calibration rather than turn-by-turn causal following.
3. **Independent verification & power:**
   - Standalone stdlib-only `check.py` matched `120/120` counts and metrics (`max_abs_diff = 1.092e-13`).
   - Planted-effect power (`500` draws) confirmed `1.8%` false-alarm rate at $k=0$ and `95.0%` power at $k=0.10$ (`100%` for $k \ge 0.20$).

## Limits & Next Decisive Test

- **Limits:** Role labels in `S01` and `S05` are local to segments and do not guarantee known individual identities or verified acoustic arrival at the listener. No progress-bar check is claimed.
- **Next decisive test:** Pre-register a **within-coda-type, recording-demeaned directional asymmetry test** (testing whether $\Delta\text{MSE}_{\text{past}} - \Delta\text{MSE}_{\text{future}} > 0$ after subtracting local bout/recording mean slope and conditioning on exact coda type, e.g., within `1+1+3` and `5R` separately) on independent multi-tag encounters with verified caller separation.

## Ready-to-Append Ledger Rows (for maintainer merge)

Because `LOG.md`, `SOURCES.md`, `DISCOVERY_REVIEWS.md`, and `experiments/README.md` exceed 1 MB, these rows are supplied here rather than patched directly:

- **`DISCOVERY_REVIEWS.md`:**
  `| 2026-12-29 | @hstlx · PR <TBD> | No discovery changed. Pre-registered S01 LODO test of cross-whale directional tempo-contour slope S(O) passed its four S01 gates (+3.34%, 11/13 dates, shuffle/rotation p=0.0010, past +3.69% > future +2.95%), but ~80% of the S01 gain is time-symmetric and frozen S05 transfer (+2.61%, 14/17 recs) fails within-recording shuffle (p=0.2587); kept in theories/current/coda-tempo-slope-following.md. |`
- **`LOG.md`:**
  `| 2026-12-29 | [NEW] | @hstlx | PR <TBD> | Cross-whale within-coda directional tempo-contour slope S(O) following | S01 LODO +3.3362% (11/13 dates, shuf/rot p=0.0010, past +3.69% vs future +2.95%, same-n +1.08%); S05 frozen +2.6115% (14/17 recs, within-rec shuf p=0.2587); 120/120 check.py | Open/Qualified (S01 gates passed; S05 shuffle failed) | S01, S05 | Within-coda-type, bout-demeaned past-vs-future test on independent localized encounters |`
- **`SOURCES.md` (Use log):**
  `| 2026-12-29 | @hstlx | PR <TBD> | coda-tempo-slope-following | S01, S05 | Reused S01 sperm-whale-dialogues.csv (SHA-256 1856c8bf...5da2, Sharma et al. 2024, CETI/DSWP) and S05 Haifa_annotations.csv (SHA-256 a5be2fc8...e5b7, Aluma et al. 2025, CETI/DSWP/Haifa) for LODO development and frozen transfer; no raw rows redistributed. |`
