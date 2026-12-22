# T02 · Can timing alone hide a return on one microphone?

@vezmenov · [PR #470](https://github.com/DenisSergeevitch/whales2human/pull/470)
· [Shared rhythm](shared-rhythm.md) · [Plan](../../experiments/monterey-overlap-plan.md)
· [Replay](../../experiments/README.md#monterey-overlap)

**Inconclusive.** When two pulse trains were due together, the detector
missed 7.24% of known return times in the later recordings. With the
second train due 100 ms later it missed 4.62%. The difference of
2.62 percentage points falls short of ten. Both the smaller excess
and individual losses are possible without a change in behavior.
The two recordings in each mixture were made in different months.

## Why make artificial pairs?

A missed return in [#321](https://github.com/DenisSergeevitch/whales2human/pull/321)
might reflect a change in how a whale clicks or a change in what a
receiver can pick up. Even repeated pulse shapes on one channel
([#468](https://github.com/DenisSergeevitch/whales2human/pull/468))
leave this problem open. Mixing fixes the actual return on one original
while varying when the other train is due. There is no possible
response to the added sound. A and B here name recordings. Either may
already contain several animals, echoes or unrelated transients.

I used [Oestreich et al. 2024](../../SOURCES.md#s470o-monterey-catalogue)
to find candidate minutes in the
[MBARI Pacific Sound archive](../../SOURCES.md#s470m-monterey-recordings).
From August 2015 through December 2022 take 30 seconds starting the
minute after the highest count in each month. Seven first choices
crossed a file boundary. Use the runner-up there. The catalogue
selection favors regular runs and can use future information. It
provides no labels for the forecast. This sample cannot estimate
how often natural pauses or particular species occur.

## Hold B fixed

The first 14 early excerpts informed detector choice. The
[plan](../../experiments/monterey-overlap-plan.md#before-mixing)
records both screens. I froze the 1.4–4 kHz detector and scoring
before mixing. The ten-point requirement survived the early result.
Pair consecutive months without replacement in each period, in
both directions. December 2018 has no partner.

At B's third mark plus 40 ms, project the next mark from the mean
of B's two preceding gaps. Use the same rule for A. Set the two
**predicted** times equal or move A 100 ms later. A's longer period
must let us observe both histories in time. Reject intervening marks
through B3 + 20 ms in the aligned placement. The local peak decision
looks ahead at most 15.125 ms, within the remaining 20 ms. Equalize
the median peak amplitudes of the two histories. Keep both original
rhythms unchanged.

Take the first B peak within 20% of its projected interval on the
original and require it to clear the floor fixed at B3. Without this
target there is no recovery test. In the summed signal count **any**
peak above that floor that wins within a 15 ms radius and lies within
5 ms of the target. An A peak can fill in for B. Ordinary error in
both projections can also separate pulses predicted to coincide.

| Step | 2015–18 | 2019–22 |
| --- | ---: | ---: |
| Excerpts paired / available | 40 / 41 | 48 / 48 |
| Peaks / qualifying triples | 767 / 500 | 1,020 / 695 |
| Combinations dropped for period order | 4,084 | 6,288 |
| Then for an intervening peak | 354 | 1,150 |
| No original target / too weak at the issue floor | 236 / 37 | 270 / 17 |
| Scored combinations / distinct B targets | 2,395 / 249 | 2,653 / 302 |
| Month pairs with scores / available | 10 / 20 | 13 / 24 |
| Miss rate aligned / later | 8.784% / 3.343% | 7.235% / 4.619% |
| Difference in points | +5.441 | +2.616 |
| One-sided sign flips at least as large | 17 / 1,024 | 488 / 8,192 |

Average over combinations for each B month and sample, then over
targets in a month pair, then over contributing pairs equally. The
sign flip assumes exchangeable signs across those pairs. Seasons
and the receiver can be shared. Dropping any one later pair gives
+1.79 to +3.48 points. Support exceeds 50 targets in six pairs,
but the sign tail of .0596 also misses the .05 cutoff.

| First month of later pair | Targets | Aligned minus later, points |
| --- | ---: | ---: |
| 2019-01 | 9 | +0.00 |
| 2019-03 | 31 | +0.27 |
| 2019-05 | 12 | +4.17 |
| 2020-03 | 46 | +1.53 |
| 2020-05 | 43 | +4.74 |
| 2020-11 | 19 | +3.51 |
| 2021-03 | 19 | +3.01 |
| 2021-11 | 5 | +12.20 |
| 2022-01 | 21 | -7.78 |
| 2022-03 | 3 | +12.50 |
| 2022-05 | 52 | -4.51 |
| 2022-07 | 7 | +0.00 |
| 2022-09 | 35 | +4.36 |

## How the explanation breaks

Nine later pairs show more misses, two show fewer and two tie. The
two largest increases rest on just three and five targets. Counting
each combination once without weighting, 2,341 hit both times,
205 missed only when aligned, 84 only with A later and 23 both times.
These are repeated uses of 302 targets.

For example, B is February 2019 and A is January. Times below are
64 kHz sample indices. At B3 94630 with A3 309424, target 121022
has no aligned peak within 10 ms but a control peak nine samples
away. At B3 121022 with A3 721231 the reverse happens. Target
148087 has an aligned peak one sample away and no control peak
within 10 ms.

- An actual A peak lies within 15 ms of the target in 11.04% of
  aligned mixtures versus 3.32% of controls, with the same weighting.
  Most projected overlaps therefore have no such close peak.
- Move A 100 ms earlier versus 100 ms later and the difference
  reverses to −1.99 points. Halving A's amplitude leaves +0.57
  points for alignment. The early half-amplitude difference was −0.03.
- Changing the recovery tolerance to 2 or 10 ms gives +3.70 or
  +0.82 points. No version establishes the planned ten points.

OpenAI Codex designed and ran the comparison. A
[second implementation](../../experiments/monterey_check.py) decoded
the packed samples separately, enumerated histories, used a different
peak finder and checked all five distances on every scored combination
and all 560 abstentions. It reproduced both differences and tails.
A fresh environment reproduced the four logs byte for byte with 87
cached excerpts and two fresh downloads, all hash checked.

The control leaves a smaller detection effect plausible. It cannot
assign any natural silence to masking. To distinguish an actual pause,
check the same expected return on a second receiver with independently
identified direct arrivals and uninterrupted coverage.
