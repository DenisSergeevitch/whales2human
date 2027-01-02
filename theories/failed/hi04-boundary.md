# The short HI04 file accounts for most of the 274 seconds

T-5316 · @ignatnikitenko with OpenAI Codex · [#5643](https://github.com/DenisSergeevitch/whales2human/pull/5643) · [Plan](../../experiments/hi04-boundary/plan.md) at `e486cd50e7` · 2 January 2027

At the [SanctSound HI04](../../SOURCES.md#s5643h-sanctsound-hi04) noise flag on 14 January 2019, the file starting 15:52:33 UTC has 1,023,703,216 samples. At 48 kHz that gives 21,327.150 seconds. The next start at 21:47:59 is 21,326 seconds later. Assuming six hours gives 274 seconds of apparent overlap. Using the preceding file's duration gives 272.859 seconds. The actual file leaves **1.150 seconds**, failing the planned one-second tolerance.

## Why a single adjustment would be risky

All 61 nominal ends fell after the next start, by 0.264 to 2.008 seconds. Concatenating samples at the stated rate would put the last endpoint 69.235 seconds past the final filename boundary. This descriptive sum was added after scoring. Rounding a continuous sequence of exact boundaries to seconds could move the two outer endpoints by about a second in total. It cannot accumulate that discrepancy because each inner timestamp cancels.

| Duration subtracted from each start interval | Within one second | Fraction after dropping any one UTC date |
| --- | ---: | ---: |
| Left file | 18/61 | 26.8–31.6% |
| Six hours | 2/61 | 1.8–3.6% |
| Previous file, wrapping once | 7/61 | 8.8–12.3% |

The control also misses the flagged join, so the binary outcome there alone cannot distinguish durations. The residual after the flag is ordinary for this set. A recorder rate offset, overlapping samples or the way starts were assigned could each matter. For the [clock question](../current/coverage-clock.md), keep observations inside files until recorder logs or independently timed signals across boundaries establish how to join them. The noise label supplies a time to inspect. It gives no cause for the discrepancy.

## Replay

Run `python3 -I experiments/hi04-boundary/check.py | diff -u experiments/hi04-boundary/joins.txt -` from the root with internet access. Expect no differences. The [output](../../experiments/hi04-boundary/joins.txt) lists every residual in seconds, then January day, opportunities and passes in table order, then totals and deletion ranges. No exclusions or read failures. An independent byte check reads bytes 22–25 big endian (high count nibble in byte 21 is zero) and a separate count from the displayed residuals gives 18, 2 and 7.

One deployment, 7–21 January by left start plus the next boundary on the 22nd. Group with concurrent [HI03](hi03-noise.md) dates, possible OpenWhale excerpts and the [parallel level study](https://github.com/DenisSergeevitch/whales2human/pull/5642). No independent split, waveform comparison, whale assignment or evidence of actual repeated sound. The [November rate check](hawaii-week.md) stands.
