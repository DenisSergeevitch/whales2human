# Plan · Does the first voice at the start of an episode set the coda kind for other whales?

2026-12-24 · @tot1342 with Antigravity (Gemini) · exploratory, on reused Dominica encounters · follow-up to [T-1560](../../theories/current/agreement-scale.md)

## Closest result, shared encounters, and decisive observation

Closest result: [T-1560](../../theories/current/agreement-scale.md) ([#1560](https://github.com/DenisSergeevitch/whales2human/pull/1560)) showed that whales in a Dominica episode share the same coda kind largely at the episode scale (`0.510` vs `0.405` across same-day episodes) rather than via 5-second replies (`0.516`), and left open whether the first voice sets the episode's kind; we reuse the same Dominica 2014–2016 encounters in [S01](../../SOURCES.md#s01-dominica-dialogues) (`13` dates) and [S19A](../../SOURCES.md#s19a-retagged-deployment) (`18` dates, overlapping S01 on all `13` dates) plus May 2018 [S04](../../SOURCES.md#s04-may-recordings) (`2` dates) as a separate-year sensitivity check, and distinguish **opener leadership** from a **symmetric shared episode setting** by testing whether the opening voice's **first** call matches other voices' calls in the episode more often than the same voice's **last** call does (and in the strict causal mirror, forward agreement after the first call vs backward agreement before the last call), alongside whether an opener that switches away from the preceding episode's modal kind predicts other voices better than the preceding episode's kind.

## Competing explanations

1. **H1 (Opener leadership):** At the start of an episode, the opening voice (`A`, emitting `K_first`) sets or shifts the coda kind adopted by other voices (`B != A`) in that episode, even when `K_first` differs from the preceding episode's modal kind (`K_prev`). If `A` leads at episode onset and voices later drift or diversify, `A`'s **first** call should agree with other voices more often than `A`'s **last** call (`Δ_order > 0`), and forward agreement (`K_first` with other-voice calls strictly after `t_{A,first}`) should exceed backward agreement (`K_last` with other-voice calls strictly before `t_{A,last}`, `Δ_asym > 0`).
2. **H2 (Gradual convergence / follower settling):** Voices begin an episode on mixed kinds and converge toward a shared kind over the course of the episode (or `A` adjusts toward what others are making). This predicts the opposite sign: `A`'s **last** call agrees with other voices more often than `A`'s **first** call (`Δ_order < 0`, `Δ_asym < 0`).
3. **H0 (Symmetric shared episode setting):** All voices in an episode draw from a shared episode-level state (unit composition, behavioral state, or slow drift across episodes) without the first call having special causal priority. Under H0, a switch opener can still beat the preceding episode (`Δ_switch > 0`) simply because the shared setting changed between episodes, **but** `K_first` and `K_last` are exchangeable within the episode, so `Δ_order ≈ 0` and `Δ_asym ≈ 0`.

## Data, input versions, and encounter overlap

All inputs are kept outside the public checkout and verified by SHA-256 before reading:

- **Primary (reused development/spent corpus):** [S01](../../SOURCES.md#s01-dominica-dialogues) (`sperm-whale-dialogues.csv`, Sharma et al. 2024, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`). `13` dates, `22` deployments. All dates were previously examined in T-1560 and other studies, so every result here is **exploratory** (no stage check claimed).
- **Full-retag parallel corpus:** [S19A](../../SOURCES.md#s19a-retagged-deployment) (`retag.csv`, Assayag et al. 2026, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`). `18` dates, `23` deployments; overlaps S01 on all `13` S01 dates (`sw061b`, `sw119a/b`, etc.) and adds `5` dates (`2014`–`2016`) that have also been used in prior repo studies. Also supplies the verified deployment-to-date map for S01 (established in [T-978](../listener-ceiling.md)) and the `Focal` flag identifying the tag wearer across consecutive episodes on the same tag, plus `guy_coda_type`.
- **Separate-year sensitivity check:** [S04](../../SOURCES.md#s04-may-recordings) (`27` `.xls` coda tables from `sw140a`, `sw140b` on `2018-05-20` and `sw143a` on `2018-05-23`, SHA-256 pinned in [s04.sha256](s04.sha256)). Only `2` dates (`15` multi-voice files), so underpowered on its own and reported strictly as a separate-year sensitivity check.

Because S01 and S19A share `13` recording dates and simultaneous tags occur on the same date (e.g., `sw119a`/`sw119b`, `sw090a`/`sw090b`, `sw091a`/`sw091b`, `sw140a`/`sw140b`), **recording date** (`YYYY-MM-DD`) is the primary sampling unit. Simultaneous tags on one date are always grouped into that date.

## Exact rules and constants (frozen before scoring)

All rules below are fixed prior to computing any real outcome. Rules inherited from [T-1560's plan](../agreement-scale-plan.md) are copied verbatim here so a reader can reproduce every count without reading the code:

1. **Call eligibility:**
   - Keep only rows with `nClicks >= 3` (drop 1-click and 2-click rows) and `nClicks - 1` strictly positive finite inter-click intervals (`ICI1 .. ICI_{nClicks-1} > 0` in S01/S19A; in S04, compute `ICI_j = t_{j+1} - t_j` from the click arrival-time columns starting at `ToA [sec]`, keeping rows with `nClicks >= 3` and all `nClicks - 1` positive gaps).
   - Drop rows with missing `TsTo` or missing caller label (`Whale` in S01/S19A; `Focal` in `{0, 1}` in S04).
2. **Coda kind (copied from [T-1560](../agreement-scale-plan.md)):**
   - Let `g_min = min(ICI_1 .. ICI_{k-1})` and `g_max = max(ICI_1 .. ICI_{k-1})`.
   - If `g_max / g_min < 1.5`, the call is regular: `kind = (nClicks, "R")`.
   - Otherwise, let `thresh = sqrt(g_min * g_max)` (geometric mean of shortest and longest gap). Each gap `j` is `"L"` if `ICI_j > thresh` else `"S"`, giving `kind = (nClicks, "".join(labels))`.
3. **Duplicate removal (copied from [T-1560](../agreement-scale-plan.md#rules-the-plan-left-open)):**
   - Within each calendar date (`YYYY-MM-DD`), iterate through eligible rows in original file order. Two rows are duplicates of the same call if they have the same `nClicks`, every `ICI_j` (`j = 1 .. nClicks - 1`) agrees within `0.002 s` (`|ICI_j^(1) - ICI_j^(2)| <= 0.002`), and either (a) they come from different tags (`tag_1 != tag_2`) or (b) they are in the same episode (`REC_1 == REC_2`) with `|TsTo_1 - TsTo_2| < 0.5 s`. Keep the first row in file order and drop subsequent duplicates.
   - Note: In S01, `tag` is `REC[:6]` (e.g., `sw061b`), mapped to `YYYY-MM-DD` via S19A's `Tag -> Date` table (`DD-MM-YYYY` converted to `YYYY-MM-DD`). In S19A, `tag` is `Tag` and `date` is `Date` normalized to `YYYY-MM-DD`. In S04, `tag` is the filename prefix before `_` (`sw140a`, `sw140b` -> `2018-05-20`; `sw143a` -> `2018-05-23`), and each `.xls` file is one episode.
4. **Episode definition and ordering:**
   - An **episode** is one `REC` value in S01/S19A (or one `.xls` file in S04).
   - Within each episode, sort surviving calls by `(TsTo, original_row_index)`.
   - Let `t_start(e)` be the minimum `TsTo` in episode `e`, and `t_end(e)` be the maximum `TsTo + sum(ICIs)` in episode `e`.
   - **Multi-voice episode eligibility:** An episode `e` is eligible if:
     - It contains at least `2` distinct caller labels.
     - Its earliest onset `t_start(e)` is **unambiguous**: all rows tied at `TsTo == t_start(e)` share the same caller label `A` (otherwise exclude `e` as an ambiguous onset and report the exclusion count).
     - Caller `A` is the opening voice, and `K_first` is the kind of the first row (`c_0`).
     - Other voices (`caller != A`) contribute at least `1` call in `e` (`n_other >= 1`).
5. **Preceding episode definition (for Test 1):**
   - Within each `tag` (same deployment), sort all non-empty episodes (including single-voice episodes) by `(t_start(e), REC)`.
   - Episode `e` has a valid preceding episode `e_prev` if it is not the first episode on that tag AND `t_start(e) - t_end(e_prev) >= 60.0 s` (ensuring `e` is separated by at least 1 minute from `e_prev` rather than an adjacent split).
   - `K_prev` is the modal (most frequent) `kind` across all surviving calls in `e_prev`. Ties for the mode are broken by choosing the tied kind that appeared **most recently** (largest `TsTo`, then largest `original_row_index`) in `e_prev`.

## Primary tests, prediction times, and metrics

### Test 1 — Opener vs preceding episode on switch episodes

- **Eligible episodes:** Multi-voice eligible episodes `e` with a valid `e_prev` on the same tag (`gap >= 60.0 s`) where `K_first != K_prev` (an episode-onset switch).
- **Prediction time:** Immediately after the opening call `c_0` of episode `e` completes (`t_start(c_0) + duration(c_0)`), before any subsequent call in `e`.
- **Episode score:**
  - `M_first(e)` = fraction of other-voice (`caller != A`) calls in `e` with `TsTo > t_start(c_0)` whose `kind == K_first`. (Episodes with 0 such strictly later other-voice calls are excluded and counted.)
  - `M_prev(e)` = fraction of those exact same strictly later other-voice calls whose `kind == K_prev`.
  - `Δ_switch(e) = M_first(e) - M_prev(e)`.
- **Date-level summary:** First average `Δ_switch(e)` across eligible episodes within each date `d`, then average equally across all dates `d` with at least 1 eligible episode.
- **Role in inference:** Tests whether the new episode's opener beats carryover from the previous episode. Note that **both H1 (leadership) and H0 (shared setting changing between episodes) predict `Δ_switch > 0`**, so Test 1 alone cannot establish leadership.

### Test 2 (Decisive) — First-vs-last order asymmetry of the opening voice

- **Eligible episodes:** Multi-voice eligible episodes `e` where opening voice `A` makes **at least 2 calls** in `e` (`n_A >= 2`), and other voices (`caller != A`) make at least 1 call in `e`.
- **Two paired metrics on every eligible episode:**
  - **2a (All other-voice calls — `Δ_order`):** Let `K_first` be the kind of `A`'s first call in `e` and `K_last` be the kind of `A`'s last call in `e`. Let `M_first_all(e)` be the fraction of all other-voice (`caller != A`) calls in `e` matching `K_first`, and `M_last_all(e)` be the fraction matching `K_last`. Define `Δ_order(e) = M_first_all(e) - M_last_all(e)`.
  - **2b (Strict temporal mirror — `Δ_asym`):** Restrict to episodes that have at least 1 other-voice call strictly after `A`'s first call (`TsTo > t_{A,first}`) AND at least 1 other-voice call strictly before `A`'s last call (`TsTo < t_{A,last}`). Let `M_fwd(e)` be the fraction of other-voice calls with `TsTo > t_{A,first}` matching `K_first`, and `M_bwd(e)` be the fraction of other-voice calls with `TsTo < t_{A,last}` matching `K_last`. Define `Δ_asym(e) = M_fwd(e) - M_bwd(e)`.
  - **2c (Switch-only subset of 2a):** Evaluate `Δ_order(e)` restricted to episodes where `K_first != K_last` (informative episodes where `A` actually changed kind during the episode) and also restricted to Test 1 switch episodes (`K_first != K_prev`).
- **Date-level summary:** Equal-date mean of episode values (first average within date, then equally across dates).

## Uncertainty, null tests, and decision rule

- **Confidence interval:** Deterministic percentile bootstrap over dates (`B = 10,000`, seed `20261224`).
- **Exact sign-flip test (`p_flip`):** Two-sided exact permutation test over all `2^D` sign flips of the `D` date-level means (`D <= 18` for both S01 and S19A, so `2^D <= 262,144` is computed exactly with zero Monte Carlo error).
- **Leave-one-date-out (LODO):** Compute `[min_LODO, max_LODO]` across all `D` single-date omissions.
- **Pre-registered decision criteria (applied to primary S01 and checked in parallel on S19A):**
  1. **Opener Leadership (H1):** `D >= 8` dates, `Test 1` `Δ_switch > 0` (`p_flip < 0.05`, 95% CI `> 0`), **AND** `Test 2a` `Δ_order > 0` (`p_flip < 0.05`, 95% CI `> 0`, `min_LODO > 0`), with `Test 2b` (`Δ_asym`) in the same positive direction.
  2. **Gradual Convergence / Follower Settling (H2):** `D >= 8` dates, `Test 2a` `Δ_order < 0` (`p_flip < 0.05`, 95% CI `< 0`, `max_LODO < 0`), with `Test 2b` (`Δ_asym`) in the same negative direction.
  3. **Symmetric Shared Setting (H0 — Leadership Refuted):** `D >= 8` dates, `Test 1` `Δ_switch > 0` (`p_flip < 0.05`, 95% CI `> 0`), **AND** `Test 2a` fails to reject 0 (`p_flip >= 0.05`, 95% CI straddles 0) with the 95% CI of `Δ_order` contained inside `[-0.10, +0.10]` (ruling out a `>= 10` percentage point first-vs-last leadership or convergence asymmetry).
  4. **Inconclusive:** Fewer than `8` qualifying dates, or `Test 2a` is non-significant (`p_flip >= 0.05`) while its 95% CI still reaches beyond `±0.10`, or `Test 1` fails to establish episode-level setting (`p_flip >= 0.05`).

## Pre-scoring synthetic calibration & sensitivity checks

Before scoring real kinds, run a synthetic calibration on the real S01 timetable (preserving exact dates, episodes, timestamps, and caller labels, replacing only kinds) across `200` seeded worlds under:
- `W0` (Symmetric shared episode setting): each episode draws an episode-preferred kind; all calls draw that kind with probability `0.65` and a background kind otherwise. Expect `Test 1` positive and `Test 2a` false-positive rate near `5%`.
- `W1` (Opener leadership with drift): `A`'s first call sets the episode kind (`0.75` adoption by others), while `A`'s later calls drift away to background with probability `0.45`. Expect `Test 2a` to detect `Δ_order > 0`.
- `W2` (Gradual convergence): calls start mixed (`0.25` shared) and converge linearly across the episode to `0.80` shared by the end. Expect `Test 2a` to detect `Δ_order < 0`.

Planned sensitivity checks (reported alongside primary results, never overriding the primary verdict):
1. **S19A full retag (`18` dates)** with geometric-mean `kind`, with official `guy_coda_type`, and restricted to **tracked-wearer** transitions where `Focal == 1` calls in both `e_prev` and `e`.
2. **S04 (May 2018, `2` dates, `3` tags)** using `Focal` (`0` vs `1`).
3. **Equal-episode weighting** (in addition to equal-date weighting).
4. **Alternative kind definitions:** click-count only (`nClicks`), and gap-ratio threshold `1.3` (instead of `1.5`), matching T-1560.
5. **Stricter inter-episode gap:** `gap >= 300.0 s` (5 minutes) for Test 1.
6. **Independent second implementation (`check.py`):** pure Python standard library (zero shared code with `run.py`), verifying SHA-256 digests and reproducing every primary count and score.

## Limits known in advance

- All S01 and S19A dates have been examined in earlier studies; this is an exploratory analysis on reused encounters, not an independent confirmation.
- Caller labels (`Whale` in S01/S19A, `Focal` in S04) are retrospective annotations from single-tag recordings and can be uncertain when multiple whales overlap.
- An excerpt boundary (`REC`) reflects where annotators started and stopped marking an exchange, not necessarily a true biological silence before `c_0`.
- S04 has only two dates (`2018-05-20`, `2018-05-23`) and cannot provide an independent statistical test on its own.
