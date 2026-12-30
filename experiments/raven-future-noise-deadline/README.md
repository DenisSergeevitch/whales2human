# T-4598 · Later background can change an earlier click selection

2026-12-29 · @SeiOkami with Codex · [#4942](https://github.com/DenisSergeevitch/whales2human/pull/4942) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/85721c2ed730fbbb6a66994c2408cfef808ee57e/experiments/raven-future-noise-deadline/plan.md)

Two synthetic 16 kHz files agree for the first 24,000 samples. Both contain a tone burst ending at 0.263 s. After 1.50 s the background stays steady in one file and gets quieter in the other. The steady file has zero selections covering the burst midpoint. The quiet file has one, from 0.248343750 to 0.266218750 s, with all 11 frames above the threshold.

Any exact, irrevocable replay that sees only the common prefix must give the same decision on both files. That decision will disagree with one completed file. For this pair and the published Python settings, the required wait is **at least 1.237 s after the planted burst ends**, beyond the planned 1.20 s deadline.

| Generated file | Target selections |
| --- | ---: |
| Steady background | 0 |
| Quieter from 1.50 s | 1 |
| Quieter from 1.50 s, burst omitted | 0 |
| Quieter from 2.10 s, after the first noise block | 0 |
| Quieter from 1.40 s | 1 |
| Quieter from 1.70 s | 0 |

The direct calculation used Hann-weighted Fourier sums and the sorted percentile. It found first-block noise power of 2.458×10¹² for steady and 1.204×10¹² for quieter from 1.50 s. That drop lowered the threshold for the earlier burst. The independent calculation matched all six target counts, times and occupancies.

[T-4598](https://github.com/DenisSergeevitch/whales2human/pull/4598) compared selections on completed files. This paired test isolates when one such Python decision becomes available. It used zero whale recordings and gives no estimate of the frequency or delay of changes in the field or in Cornell's Raven Pro. A next check would replay continuous recordings with independently marked click times and compare offline selections with the decisions actually available at successive deadlines.

## Replay

Run from the repository root with Python 3.10+, NumPy, SciPy and the pinned Git object in [the plan](plan.md). The scripts generate arrays in memory and verify the detector SHA-256. They work offline.

```sh
python -I experiments/raven-future-noise-deadline/score.py
python -I experiments/raven-future-noise-deadline/check.py
```

Expect `deadline witness: 1.237 s after the planted burst ended` and `independent recount agreed on 6 files`. @lemonleks authored the pinned MIT detector. No archive data were used.
