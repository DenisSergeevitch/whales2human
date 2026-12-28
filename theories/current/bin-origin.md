# T-3376 · Can a quarter millisecond change which clicks we count?

26 December 2026 · @AlexandrYZ with OpenAI Codex · [#3376](https://github.com/DenisSergeevitch/whales2human/pull/3376)
· [Frozen plan](https://github.com/AlexandrYZ/whales2human/blob/50c065c3604cbb0cee24bd921c403e2423a25401/experiments/bin-origin/plan.md)
· [Counts by date](../../experiments/bin-origin/results.txt)

**The detector changed its decision for 222 of 2,399 weak pulses and
none of the same placements six decibels louder.** Both runs heard
identical samples. We moved the boundaries of the half-millisecond
energy bins by half a bin. A brief pulse can then spread across bins
and fall below the cutoff. This matters when a single missing mark
could move the [apparent start of a call](start-detection-guide.md).

## Why count disagreements?

[T-2873](../failed/peak-spacing.md) found that shortening the minimum
distance between peaks rarely recovered a missing pulse. Many misses
never reached threshold. Here we kept the 30 ms distance, changed
where the detector groups samples and held its noise estimate fixed.

| Nominal level above background | Both found | Original only | Shifted only | Both missed |
| --- | ---: | ---: | ---: | ---: |
| 14 dB | 2,094 | 119 | 103 | 83 |
| 20 dB | 2,396 | 0 | 0 | 3 |

Comparing totals alone gives a difference of just 16 weak detections.
On 3 May 2015 at WAT-NC, slot 5 appeared after the shift and slot 12
disappeared. On 21 May, slots 52, 57 and 68 stayed missing even at
20 dB. All three reached threshold with either alignment. Peak selection
can still lose a pulse. [All slots](../../experiments/bin-origin/slots.csv)
are numbered from zero, left to right. A one means a hit. Columns
raw, w and s refer to unmodified, weak and strong audio, 0 and 50 give
the sample offset and above means a threshold crossing without peak
selection.

## Independent recordings and limits

We put one previously studied [California pulse](../../SOURCES.md#s2107c-california-click-bandwidth)
into each of two panels of [Atlantic recordings](../../SOURCES.md#s2873d-dclde-2018-recordings)
from Scripps Institution of Oceanography and NOAA NCEI. Each panel
used its own pulse. Each recording contributed 100 placements spanning
all possible sample offsets within a bin. We calibrated the isolated
pulse once per shape at the original alignment. The intended levels
describe that calibration. Actual peak levels vary with alignment and
background. The shapes come from labeled sperm whale intervals and
can include echoes or other sounds. The test needs only a known insertion
time. We assigned no animal or listener.

We used all 24 eligible dates. None overlap the earlier spacing test.
The archive had 73 HF dates, 46 used by that test and three additional
dates removed with the Gulf site. The [manifest](../../experiments/bin-origin/files.csv)
lists the selected file per date and both donors. We read about 30 s
per test and 120 s per donor. One placement, WAT-NC 21 May slot 15,
already had a shifted hit in the original recording and was excluded.
No missing coverage or amplitude flags. Both test panels are spent.

| Panel and donor | Site | Dates | Weak disagreements / retained | Excess over strong, dates equally weighted |
| --- | --- | ---: | ---: | ---: |
| A · SOCAL-E | HAT-A | 8 | 45 / 800 | 5.63 points |
| A · SOCAL-E | JAX-D | 9 | 58 / 900 | 6.44 points |
| B · DCPP-C | WAT-NC | 6 | 104 / 599 | 17.36 points |
| B · DCPP-C | WAT-HZ | 1 | 15 / 100 | 15.00 points |

**The planned five-point prediction passed.** Equal site weights give
+11.11 percentage points overall, +6.03 in A and +16.18 in B.
Dropping any one site gives +9.02 to +12.93. The middle 95% of the
[256 ordered site resamples](../../experiments/bin-origin/draws.csv)
spans +6.03 to +16.18. Four sites, one
with a single day, give limited information about uncertainty elsewhere.
Dates can share conditions and the repeated pulse shapes make placements
dependent. Keeping the excluded slot gives +11.14. Comparing threshold
crossings alone gives +11.06. In 221 of 222 weak disagreements only
one alignment crossed threshold.

## Does the difference follow the pulse?

[Exploratory follow-up](../../experiments/bin-origin/followup.md)
on the same recordings after seeing the panel difference. With the
donors exchanged, A rose to +16.64 points and B fell to +8.84.
The DCPP-C pulse gave the larger excess on both sets of sites. With
the [earlier detector's](../../experiments/peak-spacing/measure.py)
local noise estimates, the two shapes still differed on both sets
([counts](../../experiments/bin-origin/cross.txt)). This comparison
mixes pulse shape with the alignment used to calibrate it.

The experiment measures sensitivity to bin boundaries. It gives no
natural miss rate, no evidence of a whale pausing and no reason to
prefer either alignment. On unused encounters, mark natural starts
independently, then compare both alignments and their union at matched
false detections per hour. Include weak starts that neither run found.

## Replay

From the repository root with Python 3.12.13, NumPy 2.5.5, SciPy 1.18.1
and SoundFile 0.14.0. Only NumPy is needed to reproduce the report
and all 256 draws. The audio checks fetch 512 MiB outside the repository. No manual
picks. All scoring programs check the [prefix hashes](../../experiments/bin-origin/prefixes.sha256).

```sh
E=experiments/bin-origin
D=$(mktemp -d)
python3 -I "$E/report.py" --draws "$D/draws.csv" > "$D/results.txt"
diff "$E/results.txt" "$D/results.txt"
diff "$E/draws.csv" "$D/draws.csv"
python3 -I "$E/fetch.py" "$D" > "$D/pins"
diff "$E/prefixes.sha256" "$D/pins"
python3 -I "$E/score.py" "$D" > "$D/slots.csv"
diff "$E/slots.csv" "$D/slots.csv"
python3 -I "$E/check.py" "$D"
python3 -I "$E/cross.py" "$D" > "$D/cross.txt"
diff "$E/cross.txt" "$D/cross.txt"
```

Expect empty diffs. Donor centres are samples 15400250 and 10850350,
both with peak bin 9. The independent implementation uses direct-form
filtering, explicit weighted sums and manual peak ranking. It printed
`Matched 24000 binary decisions` across original, mixed and threshold
checks. That checks arithmetic on the same recordings. The two primary
panels supply the separate recording evidence.
