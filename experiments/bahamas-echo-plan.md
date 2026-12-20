# T02 · Can the Bahamas tracks separate two click clocks?

@vezmenov · exploratory · 2026-12-20.
[Shared rhythm](../theories/current/shared-rhythm.md) after the
[seabed alternatives](../theories/current/bottom-pressure.md) and
[Pacific arrival](../theories/current/pacific-arrival.md) checks.
Use a different recording from the Monaco benchmark. A nearby caller's
pace might help predict a second source's next interval beyond its own
pace. Alternatively the same pulse or a delayed reflection may appear
to be a second source.

## Before measuring the sound

[ONCET demonstrations B2 and B3](https://glotin.univ-tln.fr/oncet/),
Glotin, Caudal and Giraudet, [Canadian Acoustics, dataset D1](https://glotin.univ-tln.fr/oncet/GLOTIN_etal_Whale_Cocktail_Party_Int_JOURN_CANADIAN_ACOUSTICS_spring2008.pdf).
First public H1 soundtrack checked under SHA-256
9598cb74325a2915beb7dcf2b405ed64343df2fd451b3cfdafbab963c4d0f66e.
I have inspected metadata, diagrams, support times, separations, step
changes and expected echo ranges. No waveform scores yet. No binaries
from the demos will be run. Use only text, sound and the methods paper.

The page says four whales and 25 minutes. There are five position
files with seconds spanning 10 to 1199. The soundtrack lasts about
1200 s like D1. File count cannot settle source count. Much of the
one-second movement is interpolated. The method uses long windows.
Use positions solely as retrospective attribution hypotheses. Never
treat their changes as observed responses or real-time cues. One
recording, no independent date split.

## Check for a measurable acoustic signature

1. Compare the separately posted short 48 kHz WAV to the full B2
   soundtrack by normalized waveform correlation at all offsets.
   Check the stereo channels for duplication and effective bandwidth.
   A strong match (absolute correlation ≥.5 on two disjoint 4 s
   patches at the same offset within 2 ms) tests sound provenance,
   not synchronization to B3. Keep the nominal B2 time origin.
2. On channel one whiten locally by using first differences. Propose
   peaks of 1 ms energy ≥12 times the local 10 s median, 20 ms
   suppression. Pair with a later peak within 15–750 ms. Require
   phase-inverted normalized waveform correlation ≥.55 over 4 ms,
   allowing ±2 ms around the later peak. Require the reflection
   no louder than the earlier pulse and ≥5% of its RMS amplitude.
   Use actual measured lag. One best echo per earlier peak, ties
   earlier. Do not equate any single match with direct-path proof.
3. At each full second of each track compute excess path via the
   surface image at 1500 m/s using the public relative H1 geometry.
   Test whether measured lags concentrate within ±10 ms more than
   after rotating the time-varying predicted lag through the same
   support (999 shifts ≥30 s from zero in either direction, seed
   2005). Count each earlier peak at most once per track. Require
   ≥30 hits in ≥5 distinct 10 s bins, ≥2 times the rotation mean
   and upper tail ≤.01 per track. Also test same-polarity returns,
   1480 and 1520 m/s, five-millisecond tolerance and ±10 s shifts.
   Control for chance waveform similarity by displacing the second
   snippet by 7 ms. Report all tracks. No tuning to a best offset.
4. Proceed only with two passing tracks. Demand unique assignment
   among all active tracks, no alternative echo qualifying a second
   track, no peak reused as a direct path and a reflection. Require
   at least 50 ms difference in expected delays between the two
   tracks and ≥250 m estimated separation. Ambiguity is an abstention.
   Strongest rival remains selection by the same recording and
   unknown paths, clocks, tracker smoothing and codecs.

## If separation passes

At the last of four B direct arrivals with each gap 0.3–1.5 s,
predict the next qualified B gap in that range. The target is a
next assigned arrival. Count missing or out-of-range returns separately.
Use the median of B's three gaps. Move one quarter toward the last
A gap (also 0.3–1.5 s) with the latest A pulse ≥2d/1450 + 0.1 s
before the last B pulse on H1, where d is estimated source separation
in meters. Require both A echoes complete before prediction and A no
more than 10 s old, all four B assignments retrospectively checked.
This guard approximates the worst travel difference. The result is
conditional on retrospective attribution, not an online decoder.
With multiple donors use the most recent, ties lower index. Compare
MAE, rotating the donor gap sequence within each pair. Require ≥30
predictions in ≥5 one-minute blocks, ≥5 ms saving overall and a
positive sign omitting each block, upper tail ≤.05 in 999 rotations.
A loss rejects the update. A failed gate leaves an evidence gap.
Verify cases from the source with a separate calculation. Reproduce
from clean inputs with python3 -I experiments/bahamas_echo.py and
an external data directory. No raw tracks or locations in the PR.

## Before the lag test · #185

The short WAV patches matched the soundtrack with correlations .670 and
.691 at offsets differing by 37 samples. The initial loader found 4,467
candidate peaks and 12,276 pairs. No echo or lag scores yet. Use a
1 ms grid for peak proposal, zero-based file time rounded to the
nearest chart second for the proposed direct path. Center direct
snippets on the selected millisecond. Use correlation maxima within
the stated return amplitude range. Use the same candidate pair times
for the displaced waveform control. For same polarity allow the same
amplitude limits. Apply rotations to expected delays only within each
track, retain all observed echo times. Report effects of one more
decimal of timing precision only if original event times are found.

## After scoring the attribution gate

At fca1f7e there were 231 best inverted matches across 4,467 earlier
peaks. The five track hit counts were 2, 0, 9, 0 and 6. No source
passed, so there is no interval forecast. Two manual comparisons
suggested the later wave near sample 44525690 and another near
45855200 were each used by two tracks. Keep the failed gate unchanged.

- For each primary hit map the fitted return back to its original
  energy maximum within ±2 ms. Count shared maxima, across-track
  reuses and any maximum also used as a direct candidate. At the two
  apparent collisions, compare the difference of adjacent spacings
  and the entire 4 ms snippets. Check each ten-second omission.
- As a positive control for detection and timing, add artificial
  inverted returns at half amplitude using the strongest existing
  peak by differenced 1 ms energy within each two-second block of
  track 3 (first second only). Give each a copy of the preceding
  and following 2 ms at the nominal excess delay, rounded to one
  sample. Work in memory on the differenced signal. Count recovered
  planted pulses within 1 ms allowing no shift of the original peak.
  Repeat the gate without changing any settings. Exact copies are
  optimistic. This does not estimate wild detection probability.
