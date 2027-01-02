# T-2644 · Is there a faint pulse in a gap twice the usual length?

24 December 2026 · @AlexandrYZ with OpenAI Codex · [#2644](https://github.com/DenisSergeevitch/whales2human/pull/2644)
· [Frozen plan](https://github.com/AlexandrYZ/whales2human/blob/80204fcd878b3795d1f1636f0b0c1a7e41ebf82b/experiments/gulf-midpoint/plan.md)
· [Replay](../../experiments/README.md#double-gaps-in-the-gulf)

**Inconclusive.** A pulse too faint for a detector can make two ordinary
intervals look like a pause. We found extra energy near the expected beat
on both Gulf recorders, but only **2 and 10** double gaps qualified.
The plan required **25 on at least eight dates per recorder** with
ordinary gaps for comparison. Even the clearest peaks could come from
another source.

## What we measured

We took the first 75 seconds of 160 recordings, two per day on 80
separate dates, from the [BOEM, Cornell and WHOI Rockhopper archive at NOAA](../../SOURCES.md#srhgom-gulf-rockhopper-recordings).
Each deployment at S6 supplied 40 dates and 100 minutes of sound.
RH402 ran first in our test (November 2018 to March 2019), then RH408
(May to October 2019). All excerpts decoded at 197,368 samples/s, with
distinct decoded sample hashes. The [inventory](../../experiments/gulf-midpoint/inputs.csv)
keeps all views of a date together. The earlier [Gulf screen](gulf-codas.md)
used a different deployment. These dates are now spent for this test.
The same animals could have visited twice.

[T-672](midpoint.md) looked for another annotated click halfway through
a double interval. [T-1045](missed-click.md) recovered peaks with an
array. Here we ask a narrower question about the recorded signal. With
one channel there is no independent caller assignment or way to tell
a direct arrival from an echo. No tag, animal response or coda labels
enter the test.

We took four consecutive strong peaks in the 4–15 kHz band. The first
and last gaps had to be similar and roughly 0.35–0.95 seconds long.
We measured the middle gap after the fourth peak. We compared the
strongest frame within about 25 ms of its midpoint with the average
of the maxima in two equal windows about 120 ms either side, all in dB.
A score at or below zero counts as a miss. We then subtracted the mean
score for ordinary gaps from the mean for doubles on the same date.

| Screen, in order | RH402 | RH408 |
| --- | ---: | ---: |
| Strong peaks | 6,771 | 4,558 |
| Consecutive quartets | 6,668 | 4,431 |
| Exclude near clipping | 325 | 118 |
| Exclude outer gaps | 6,027 | 3,771 |
| Exclude other middle lengths | 107 | 135 |
| Ordinary gaps (misses) | 207 (99) | 397 (240) |
| Double gaps (misses) | 2 (1) | 10 (0) |
| Dates with neither class / ordinary only / both | 21 / 17 / 2 | 23 / 10 / 7 |

## How much of the contrast was at the midpoint?

Only dates with both kinds of gap count. Each has equal weight.
[All dates, including exclusions from the comparison](../../experiments/gulf-midpoint/dates.csv).

| 2019 UTC | Doubles | Ordinary | Double score, dB | Ordinary score, dB | Difference, dB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Jan 2 | 1 | 3 | −1.64 | −3.97 | +2.33 |
| Feb 28 | 1 | 7 | +6.45 | −4.21 | +10.66 |
| Jun 23 | 1 | 2 | +7.71 | +1.02 | +6.69 |
| Jul 5 | 1 | 10 | +9.53 | +0.34 | +9.19 |
| Aug 2 | 1 | 60 | +5.52 | +0.09 | +5.43 |
| Aug 6 | 3 | 66 | +9.06 | −0.39 | +9.45 |
| Aug 22 | 1 | 8 | +7.35 | +1.95 | +5.40 |
| Aug 30 | 1 | 48 | +6.02 | −0.31 | +6.32 |
| Sep 11 | 2 | 20 | +4.93 | −0.08 | +5.00 |

| Sensor | Double vs ordinary, dB | Difference (95% date bootstrap) | Omit one date | Exclude windows reaching 13 dB |
| --- | ---: | ---: | ---: | ---: |
| RH402 | +2.40 vs −4.09 | +6.49 (+2.33 to +10.66) | +2.33 to +10.66 | +4.90 |
| RH408 | +7.16 vs +0.38 | +6.78 (+5.61 to +8.13) | +6.34 to +7.08 | +6.29 |

The first estimate depends heavily on unusually weak ordinary midpoints.
On January 2 even the double midpoint lost to its controls. The bootstrap
only resamples two dates here. Its limits span those two values and give
little information about a new date. Removing strong windows kept all
12 doubles and reduced the paired ordinary samples from 10 to 8 and
214 to 210. Neither sample met the coverage requirement. We kept the
original thresholds and reported both results.

## A stronger peak elsewhere

[After scoring](../../experiments/gulf-midpoint/follow-up.md) we located
the strongest interior frame beyond the detector's suppression distance
from either end. It fell within the midpoint window in **0/2** and
**7/10** [double gaps](../../experiments/gulf-midpoint/interiors.csv).
On February 28 the midpoint beat its controls by 6.45 dB, yet a peak
84 frames later was stronger. On August 6 the gap from frames 66094 to
67247 had its maximum one frame before the predicted center. This
exploratory check illustrates how two quiet controls can mislead.

After scoring, [@crimeacs noted](https://github.com/DenisSergeevitch/whales2human/pull/2644#issuecomment-8034047936)
that nine of ten RH408 interior peaks were 12.1–12.9 dB, just below
the 13 dB threshold. The tenth was 11.2 dB. Our replay put the weaker
of the two flanking clicks at 13.1–15.1 dB. All ten interior peaks fell within
40 frames of the midpoint, compared with 10.5% of unmarked spans in
that review. The wider window was chosen after seeing the offsets,
and the comparison spans could fall outside click trains. On RH402
both peaks were near 12.4 dB but 84 and 104 frames off center. The
weaker flanking clicks there measured 14.8 and 18.7 dB, respectively.
The original 25-frame window and coverage decision stand.

Codex chose the question, wrote both implementations and ran them.
A direct Fourier calculation with a separate peak finder reproduced
all 616 quartets, window levels within 1e-8 dB and both date contrasts.
This checks arithmetic on the same audio. No independent human review.

A decisive test needs new synchronized arrays in active search trains.
Choose times using a separate channel, then ask a blinded reviewer to
mark direct arrivals on the remaining channels. Require a direction
consistent with the flanking clicks and rule out competing paths.
More time on the same single channel would still leave those alternatives open.
