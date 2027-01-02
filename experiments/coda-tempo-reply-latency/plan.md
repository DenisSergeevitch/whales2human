# Plan: Does one whale's coda tempo predict the other whale's reply latency?

- **Track:** `[NEW]` (exploratory test on reused `S01` Dominica dialogues)
- **Owner:** `@kraffty4` (with Grok Bot running `$autoresearch` autonomously)
- **Date:** 2027-01-02
- **Status:** Frozen plan committed before inspecting any target outcomes or correlations.

## Closest result, shared encounters, and distinguishing observation

The closest completed studies on these same 13 Dominica recording dates (`S01`, 2014–2016) are [T-34 (`rubato-following.md`)](../../theories/failed/rubato-following.md) (whether A's coda duration pulls B's next coda duration), [T-380 (`match-latency.md`)](../../theories/failed/match-latency.md) (whether A matching B's previous coda rhythm type shortens B's return latency), [T-463 (`w01-listener-start.md`)](../../theories/failed/w01-listener-start.md) (whether a W01 slowdown at click >= 9 makes another voice start sooner), and [T-1402 (`pause-summary.md`)](../../theories/current/pause-summary.md) / [T-1288 (`turn-speed.md`)](../../theories/failed/turn-speed.md) (whether B pauses ~2 s after any coda of A). **Shared encounters:** all 13 Dominica dates in `S01` (`sperm-whale-dialogues.csv`) are reused from those studies, so this analysis is explicitly **exploratory** and cannot establish biological replication on unseen encounters. **Distinguishing observation:** if whale B's reply latency (silent gap from A's coda end to B's next coda onset) is genuinely paced by A's just-heard coda tempo (duration and mean inter-click interval), then A's *just-heard* coda tempo must improve out-of-date-fold prediction of B's reply latency beyond B's own prior inter-coda interval and elapsed time, **and** must beat **A's next (unheard) coda tempo** after B's reply on the exact same matched exchanges; under the competing **shared local tempo / own-rhythm drift** explanation, A's unheard future coda predicts B's reply latency at least as strongly as A's just-heard coda.

## Data, versions, and known-fault handling

- **Primary input:** [S01 Dominica dialogues](../../SOURCES.md#s01-dominica-dialogues) — `sperm-whale-dialogues.csv` from Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas (2024), Project CETI / Dominica Sperm Whale Project, revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e`, verified SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` (3,839 coda rows across 219 `REC` bouts, 22 tags, 13 recording day-codes `REC[:5]`).
- **Duplicate-view deduplication:** Use `tools/coda-pairs.csv` (`coda_pairs.second("dialogues")`, 457 second-view lines; [T-3074](../../tools/coda-pairs.md)). Keep all rows within each `REC` when reconstructing what that tag recorded, then **exclude** any candidate turn whose `A_heard` line OR `B_next` line is in `coda_pairs.second("dialogues")` so no event is scored twice across overlapping tags.
- **Double-click repair ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):** On the 11 dialogue lines with a duplicate click < 1 ms (1-based file lines 110, 471, 556, 1085, 1408, 1671, 1672, 1685, 2641, 2744, 3219), drop any `ICI < 0.001` s before computing cleaned `nClicks_clean` and `mean_ICI = Duration / (nClicks_clean - 1)`.
- **Line 3514 (`sw14_119b`):** Use the file's `Duration` (sum of the first four gaps, ignoring the anomalous 6.95 s `ICI5`) and `nClicks_clean = 5`; also report sensitivity excluding line 3514.
- **Ordering:** Sort strictly by `(REC, TsTo, line)`; never trust raw CSV row order.
- **Tag-off and missing-click sensitivities:** Report sensitivity checks (a) excluding `sw106a` rows with `TsTo > 30625` s, (b) excluding rows 52 and 129 (`sw15_061b`), and (c) without duplicate-view exclusion.
- **Calendar-date grouping:** Group by `day_code = REC[:5]` (13 unique Dominica recording dates). Role numbers (`Whale`) are followed strictly within a single `REC` bout.

## Exact unit, prediction time, features, and target

Within each `REC`, define a **qualifying turn triplet** `(B_prev, A_heard, B_next)`:

1. `A_heard` is a coda by role `A` with `nClicks_clean >= 3` and `Duration > 0`.
2. `t_pred = A_heard.TsTo + A_heard.Duration` is the **prediction time** (the instant `A_heard` finishes).
3. `B_next` is the **first subsequent coda** in the same `REC` by a different role `B != A` (`nClicks_clean >= 3`, `Duration > 0`) starting strictly after `A_heard` finishes, with silent reply gap:
   - `G = B_next.TsTo - t_pred`, requiring `0.05 < G <= 10.0` s (50 ms minimum positive gap excludes overlapping starts; 10.0 s ceiling restricts to active turn exchanges).
   - No other coda by role `B` has `A_heard.TsTo <= TsTo < B_next.TsTo`.
   - Abstain if no such `B_next` exists or if `G <= 0.05` s or `G > 10.0` s.
4. `B_prev` is the most recent prior coda by role `B` in the same `REC` with `B_prev.TsTo < A_heard.TsTo` and `A_heard.TsTo - B_prev.TsTo <= 30.0` s.
5. `B_prev2` is the most recent prior coda by role `B` in the same `REC` with `B_prev2.TsTo < B_prev.TsTo` and `0.1 <= (B_prev.TsTo - B_prev2.TsTo) <= 30.0` s.
   - B's own prior inter-coda onset interval: `P_B = B_prev.TsTo - B_prev2.TsTo`.
   - Elapsed time since B's last coda onset at prediction time: `E_B = t_pred - B_prev.TsTo` (must be `> 0`).
   - Abstain if `B_prev` or `B_prev2` is missing.
6. **Target:** `y = log10(G)`.
7. **Matched unheard-future quadruplet subset:** The subset of qualifying triplets where role `A` produces a subsequent coda `A_unheard` in the same `REC` with `nClicks_clean >= 3`, `Duration > 0`, `B_next.TsTo < A_unheard.TsTo <= B_next.TsTo + 30.0` s (strictly after `B_next` begins, so `B` could not have heard `A_unheard` before starting `B_next`).

## Models, cross-validation, and controls

All models are ordinary least squares (OLS) fitted **only on training dates** inside **Leave-One-Date-Out (LODO)** cross-validation across all qualifying dates:

- **`M0` (Baseline — B's own rhythm & elapsed time):**
  `y ~ 1 + log10(P_B) + log10(E_B)`
- **`M1` (Primary cue — adds A's just-heard tempo):**
  `y ~ 1 + log10(P_B) + log10(E_B) + log10(A_heard.Duration) + log10(A_heard.mean_ICI)`
- **Single-feature diagnostics (secondary):**
  - `M1_dur`: `y ~ 1 + log10(P_B) + log10(E_B) + log10(A_heard.Duration)`
  - `M1_ici`: `y ~ 1 + log10(P_B) + log10(E_B) + log10(A_heard.mean_ICI)`
  - `M1_nclicks`: `y ~ 1 + log10(P_B) + log10(E_B) + log10(A_heard.Duration) + log10(A_heard.mean_ICI) + A_heard.nClicks_clean`
- **`M_unheard` (Causal-direction decoy — A's next unheard coda):**
  On the matched quadruplet subset, fit `y ~ 1 + log10(P_B) + log10(E_B) + log10(A_unheard.Duration) + log10(A_unheard.mean_ICI)` and compare `Gain_heard = MSE(M0) - MSE(M1)` versus `Gain_unheard = MSE(M0) - MSE(M_unheard)` on the exact same targets.
- **Within-recording permutation null:** Permute `(A_heard.Duration, A_heard.mean_ICI)` 2,000 times (fixed seed `20270102`) within each `REC` among qualifying triplets (holding `P_B`, `E_B`, `G`, and date splits fixed) and recompute equal-date LODO `Gain_heard`.

## Scoring, uncertainty, and pass/fail criteria

- **Primary metric:** Equal-date mean LODO MSE reduction `Gain_heard = mean_d [MSE_d(M0) - MSE_d(M1)]` across qualifying dates `d` (each date weighted equally so no single busy date dominates). Also report pooled (triplet-weighted) gain and per-date breakdown.
- **Uncertainty:** Date-cluster bootstrap (10,000 resamples of dates with replacement, seed `20270102`) for 95% confidence intervals, plus leave-one-date-out sensitivity of the equal-date mean.
- **Coverage gate:** At least 5 qualifying dates and at least 100 deduplicated triplets (and at least 50 matched quadruplets for the heard-vs-unheard test).
- **Pass criteria (all four required to claim exploratory support):**
  1. Equal-date LODO `Gain_heard >= +0.005` log10-s^2,
  2. Date-cluster bootstrap 95% CI of `Gain_heard` strictly `> 0`,
  3. Within-recording permutation one-sided `p < 0.025`,
  4. On matched quadruplets, `Delta_causal = Gain_heard - Gain_unheard > 0` with date-cluster bootstrap 95% CI strictly `> 0`.
- **Fail condition:** If the coverage gate passes and any of (1)–(4) fails, the hypothesis is **not supported / retired** on these recordings.

## What could this study detect? (Power note)

With ~13 Dominica dates and an expected few hundred deduplicated non-overlapping exchange triplets, date-clustered LODO has strong power to detect a consistent cross-date acoustic pacing effect that reduces log-latency variance by >= 2–3% (roughly `>= 0.005` log10-s^2), while weak, individual-specific, or rare context-dependent reactions (< 1% variance explained) or reactions restricted to overlapping starts (`G <= 0.05` s) will not clear the gate. Any null result therefore bounds consistent cross-date pacing of non-overlapping reply latencies on `S01`, not all possible acoustic responses.
