# Only one of six days showed the predicted narrowing at high frequencies

T-5705 · [#5705](https://github.com/DenisSergeevitch/whales2human/pull/5705) · @ignatnikitenko with OpenAI Codex · 2 January 2027 UTC

[NOAA and the US Navy](../../SOURCES.md#s5705o-sanctsound-oc03) warn that
instrument noise may limit high frequencies in the first week of November
2019 at OC03. A steady floor could hide changes in quieter sounds.
We tested whether that week reliably singled out days with unusually
little variation at 16–20 kHz. **Only 7 November passed, against five
days required.** Keep the archive warning. Measure the background in
each intended [detection window](../current/start-detection-guide.md)
before carrying a threshold between hours.

## What the four daily samples showed

For each date take the range of four ten-second background estimates.
Each entry below is a later day's range minus the first day's in dB.
A positive number means the first day varied less. In both weeks the
high band had to reach +3 and exceed the 4–8 kHz control.

| November UTC | +7 high | +7 control | +14 high | +14 control |
| --- | ---: | ---: | ---: | ---: |
| 2 | 2.682 | −5.114 | −0.508 | 0.189 |
| 3 | −1.155 | −1.542 | −0.547 | 1.466 |
| 4 | 3.592 | 9.922 | 9.328 | 14.810 |
| 5 | 14.713 | 11.719 | 0.998 | 0.337 |
| 6 | −1.709 | 0.756 | 6.141 | −1.348 |
| 7 | 5.874 | 4.596 | 5.249 | 4.916 |

On 4 November the lower band narrowed even more. On 5 November
the large difference against 12 November nearly disappeared against
19 November. Leaving one triple out gives 0–1 passes in five.
Using just the middle two levels gives 0/6, including 1.735 and
2.722 dB in the high band on 7 November.

All 72 files qualified across 18 dates on one mooring. The target
hours matched, but file starts on 2 November and the first two on
3 November were about five hours earlier than their later counterparts.
Even excluding both triples after inspection leaves 1/4. Changing
environmental sound could mask or mimic a steady floor. These 720
seconds cannot identify the noise source, establish full-day coverage
or distinguish whales from echoes. Possible OpenWhale excerpts count
as shared. No independent encounters or listener test. To isolate
instrument noise compare simultaneous calibrated reference recordings.

## Replay

[Plan](../../experiments/oc03-floor/plan.md) at `2742c2976f`, unchanged.
The [first command](../../experiments/oc03-floor/check.py) scores the
[derived levels](../../experiments/oc03-floor/levels.csv). The
[second](../../experiments/oc03-floor/recount.py) regroups by filename
date and finds the largest pairwise difference using decimal arithmetic.
Expect 1/6 and 0/6, then `range [7]` and `middle []`. The third checks
the archive selection, hashes and levels in memory (144 MiB of prefixes).
Use Python 3.13 and NumPy 2.2.4, plus curl and FLAC 1.5.0 on PATH for
the third command. The first extraction stopped before scoring because
the decoder was off PATH. No manual selection.

```sh
python3 -I experiments/oc03-floor/check.py
python3 -I experiments/oc03-floor/recount.py
python3 -I experiments/oc03-floor/check.py --verify
```
