# Plan: Does a caller's final-gap slowdown predict the recipient's turn-transition latency?

- **Owner:** `@lebedevilya` (with Antigravity)
- **Status:** Frozen plan before scoring (exploratory reuse of `S19A` dates; not independent biological replication).
- **Parent / motivation:** Direct follow-up to [T-689](../../theories/failed/last-voice.md) ("Failed. Test latency with independent tracks") and [W01](../../discoveries/closing.md). T-689 showed that a stretched final gap did not help predict *which* role returns next; this test asks whether it forecasts *how soon* the returning other role starts.

## Scope, source and splits

- **Source:** [S19A](../../SOURCES.md#s19a-retagged-deployment) (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`).
- **One tag per date** (matching [T-189](../identity_reply.py) and [T-689](../last-voice-plan.md) to avoid multi-tag duplicate views):
  - `DEV` (training only, 7 dates): `sw106a`, `sw114b`, `sw119b`, `sw061b`, `sw078a`, `sw085a`, `sw090b`.
  - `LATER` (evaluation panel, 6 dates): `sw091b`, `sw097a`, `sw100b`, `sw115b`, `sw133b`, `sw134a`.
  - `SEPARATE` (2016 deployment, reported separately): `sw103a`.
- **Duplicate / quality screen:** Valid rows have positive integer `Whale` role, `nClicks >= 3`, and strictly positive `ICI1..ICI_{nClicks-1}`. Flag cross-tag role-1 near-duplicates (same date, different tag, equal `nClicks`, every `|ICI_i - ICI'_i| <= 0.002 s`) using the whole-file screen from T-189/T-689; exclude any opportunity whose cue, 30 s history, or outcome contains a disputed, tied, or invalid mark.

## Acoustic distinction, prediction time and target

- **Caller A and prediction time:** At `A_end = round(TsTo + sum(ICI_1..k-1), 9)` of a valid coda A (`k = nClicks >= 3`).
- **Acoustic cue:** Log final-gap slowdown ratio `r = log(ICI_{k-1} / median(ICI_1..k-2))`.
- **Recipient B:** Most recent different role (`Whale != A.Whale`) within the same `REC` that started in `[A_start - 8.0, A_start)` and ended strictly before `A_start`. Require all earlier marks in the 30 s history to end strictly before `A_start` (no ongoing overlap at A onset).
- **Target behavior and horizon:** Conditional on a unique next usable annotated start strictly after `A_end` and within `8.0 s` of `A_end` belonging to B, define turn-transition latency `dt = B_next_start - A_end` (`0 < dt <= 8.0 s`) and target `y = log(dt + 0.1)`. Missing follow-up, overlapping next starts (`next_start <= A_end`), or next starts by A or a third role are counted in the selection funnel and excluded from latency scoring (missing marks never imply silence).

## Competing explanations and models

- **Turn-yielding / punctuation cue:** A stretched final gap (`r > 0`) signals completion to B, shifting B's entry latency (expected negative slope: faster response after a closing slowdown) beyond B's own pace and A's length/duration.
- **Own-pace / shared-tempo null (strongest rival):** B's entry latency reflects B's own recent inter-coda pace, A's total duration/length, and local bout tempo; `r` adds no out-of-sample accuracy.
- **Models:** Standardize features on `DEV` only; fit ridge regression (`lambda = 1.0` on summed squared errors, free intercept) on `DEV` only:
  - **History baseline (10 features):** `A_duration`, `A_nClicks`, `A_start - B_prev_start`, `B_prev_duration`, `count_A_30s`, `count_B_30s`, `n_roles_30s`, `B_immediately_preceded_A`, `B_prev_iti` (B's prior inter-start interval in 30 s, 0 if missing), `B_prev_iti_missing`.
  - **Augmented model:** History baseline + `r`.

## Primary score, decision gates and controls

- **Primary score:** Equal-date MAE of `y = log(dt + 0.1)` on `LATER`; gain `G = MAE(history) - MAE(augmented)`.
- **Support floor:** At least 4 `LATER` dates with `>= 5` scored events each (otherwise inconclusive).
- **Pass rule (all required):**
  1. Equal-date MAE gain `G >= 0.01`.
  2. Positive gain on at least 4 of 6 `LATER` dates.
  3. Gain stays `> 0` under every leave-one-date-out omission in `LATER`.
  4. Observed gain strictly exceeds the 95th percentile of 999 within-`REC`, within-A-role nonzero circular shifts of `r` on `LATER` (seed `2026`, training model fixed, singleton blocks held fixed).
- **Failure rule:** If support passes and any gate fails, retire the forecast.
- **Secondary checks (fixed model, no retuning):**
  - Binary threshold variant (`r >= log(1.5)` instead of continuous `r`).
  - Subset where B is explicitly focal (`Focal == 1`) and A is nonfocal (`Focal == 0`).
  - Separate `sw103a` evaluation.
  - Independent second implementation (`check.py`) reading `S19A` directly without importing `score.py`.
