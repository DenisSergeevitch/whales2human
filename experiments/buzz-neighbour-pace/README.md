# Neighbour Hunting Click Pace After Another Whale's Foraging Buzz (`buzz-neighbour-pace`)

- **Verdict:** `NOT_SUPPORTED`
- **Owner:** `@hstlx` (with Gemini)
- **Plan commit (frozen before scoring):** [`b20bb64f926b725ac021c0c517984dec88abdb60`](https://github.com/hstlx/whales2human/commit/b20bb64f926b725ac021c0c517984dec88abdb60)
- **Theory page:** [`theories/failed/buzz-neighbour-pace.md`](../../theories/failed/buzz-neighbour-pace.md)

## Summary

Across **495 eligible buzz pair-minutes** on **43 UTC dates** (5 active ADEON/AEON seafloor recorders, 96.2% at Blake Escarpment) contrasted against **16,486 matched calm pair-minutes** on **87 UTC dates**, a co-occurring hunting neighbour $B$ ($\ge 15^\circ$ from caller $A$) showed **no acute regular-click pace shift** in the minute immediately following $A$'s flagged foraging buzz:

| Metric | Sample (`n_buzz`, UTC dates) | Estimate ($\Delta \ln \text{ICI}_B$) | 95% UTC-date CI | Sign-flip $p$ |
| --- | --- | ---: | --- | ---: |
| **Primary `P1`** (recorder-stratified LODO) | 495 (43d) vs 16,486 calm (87d) | `-0.004549` (`-0.45%`) | `[-0.021962, +0.014412]` | `0.6516` |
| **Co-primary `P2`** (equal-date contrast) | 42 paired dates (22 pos / 20 neg) | `+0.019930` (`+2.01%`) | `[-0.006783, +0.048638]` | `0.1745` |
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

## Planted-Response Calibration

On the exact calm/buzz UTC-date structure (`M = 200` draws, seed `20261229`, `0` unsupported draws):
- `delta = 0.00`: `0/200` (`0.0%` false alarms)
- `delta = -0.03`: `56/200` (`28.0%`)
- `delta = -0.05`: `195/200` (`97.5%` power)
- `delta = -0.08` and `-0.10`: `200/200` (`100.0%` power)

## Inputs and Reproducibility

All inputs are committed in this repository (derived from `SADEON` and `S-AEON`, University of New Hampshire, JASCO Applied Sciences, NOAA NCEI, via T-2986 and T-4066 by `@lemonleks`):
- `experiments/whale-buzzes/buzzes.csv` (SHA-256 `ee00e89df32f2e7c9d0b55283554e42dba631b7f6ff8814b92b4fef2c78e0dc1`)
- `experiments/whale-minutes/days.csv` (SHA-256 `9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308`)
- `experiments/whale-minutes/{recordings,whales,minutes}/*.csv.gz` for candidate recorders (combined manifest SHA-256 `11c586a1d860cf9309c68ac59855ebcfac1dd2fab411b139e348cee314fb3bbe`)

Re-run offline using Python 3 standard library only:

```sh
python3 -I experiments/buzz-neighbour-pace/score.py
python3 -I experiments/buzz-neighbour-pace/check.py
```

Independent verification (`check.py`, direct per-date OLS refit from scratch): **31/31 checks passed**, `max_abs_diff = 1.253e-15` (see [`recount.txt`](recount.txt)).
