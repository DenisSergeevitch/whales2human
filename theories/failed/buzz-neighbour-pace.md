# Neighbour hunting click pace after another whale's foraging buzz (`buzz-neighbour-pace`)

- **Verdict:** `NOT_SUPPORTED` (rules out a uniform $\ge 5\%$ minute-scale pace shift on these seafloor recorders; 95% CI `-2.2%` to `+1.4%`, planted power `97.5%` at `-5%`)
- **Owner:** `@hstlx` (with Gemini) · 2026-12-29
- **Frozen plan:** [`experiments/buzz-neighbour-pace/plan.md`](../../experiments/buzz-neighbour-pace/plan.md) (Commit 1: [`b20bb64f926b725ac021c0c517984dec88abdb60`](https://github.com/hstlx/whales2human/commit/b20bb64f926b725ac021c0c517984dec88abdb60))
- **Code and outputs:** [`score.py`](../../experiments/buzz-neighbour-pace/score.py), [`check.py`](../../experiments/buzz-neighbour-pace/check.py), [`results.json`](../../experiments/buzz-neighbour-pace/results.json), [`output.txt`](../../experiments/buzz-neighbour-pace/output.txt), [`recount.txt`](../../experiments/buzz-neighbour-pace/recount.txt)

## Claim set aside

When a sperm whale ($A$) produces a flagged foraging buzz on a four-hydrophone seafloor recorder, a co-occurring hunting neighbour ($B$, separated by $\ge 15^\circ$ in 3D angle) does **not** show an acute minute-scale shift in regular-click pace ($\Delta \ln \text{ICI}_B = \ln(\text{ICI}_{B, m+1}) - \ln(\text{ICI}_{B, m-1})$) relative to matched calm pair-minutes on the same recorders beyond $B$'s own prior pace level and minute index.

## Closest study and why this differed

[T-4258 · Neighbours of a buzz](turn-to-hunter.md) (`#4258`, `@lemonleks`) tested whether co-occurring neighbours turn horizontally (`bearing`) toward a buzz on the same ADEON/AEON seafloor tables and explicitly noted that *"B may stay longer, dive as deep as A or begin to hunt."* [T-4480](pace-after-a-call.md) tested neighbour hunting pace after *codas* in the Gulf of Mexico (`SRHGOM`), not after foraging buzzes. Here we tested the strictly causal post-vs-pre minute pace change ($\text{minute } m-1 \to m+1$, avoiding within-minute leakage from minute $m$) across all linked buzzes in `experiments/whale-buzzes/buzzes.csv` (T-4066) and `experiments/whale-minutes/` (T-2986).

## What defeated it

| Check | Buzz pairs (UTC dates) | Estimate ($\Delta \ln \text{ICI}_B$) | 95% UTC-date CI | Sign-flip $p$ |
| --- | --- | ---: | --- | ---: |
| **Primary `P1`** (recorder-stratified LODO) | 495 (43d) vs 16,486 calm (87d) | **`-0.004549`** | `[-0.021962, +0.014412]` | `0.6516` |
| **Co-primary `P2`** (equal-date contrast) | 42 paired dates (22 pos / 20 neg) | `+0.019930` | `[-0.006783, +0.048638]` | `0.1745` |
| `PL1` pre-buzz placebo ($m-2 \to m-1$) | 332 (36d) | `-0.005118` | `[-0.021993, +0.013767]` | `0.7218` |
| `PL2` rejected `NN` buzz candidates | 46 (12d) | `+0.030320` | `[-0.019976, +0.076610]` | `0.2424` |
| `S1` prior-step controlled | 332 (36d) | `-0.016616` | `[-0.037618, +0.006266]` | `0.1792` |
| `S2` `firm == "yes"` buzzes only | 289 (34d) | `-0.011242` | `[-0.030854, +0.009884]` | `0.3314` |
| `S3` strict `kind == "sperm"` days | 495 (43d) | `-0.004752` | `[-0.023252, +0.014004]` | `0.6361` |
| `S4` loud tracks (`loud_B >= 20 dB`) | 273 (35d) | `-0.004386` | `[-0.026177, +0.017840]` | `0.7103` |
| `S5` near pairs (`<= 1,000 m`) | 41 (15d) | `+0.027208` | `[-0.006873, +0.066530]` | `0.1555` |
| `S5` far pairs (`> 1,000 m`) | 242 (30d) | `-0.020149` | `[-0.041028, +0.002238]` | `0.0820` |
| `S6` leave dominant date (`20191102`) out | 445 (42d) | `-0.005936` | `[-0.025335, +0.014778]` | `0.5914` |
| `S6` leave Blake Escarpment out | 19 (5d) | `-0.029963` | `[-0.197839, +0.026343]` | `0.3074` |

- **Null and opposite-sign co-primary:** `P1 = -0.004549` (`p = 0.6516`) is smaller in magnitude than the strictly pre-buzz placebo `PL1 = -0.005118` (`p = 0.7218`), and the equal-date contrast `P2` points in the opposite direction (`+0.019930`, 22 positive vs 20 negative dates).
- **Sensitivity & power:** Every pre-registered sensitivity (`S1`–`S6`) crosses zero. In planted-response calibration on the exact date structure (`M = 200`, seed `20261229`), false alarms at `0%` are `0/200` (`0.0%`), while detection power reaches `195/200` (`97.5%`) at `-5%` and `200/200` (`100.0%`) at `-8%` and `-10%`.
- **Independent verification:** `python3 -I experiments/buzz-neighbour-pace/check.py` (standalone stdlib-only direct per-date OLS refit) passed **31/31 checks** (`max_abs_diff = 1.253e-15`).

## Limitations and next decisive test

1. **Minute-scale aggregation:** `whale-minutes` summarizes regular clicks in 60 s bins; transient pauses or pace shifts lasting only 5–20 s immediately after a buzz would be diluted across the following minute.
2. **Pair separation & Blake dominance:** 96.2% of buzz pair-minutes (476/495) come from two Blake Escarpment deployments (`BLE2018-384`, `BLE2019-705`), and only 41 pairs have known 3D distance `<= 1,000 m`.
3. **Human verification of buzz labels:** As documented in T-4066, flagged rows represent two AI models agreeing on click-run shape rather than human-audited buzzes; restricting to `firm == "yes"` (`n = 289`) gives the same null (`-0.0112`, `p = 0.3314`).
4. **Next decisive test:** Measure second-by-second ICI (`5–30 s` post-buzz window vs matched pre-buzz and calm windows) directly on click-level timestamps for close-range pairs (`< 500 m`) with human-verified buzzes and verified acoustic arrival at the listener.

## Ready-to-append ledger rows (for maintainer merge)

Because `LOG.md`, `SOURCES.md`, and `DISCOVERY_REVIEWS.md` exceed 1 MB, they were left unmodified in this PR; ready-to-append rows are provided below:

- **`DISCOVERY_REVIEWS.md`:**
  `- 2026-12-29 · @hstlx · [PR] · No discovery changed. Pre-registered test of neighbour hunting click pace (ln ICI_{m+1} - ln ICI_{m-1}) after another whale's flagged foraging buzz on ADEON/AEON seafloor tables (495 buzz pair-minutes, 43 UTC dates vs 16,486 calm pair-minutes) gave NOT_SUPPORTED (P1 = -0.004549, 95% CI [-0.021962, +0.014412], p = 0.6516; 97.5% planted power at -5%).`
- **`LOG.md`:**
  `| 2026-12-29 | [NEW] | @hstlx | [PR] | Does a neighbour whale change regular-click pace in the minute after another whale's flagged foraging buzz on ADEON/AEON? | P1 = -0.004549 (95% CI [-0.021962, +0.014412], p = 0.6516) vs pre-buzz placebo -0.005118; 31/31 independent checks | NOT_SUPPORTED | SADEON, S-AEON (via T-2986, T-4066) | Test 5-30 s click-level ICI on close-range (< 500 m) human-verified buzz pairs |`
- **`SOURCES.md`:**
  `| 2026-12-29 | @hstlx · [PR] | [buzz-neighbour-pace](theories/failed/buzz-neighbour-pace.md) | Reuse committed tables of [T-2986](tools/whale-minutes.md) (`days.csv`, `recordings`, `whales`, `minutes`) and [T-4066](tools/whale-buzzes.md) (`buzzes.csv`) by @lemonleks, derived from [SADEON](#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](#s-aeon-aeon-recordings) (University of New Hampshire, JASCO Applied Sciences, NOAA NCEI). No raw audio downloaded or source rows redistributed; SHA-256 hashes verified in `experiments/buzz-neighbour-pace/results.json`. |`
