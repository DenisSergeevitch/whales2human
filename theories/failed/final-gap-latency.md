# T-1290 · A caller's final-gap slowdown did not reliably forecast the recipient's turn-transition latency

**Retire this forecast.** Adding the caller's log final-gap slowdown ratio (`log(ICI_last / median(ICI_1..k-2))`) reduced equal-date MAE on `log(dt + 0.1)` by only `+0.004466` across the six `LATER` dates (from `0.960756` to `0.956290`), failing both the `+0.01` pre-registered threshold and the within-recording circular-shift control (`326/999` shifts matched or beat the observed gain, `p95 = +0.005750`, upper tail `0.3270`). On the separate 2016 deployment `sw103a` (`n = 11`), adding the ratio worsened MAE by `−0.024398`.

T-1290 · [#1290](https://github.com/DenisSergeevitch/whales2human/pull/1290) · @lebedevilya with Antigravity · [Frozen plan](../../experiments/final-gap-latency/plan.md) (commit `8d11434be`) · [Scorer](../../experiments/final-gap-latency/score.py) · [Independent check](../../experiments/final-gap-latency/check.py) · Exploratory reuse of [S19A](../../SOURCES.md#s19a-retagged-deployment).

> **Post-scoring correction (after review):** The first scored revision grouped cross-tag role-1 duplicates by raw `Date` text, which missed eight `sw090a`/`sw090b` pairs because `S19A` stores `sw090a`'s month in Hebrew (`31-מרץ-2015` vs `31-03-2015`; 93 flagged rows, 268 DEV cases, DEV slope `−0.044842`, LATER MAE `0.952551 → 0.948961`, gain `+0.003590`, `sw103a` `−0.017055`). Grouping by tag day number (`tag[:-1]`, matching T-189/T-689) flags all 109 rows in 58 pairs and produces the corrected numbers below; the verdict (Retire) is unchanged.

## Motivation and design

[T-689](last-voice.md) showed that a stretched final gap did not help predict *which* role returns next on S19A and recommended testing response latency next. [T-537](short-return.md) previously tested whether a *short* relative final gap predicted an earlier `B` return *relative to `A`'s return* (comparing return order and log-time across S01, S19A, S04 and S81A). Here we test directly on S19A's single-tag-per-date splits (`DEV` → `LATER` + `sw103a`) whether the continuous final-gap slowdown ratio predicts `B`'s absolute non-overlapping turn-transition latency (`0 < dt <= 8.0 s` after `A_end`) beyond a 10-feature turn-history ridge baseline, with within-`(Tag, REC, A_role)` circular shifts, a binary `ratio >= 1.5` check, and a `Focal-B / nonfocal-A` subset check.

Using one selected tag per date from [S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag et al., SHA-256 `17b37605...9856`, matching [T-189](identity-reply.md) and [T-689](last-voice.md)), we fit standardized ridge regression (`lambda = 1.0`, free intercept) strictly on the 7 `DEV` dates and score the 6 `LATER` dates (equal date weight) and `sw103a` separately.

| Selection stage | DEV | LATER | 103a |
| --- | ---: | ---: | ---: |
| Candidate rows on selected tags | 2423 | 589 | 134 |
| Invalid or tied cue / history | 150 | 43 | 0 |
| Disputed role-1 cue or history (cross-tag ≤2 ms) | 50 | 30 | 0 |
| Earlier mark still active at A onset | 565 | 93 | 28 |
| No recent B in prior 8 s | 664 | 181 | 58 |
| No next mark within 8 s of A end | 39 | 7 | 4 |
| Next start at or before A end (overlap) | 456 | 80 | 21 |
| Invalid, tied or disputed next mark | 5 | 3 | 0 |
| Next start is A repeat | 184 | 37 | 8 |
| Next start is third role | 44 | 3 | 4 |
| **Retained non-overlapping B returns** | **266** | **112** | **11** |

Whole-file duplicate screening (grouped by tag day number `tag[:-1]`) flagged 109 cross-tag role-1 rows in 58 pairs across all 3,933 S19A rows. On `DEV`, the fitted standardized slope on `log_ratio` was `−0.058447` (negative, matching the turn-yielding direction) and `−0.093775` for the binary `ratio >= 1.5` variant.

## Results and controls

| Tag | n | History MAE | +Ratio MAE | Gain | +Ratio≥1.5 Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| `sw091b` | 29 | 0.826288 | 0.830621 | −0.004333 | +0.002885 |
| `sw097a` | 10 | 0.991922 | 0.990208 | +0.001714 | +0.000456 |
| `sw100b` | 28 | 0.831854 | 0.831076 | +0.000778 | +0.000436 |
| `sw115b` | 13 | 1.200717 | 1.184431 | +0.016286 | +0.006318 |
| `sw133b` | 21 | 0.913110 | 0.912754 | +0.000356 | +0.015788 |
| `sw134a` | 11 | 1.000646 | 0.988650 | +0.011997 | −0.008255 |
| **Equal dates (`LATER`)** | **112** | **0.960756** | **0.956290** | **+0.004466** | **+0.002938** |
| Separate `sw103a` | 11 | 0.744748 | 0.769146 | −0.024398 | −0.008342 |

- **Leave-one-date-out (`LATER`):** gains stay small and positive (`+0.002102` omitting `sw115b` to `+0.006226` omitting `sw091b`).
- **Circular-shift control:** 999 nonzero circular shifts of `log_ratio` within `(Tag, REC, A_role)` (98 movable rows in 33 varying blocks, seed `2026`, fixed model) yielded null median `+0.001067`, 95th percentile `+0.005750`, and upper tail **`0.3270`** (`326/999 >= +0.004466`).
- **Focal-B / nonfocal-A subset (`LATER`, fixed predictions, `n = 32`):** History MAE `0.973568` vs `+Ratio` `0.968880` (gain `+0.004687`).
- **Notable counterexamples (CSV line locators):**
  - `sw100b` lines 2974→2975 (`sw100b001_10029`, role 3→2): stretched ending (`log_ratio = +0.573`), actual `dt = 1.435 s`.
  - `sw091b` lines 2782→2783 (`sw091b004_27401`, role 1→2): stretched ending (`log_ratio = +0.370`), actual `dt = 2.341 s`.
  - `sw100b` lines 2928→2929 (`sw100b001_93`, role 3→2): accelerated ending (`log_ratio = −0.675`), actual `dt = 0.347 s`.

## Replay and independent check

Standard library only (Python 3.11+, verified on Python 3.12.3). Keep `S19A` outside the repository.

```sh
python3 -I experiments/final-gap-latency/score.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
python3 -I experiments/final-gap-latency/check.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
```

`check.py` re-parses S19A without importing `score.py`, solves ridge via Cholesky decomposition, and independently verifies disputed and retained counts (not intermediate funnel exclusions), all 6 per-date `LATER` gains, LODO bounds, binary `>=1.5` and `Focal-B / nonfocal-A` subsets, `sw103a`, and the 999-draw circular-shift `p95` and upper tail under frozen seed `2026` to `1e-6` (and checks that an independent second seed `7777` keeps upper tail `> 0.20`).

## Limits and next test

All S19A dates have been examined in earlier analyses; this is an exploratory reuse of familiar annotations, not independent biological replication. Local `Whale` role numbers are deployment-local and cannot prove that `B` heard `A` or verify direct sound paths. Conditioning on observed non-overlapping `B` returns excludes overlaps and missing follow-ups. **Next decisive test:** continuous, independently localized multi-tag exchanges on unseen dates with verified direct-path arrival times at the listener.
