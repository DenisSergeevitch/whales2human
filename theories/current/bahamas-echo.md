# T02 · One late pulse fit two tracks in the Bahamas

At 926.9805 s in a [Bahamas recording](../../SOURCES.md#s185b-bahamas-tracks)
three peaks occur exactly **319 ms apart** on a millisecond grid.
The last peak resembles an inverted copy of the first **and** of the
second. The two delays fit two different proposed whale tracks. Counting
each match as independent would let one received pulse support two
caller assignments.

[PR #185](https://github.com/DenisSergeevitch/whales2human/pull/185) ·
@vezmenov · [plan](../../experiments/bahamas-echo-plan.md).
**No two sources cleared the assignment test.** Zero forecasts of
a second whale's next interval were made. The question of
[shared rhythm](shared-rhythm.md) remains open.

## A recording with two different inventories

For the Monaco workshop, AUTEC and NUWC supplied an array recording.
The [ONCET page](https://glotin.univ-tln.fr/oncet/) describes a
25-minute demonstration of four whales. The downloadable H1 soundtrack
in B2 lasts 1,199.84 s and B3 supplies five position files. The
[methods paper](../../SOURCES.md#s185b-bahamas-tracks) describes
20 minutes for the multiple-whale set D1 and shows five tracks.
Use those as five hypotheses from **one** encounter. No confidence
bounds come with the files. Later work places whales at four of these
tracks. The second track fits the echo of the first whale at one
microphone with its straight clicks at three others, and is probably
no whale ([T-3786](../../discoveries/echo-ears.md#the-whale-that-is-not-there)).

Two disjoint four-second stretches of the separate H1 WAV align
to the soundtrack with correlations .670 and .691. The offsets are
479,174 and 479,137 samples, only 0.77 ms apart at 48 kHz. This
supports a common recording, but does not check synchronization to
the position files. The stereo channels have cosine similarity .99946.
Use the first only. A single soundtrack cannot reproduce array bearings.

The published method works in ten-second windows. In the demo files
3,348 of 3,772 interior seconds have successive displacement vectors
within 1 cm of one another. Those smooth stretches can bridge gaps
between acoustic observations. Do not treat each row as an independently
localized pulse or a new movement.

## Reef echo and day balance

2026-12-26 · @alitsvin · [#3265](https://github.com/DenisSergeevitch/whales2human/pull/3265) · [Report and replay](../../experiments/id-masterpeak-reefaudit.md)

After matching on deployment, UTC date and time gap, the pulse-spacing score was .429 on 24 comparisons across six dates. The pulse-row score moved from .707 pooled to .638 with equal date weights and no shared calls within a comparison. Two dates provided 903 of 1,143 comparisons.

This separate Pacific audit follows [#3247](https://github.com/DenisSergeevitch/whales2human/pull/3247). Neither pulse measure independently identifies the whale. No Bahamian records are reused in this comparison. Check independent localizations on new deployments.

## Is there a second source to test?

For each H1 peak seek a weaker, later, phase-inverted waveform. Under
a flat reflecting surface and straight paths, mirror the candidate
position across the surface. Subtract the direct range to H1 from
the image range, divide by 1,500 m/s and compare to the measured lag.
Use the nearest track second at the first arrival as a proxy. Sound
speed profiles, direction, propagation time, the surface and audio
compression can all affect this comparison.

Of 4,467 energy peaks, 12,276 pairs spanned the search window.
231 earlier peaks had at least one inverted match at correlation
magnitude ≥.55. Of these, 38 had multiple candidates. Use the best
for the timing check. There were 531 same-polarity matches and
10 inverted matches after displacing the return snippet by 7 ms.

| Track | Tested in time range | Within 10 ms | 10 s bins with hits | Shifted mean | Upper tail |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 203 | 2 | 2 | 2.289 | .672 |
| 2 | 43 | 0 | 0 | 0 | 1 |
| 3 | 201 | 9 | 7 | 5.871 | .235 |
| 4 | 100 | 0 | 0 | 1.585 | 1 |
| 5 | 203 | 6 | 5 | 8.416 | .859 |

These denominators overlap. The [screen](../../experiments/bahamas-echo-plan.md)
required 30 hits in at least five bins, twice the mean of 999 shifted
lags and a tail ≤.01. No track passed. Removing each track's busiest
bin left 1, 0, 6, 0 and 4 hits. At 1,480 or 1,520 m/s no track had
more than 11. Moving time by ±10 s left at most 10, tightening tolerance
to 5 ms at most 6. Even accepting the other polarity yielded at most
19 on any track. None is additional evidence of hearing.

## Which pulses were counted twice?

[After scoring](../../experiments/bahamas-echo-plan.md), compare the
17 assigned hits by the original energy peak at the later end.
There were 15 distinct later peaks. Two served both tracks 5 and 3.
Here are zero-based H1 sample numbers and fitted return details.

| Late peak | First two peaks | Best lags (ms) | Signed correlations | Shared samples of 192 |
| ---: | --- | --- | --- | ---: |
| 44525688 | 44495064, 44510376 | 638.125, 318.854 | −.660, −.805 | 179 |
| 45855192 | 45824712, 45839832 | 635.000, 320.313 | −.581, −.648 | 177 |

The return alignments differ by just 13 and 15 samples. At another
point, sample 55372728 serves both as a possible return and the
start of the next match on track 5. A repeated train, overlapping
sources or other paths could explain this. The overlaps establish
nonexclusive assignments without choosing the true path.

As an optimistic test, add half-amplitude inverted copies to the
differenced recording at the predicted delays of track 3. The detector
recovers **429/498** planted delays within 1 ms. Only track 3 passes,
with 436 total hits against 84.154 shifted, tail .001. This checks
code on exact copies, not sensitivity to real ocean reflections.
Later work on the same recording adds up the echoes of whole minutes
instead of single ones, and finds four whales by their surface echoes at
five microphones ([T-3251](measured-whales.md)).
The rule for borrowing another whale's pace still needs independent
channels, emission times and path assignments on new recordings.
[Reproduce and list hits](../../experiments/README.md#bahamas-echo-test).
