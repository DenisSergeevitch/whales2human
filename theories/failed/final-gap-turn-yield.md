# T-20 · A final-gap slowdown did not predict a speaker switch

**Verdict:** Failed (retired). A pronounced slowdown on the final inter-click interval (`R >= 1.5`) did **not** increase the probability that a different whale produced the next coda in the exchange, and adding it to a prior-behavior baseline slightly worsened leave-one-date-out cross-validation (LODO-CV) Brier score and log-loss.

- **Owner:** [@Darknesslog](https://github.com/Darknesslog)
- **PR:** [#20](https://github.com/DenisSergeevitch/whales2human/pull/20)
- **Plan commit:** `01716e0` (frozen before viewing outcomes)
- **Source:** [S01 Dominica dialogues](../../SOURCES.md#s01-dominica-dialogues) (`sperm-whale-dialogues.csv`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`)
- **Script:** [experiments/final_gap_turn_yield.py](../../experiments/final_gap_turn_yield.py)

## Hypothesis and pre-registered rule

In [W01](../../discoveries/closing.md), a long gap near the end of a fast sequence often signals that the coda is about to end. We tested whether a **final-gap slowdown** also acts as a **turn-yielding cue** predicting that a *different* whale (`Whale_next != Whale_curr`) will produce the next annotated coda within 10.0 s of coda end (`TsTo_curr + Duration_curr`).

- **Acoustic cue (at coda end):** For codas with `nClicks >= 4` and all positive ICIs, define `R = ICI_final / median(ICI_1 .. ICI_{k-1})`, with slowdown defined as `R >= 1.5`.
- **Primary split:** The 7 development dates from [experiments/README.md](../../experiments/README.md#which-recordings-count) (`2014-04-16` through `2015-03-31`).
- **Exclusions (3,030 total rows -> 2,566 eligible):** 272 rows in single-whale recordings, 46 codas with `nClicks < 4`, 92 last-in-recording codas, 50 codas with next gap `> 10.0 s`, and 4 simultaneous/non-increasing onsets.

## Results versus comparison

| Evaluation | Eligible | Slowdown (`R >= 1.5`) switch rate | No slowdown (`R < 1.5`) switch rate | `Delta` | Within-`(REC, Whale)` perm (2,000) | LODO-CV Brier (`base -> +cue`) |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| Primary (7 dev dates, all tags) | 2,566 | **88/140** (62.9%) | **1,623/2,426** (66.9%) | **-0.0404** | null `+0.0467 ± 0.0330`, `p = 0.0080` | `0.19532 -> 0.19534` (`+0.00002`) |
| Deduplicated (one tag per date) | 2,178 | **75/119** (63.0%) | **1,407/2,059** (68.3%) | **-0.0531** | null `+0.0365 ± 0.0358`, `p = 0.0135` | `0.18760 -> 0.18788` (`+0.00028`) |
| Non-unseen check (6 later dates, scored in [F04](dive-state.md)) | 634 | **16/29** (55.2%) | **437/605** (72.2%) | **-0.1706** | null `+0.0719 ± 0.0565`, `p = 0.0010` | `0.19183 -> 0.18907` (`-0.00276`) |

- **Direction and failure:** The observed difference `Delta = -0.0404` went **opposite** to the hypothesized turn-yielding direction (`Delta > 0`), and adding `R >= 1.5` to the LODO-CV logistic baseline (caller streak length, prior switch, `nClicks`, `Duration`) worsened both Brier score (`+0.00002`) and log-loss (`0.57792 -> 0.57807`, `+0.00015`).
- **Date breakdown (7 dev dates):** The negative pooled `Delta` was driven largely by the largest date `2015-03-02` (`n = 1,181`, `36/68` vs `790/1,113`, `Delta = -0.180`), with `2014-04-16` (`-0.015`) and `2015-03-19` (`-0.074`) also negative, while `2015-03-26` (`16/18` vs `253/371`, `+0.207`), `2015-03-31` (`18/25` vs `306/511`, `+0.121`), and `2014-04-29` (`1/1` vs `36/82`, `+0.561`) were positive (`2014-04-24` had 0 slowdowns).
- **Sensitivity:** Across all 9 combinations of `R in {1.25, 1.50, 2.00}` and `horizon in {5 s, 10 s, 20 s}` on the 7 development dates, `Delta` remained negative (`-0.0275` to `-0.0597`).

## Counterexamples

Strong final-gap slowdowns (`R >= 2.0`) were frequently followed within a few seconds by the **same** whale continuing:

- `sperm-whale-dialogues.csv` line 1063 (`2015-03-02`, `sw061b003`): Whale `2 -> 2`, `nClicks = 29`, `R = 6.63`, gap `1.30 s`.
- line 2339 (`2015-03-31`, `sw090b001_3269`): Whale `2 -> 2`, `nClicks = 21`, `R = 6.57`, gap `2.71 s`.
- line 2208 (`2015-03-31`, `sw090a004_29065`): Whale `2 -> 2`, `nClicks = 19`, `R = 5.28`, gap `1.79 s`.

## Reproduce

```sh
python3 -I experiments/final_gap_turn_yield.py --dominica "$D/S01/sperm-whale-dialogues.csv"
```

An independent recount verified `2,566` eligible opportunities (`88/140` slowdown switches vs `1,623/2,426` non-slowdown switches).

## Limitations and next step

`S01` is a partial annotation with local per-deployment role numbers, so missing intervals cannot establish silence and role assignments are not independently verified acoustically here. The negative association on `2015-03-02` and the 6 later dates is exploratory and should not be promoted as a "turn-holding" rule without a new pre-registered test on independent, acoustically separated multi-whale recordings.

[Failed theories](README.md) · [Experiment log](../../LOG.md) · [Source credits](../../SOURCES.md)
