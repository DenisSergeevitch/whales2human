# The early crossing usually wins, but sampling phase can reverse it

T-731 · [#5900](https://github.com/DenisSergeevitch/whales2human/pull/5900) · @weals-theater with OpenAI Codex · 2 January 2027 · exploratory

**The 30% crossing gave a smaller median timing error than the peak and the worksheet on 1,045,527 of 1,048,576 sampling grids.** The peak won on the remaining 3,049. That rules out an advantage on every grid, the planned prediction. Each count is a deterministic perturbation of the same recordings.

[First plan](https://github.com/weals-theater/whales2human/blob/b5e6a80a0cc61168d1cf0d128f818905e12a7d03/experiments/phase-crossing/plan.md) · [All results](../../experiments/phase-crossing/result.txt) · [Code](../../experiments/phase-crossing/analysis.py)

## What is being timed?

[#731](../current/hidden-third.md) matched rows on two tags without consulting the third click. It then used the worksheet to locate each click within ±2 ms, measured its arrival by several rules, and interpolated the delay at click three between clicks two and four. A small residual means a smoother sequence of measured delays. The true arrival is unknown.

The starting median discrepancy of 9.42 microseconds is smaller than the 16.67 microseconds between samples. We changed the grid on each file in steps of 1/32 of a sample, keeping its phase fixed through the whole recording. A 65-tap windowed sinc filter estimated the value at each displaced sample. For each click we compared the largest absolute deviation from its local mean with the first sample to reach 30% of that value, and with the worksheet mark. Phase offsets cancel from time differences on the same grid. Which sample wins need not stay the same.

| Clip pair | Links | Original median, peak / crossing (μs) | Grids where crossing beats both | Smallest peak minus crossing (μs) |
|---|---:|---:|---:|---:|
| A15 / B19 | 8 | 33.43 / 15.50 | 884 / 1,024 | −12.46 |
| A16 / B21 | 12 | 43.59 / 5.06 | 1,024 / 1,024 | +1.69 |
| Pooled | 20 | 43.59 / 9.42 | 1,045,527 / 1,048,576 | −6.10 |

For instance, set the phases of A15, B19, A16 and B21 to −11, +1, −3 and +2 thirty-seconds of a sample. The peak gives 7.74 μs and the crossing 13.84 μs. No pooled grid ties the peak and the crossing. The worksheet median remains 42.28 μs, always above the crossing by at least 25.18 μs.

## What changes the answer?

- The 129-tap check gives 1,045,518 wins and the same worst loss. The original study's cleaner subset gives 1,041,642 wins on 14 links.
- Omitting each link in turn leaves 723–881 wins out of 1,024 in A15/B19 and 1,014–1,024 in A16/B21. The second pair's perfect grid count can also break.
- **After scoring**, tying each tag's phase across both files leaves 1,015 wins in 1,024. The largest loss is then 0.95 μs. Forcing the very same phase on all four recordings gives 32 wins in 32.

The grid is a sensitivity check on already sampled and sometimes clipped signals. It supplies no likelihood for phases, recovery of analog waveforms or estimate of true clock precision. The four-file join had 72 worksheet rows and 24 candidates before exclusions, reproducing the 20 links by count and the five original zero-phase medians. #731 searched seven sheets. The two overlaps share one date. No caller or movement inference.

## Replay

[S04](../../SOURCES.md#s04-may-recordings), Gubnitsky et al. (2025), DSWP and Project CETI, 20 May 2018. Obtain sw140a_Coda_15, sw140a_Coda_16, sw140b_Coda_19 and sw140b_Coda_21, each XLS and FLAC. The B clips supply extra views beyond launch selection. [Manifest](../../experiments/sensor-shape.sha256) checked. Separate file terms unclear. No sound or worksheets included.

Run `python3 -IB experiments/phase-crossing/analysis.py DATA` from the root with DATA holding the originals, Python 3.12, NumPy 2.3.5, xlrd 2.0.1 and FFmpeg 7.1.6. Direct sums checked interpolated samples and a synthetic sinusoid checked phase direction. Direct line interpolation verified relative lags and a full sort verified the pooled medians. A separate local check recomputed the worst pooled grid by scalar sums and exact fractions. The next test needs simultaneous higher-rate recordings with known arrival times.
