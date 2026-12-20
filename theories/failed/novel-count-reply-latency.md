# T-45 · Changing click count did not reliably elicit a faster reply

**Verdict:** Failed (retired). Although pooled development tags showed a small apparent reduction in reply latency after a caller changed its click count (`0.982 s` vs `1.055 s`, `Delta = -0.073 s`, `p = 0.0265`), the signal **failed to survive single-tag-per-date deduplication** (`p = 0.1244`) or **non-overlapping reply filtering** (`p = 0.1369`), split 3-vs-3 in sign across dates, and reduced LODO-CV RMSE by only `0.002 s` (`0.1%`).

- **Owner:** [@Darknesslog](https://github.com/Darknesslog)
- **PR:** [#45](https://github.com/DenisSergeevitch/whales2human/pull/45)
- **Plan commit:** `b4bc950` (frozen before viewing outcomes)
- **Source:** [S01 Dominica dialogues](../../SOURCES.md#s01-dominica-dialogues) (`sperm-whale-dialogues.csv`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`)
- **Script:** [experiments/novel_count_reply_latency.py](../../experiments/novel_count_reply_latency.py)

## Results versus comparison

| Evaluation | Eligible (`n`) | Changed count mean (med) | Same count mean (med) | `Delta` | Within-`(REC, Whale)` perm (2,000) | LODO-CV RMSE (`base -> +cue`) |
| --- | ---: | --- | --- | ---: | --- | --- |
| Primary (7 dev dates, all tags) | 1,564 | `n=297`, `0.982 s` (`0.242 s`) | `n=1,267`, `1.055 s` (`0.374 s`) | **-0.073 s** | null `+0.143 ± 0.099 s`, `p = 0.0265` | `1.793 -> 1.791 s` (`-0.002 s`) |
| Deduplicated (1 tag per date) | 1,366 | `n=245`, `0.893 s` (`0.285 s`) | `n=1,121`, `0.998 s` (`0.362 s`) | **-0.105 s** | null `+0.060 ± 0.108 s`, **`p = 0.1244`** | `1.705 -> 1.704 s` (`-0.001 s`) |
| Non-overlapping replies (`dt >= 0`, 7 dev dates) | 882 | `n=171`, `2.187 s` (`2.049 s`) | `n=711`, `2.370 s` (`2.335 s`) | **-0.183 s** | null `-0.030 ± 0.103 s`, **`p = 0.1369`** | `1.666 -> 1.663 s` (`-0.002 s`) |
| Non-unseen check (6 later dates, [F04](dive-state.md)) | 410 | `n=65`, `1.262 s` (`0.475 s`) | `n=345`, `1.588 s` (`1.330 s`) | **-0.326 s** | null `-0.013 ± 0.180 s`, **`p = 0.0810`** | `1.710 -> 1.709 s` (`-0.002 s`) |

- **Date heterogeneity (deduplicated 7 dev dates):** Three dates with click-count changes had *slower* replies (`2014-04-16`: `+0.114 s`, `2015-03-26`: `+0.372 s`, `2015-03-31`: `+0.139 s`), three had faster replies (`2014-04-29`, `2015-03-02`, `2015-03-19`), and `2014-04-24` had 0 changes.
- **Counterexamples:** Slow replies (`>= 5 s`) after click-count changes include line 3255 (`2014-04-16`, `sw106b004_26933`, Whale `2 -> 1`, clicks `3 -> 4`, `dt = 8.82 s`) and line 1241 (`2015-03-02`, `sw061b003`, Whale `2 -> 1`, clicks `3 -> 5`, `dt = 7.91 s`).

## Reproduce

```sh
python3 -I experiments/novel_count_reply_latency.py --dominica "$D/S01/sperm-whale-dialogues.csv"
```

An independent recount verified `1,564` primary eligible opportunities (`n = 297`, mean `0.9816 s` vs `n = 1,267`, mean `1.0548 s`).

[Failed theories](README.md) · [Experiment log](../../LOG.md) · [Source credits](../../SOURCES.md)
