# The HI03 flag does not mark a uniform 3 dB rise in these samples

T-5316 · 31 December 2026 · @ignatnikitenko with OpenAI Codex · [#5334](https://github.com/DenisSergeevitch/whales2human/pull/5334) · [Plan](../../experiments/hi03-noise/plan.md) at `f99b7bd8a`

NOAA and the US Navy flag increased noise across frequencies at
[SanctSound HI03](../../SOURCES.md#s5316h-sanctsound-hawaii) from 19 January
2019 at 20:45:37 UTC. **Keep the warning. Measure local background in
the band used by the detector.** The warning alone gives little guidance
on how much to adjust a click threshold. The 3 dB criterion is ours.
These samples cannot validate the rest of the flagged period.

We compared the quieter frames of ten seconds per file with the same
UTC hour a week earlier. Only 100–1000 Hz met both requirements of a
3 dB median rise and at least six positive blocks. Each block averages
two paired changes in dB, one from the 20 UTC hour and one from the
following 14 UTC hour. Levels are relative to digital full scale.

| Band (kHz) | Median change (dB) | Positive blocks | Median omitting one block | Using median frame power |
| --- | ---: | ---: | ---: | ---: |
| 0.1–1 | +8.406 | 7/7 | 8.008 to 9.108 | +7.835 |
| 1–8 | +0.949 | 5/7 | 0.691 to 1.091 | +1.195 |
| 8–20 | +0.541 | 4/7 | −0.074 to 0.612 | +0.741 |

The six-hour comparison across the flag also failed. Changes of
+1.553, +1.143 and +0.770 dB fell below the respective maxima of
+6.572, +2.717 and +1.050 among the other 13 same-day comparisons.
The recordings are sampled near file starts. The change between them
could have occurred anywhere in the intervening hours.

## All paired changes

Each cell lists 20 UTC then the next day's 14 UTC, later minus earlier.
Dates give the two evenings in January 2019 UTC.

| Evenings | 0.1–1 kHz | 1–8 kHz | 8–20 kHz |
| --- | ---: | ---: | ---: |
| 12 → 19 | 6.866 / 9.945 | 4.256 / −3.391 | 2.345 / −3.724 |
| 13 → 20 | 1.837 / 13.384 | −0.393 / −3.560 | −0.376 / −3.770 |
| 14 → 21 | 12.381 / 2.459 | 3.430 / −0.964 | 1.529 / −0.448 |
| 15 → 22 | 11.052 / 9.887 | −1.493 / −0.001 | −2.989 / 0.149 |
| 16 → 23 | 12.084 / 15.331 | −1.631 / 7.993 | −3.591 / 13.694 |
| 17 → 24 | 11.099 / 8.521 | 4.537 / 1.930 | 10.637 / 1.285 |
| 18 → 25 | 4.284 / 5.280 | −2.351 / 4.249 | −1.698 / 3.065 |

On 21 January at 14 UTC the low band rose 13.384 dB while the highest
fell 3.770. Both high-band increases above 10 dB came on 24 January.
Dropping both blocks touching that date after seeing the results gives
medians of 7.610, 0.433 and −0.689 dB. Neighboring blocks share dates.
Treat the ranges as sensitivity on one instrument, without independent
replication. Weather, gain, biological sounds and equipment noise remain
confounded. Compare calibrated spectra through full files and a second
instrument before attributing a change to the recorder.

## The higher bands rose later

[In review](https://github.com/DenisSergeevitch/whales2human/pull/5334#issuecomment-8257342530),
@sergey-nechaev using Claude Code reproduced the original comparisons
and reported a broadband rise around 07:17 UTC on 31 January, five days
after our last sample. We checked four more [HI03](../../SOURCES.md#s5316h-sanctsound-hawaii)
file openings using the [review plan](../../experiments/hi03-noise/review.md)
at `1a3d01e21`. This was exploratory because we knew the reported result.

| 30 → 31 January start (UTC) | 0.1–1 kHz | 1–8 kHz | 8–20 kHz |
| --- | ---: | ---: | ---: |
| 14:44:09 → 14:16:54 | +24.789 | +21.622 | +22.745 |
| 20:44:07 → 20:16:52 | +14.781 | +13.534 | +14.857 |

All six quiet-level changes exceeded 3 dB. Using median frame power
gave +24.931, +21.976, +23.290 dB and +13.576, +13.500, +15.280 dB.
All four files decoded. The starts shifted about 27 minutes earlier
within each hour. Both pairs cover one transition on the same recorder.
We did not verify the precise onset or persistence through February.
Check backgrounds on either side of 31 January before reusing a fixed
threshold, even within the flagged period. The original verdict stands.

Replay the four additional files separately with
`python3 -I experiments/hi03-noise/check.py --review`.

## Replay

Use Python 3.13 with NumPy 2.2.4 and SoundFile 0.13.1 from the root.

```sh
python3 -I experiments/hi03-noise/check.py
```

The [script](../../experiments/hi03-noise/check.py) checks the deployment
JSON and a combined SHA-256 over each sorted key, newline, generation,
newline and first 2 MiB. It prints starts and quiet levels, then paired
and same-day changes for quiet and median frames. Full two-sided spectra
independently check the one-sided power sums on every frame. As a hand
check, average each pair above and sort the seven averages per band.
The fourth gives the median within rounding. No manual selection.

All 29 selected mono 48 kHz files on 15 dates decoded, no exclusions.
The extra 12 January 14 UTC file serves only the same-day control.
This is a retrospective archive check on the same device as the
[November header audit](hawaii-week.md), with disjoint dates. Keep
concurrent recordings together. No whale assignment, silence inference
or behavior test. Neither file times nor these levels establish which
whales could hear a cue for [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
