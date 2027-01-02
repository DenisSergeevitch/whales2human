# When should two peaks count as one click?

T-3921 · @Serouce · [#3921](https://github.com/DenisSergeevitch/whales2human/pull/3921) ·
27 December 2026 · [Slow-click guide](slow-click-summary.md)

**Counting nearby peaks once can reverse a local rise. The pooled
one-minute result survives the planned grouping rule.** These are
two different questions. In [T-2038](../../discoveries/slow-click-listeners.md)
a five-second bin is active at two peaks, even if they arrive almost
together. The programme also uses peaks across the whole recording
to decide which directions to score.

On the same [AEON files](../../SOURCES.md#s-aeonl-aeon-slow-clicks),
the [strict replay](../../experiments/nearby-peaks/README.md) changed
by −1.08 percentage points after the start of a slow bout. Counting
arrivals under 25 ms and 8° apart together, keeping the first within
6 dB of the loudest, gives −1.22 [−2.91, +0.21] after choosing the
directions again. That stays inside the original four-point margin.
The prediction of a strict local reversal under this particular
rule failed.

A [post hoc check](../../experiments/nearby-peaks/certificate.md)
let every linked group retain any nonempty subset of peaks and
repeated the direction search. All 95% interval endpoints lie
between −3.654 and +1.074 points, conditional on these recorded
rows and directions. Shifting the grid to the printed beginning
also preserves the pooled decision. On that grid the primary merge
reverses five cases that keep their exact centre.

## One direction, two outcomes

Take 12 August 2024 at 13:01:24 UTC, direction −179°. The printed
start is 160.95 s. The two minutes meet at 160 s on the original
grid. One bin was active before. Only two were active after.

| Seconds in the file | Gaps between peaks | Peaks left by the primary rule | Peaks left keeping the loudest |
| --- | --- | ---: | ---: |
| 160 to 165 | 13.5 and 18.25 ms | 2 | 1 |
| 215 to 220 | 19.75 ms | 1 | 1 |

The first three peaks span 31.75 ms. Keeping the first leaves the
third outside its reach. Keeping the louder middle peak gives it
another turn and it absorbs the third. The original rise from one
active bin to two becomes a tie under the primary rule and a fall to
zero under the loudest rule. The same centre still qualifies. The
[three removed peaks](../../experiments/nearby-peaks/result.txt)
are the fewest possible here in the linked-group model.

## What if one click produces just one extra arrival?

Give each deleted peak a **different** surviving partner. Now the
three August peaks cannot collapse to one. Even allowing any
direction and all peaks from the recording, reversing the rise
requires a gap of at least 1,838.75 ms. One straight surface
return at the assumed depth can add at most 338.56 ms including
timing error. The [other original reversal](../../experiments/nearby-peaks/surface.md)
also needs more time than the model permits. Pairing by time alone
under 25 ms allows one different reversal, but it needs a pair of
directions more than 120° apart.

When bins start at the printed begin, two other changes of sign
fit a stationary source and its surface image within the assumed
errors. On [synthetic pulses](../../experiments/nearby-peaks/picker-plan.md)
the detector never reproduced the observed gaps at either fitted
constant delay. Allowing the true gap to vary recovered both targets
in every control block. The actual propagation paths remain unknown.

## What remains open

The [six-file waveform comparison](../../experiments/nearby-peaks/sound.txt)
failed to show consistently greater similarity between nearby peaks
than between ordinary neighbouring clicks. It cannot establish which
pairs came from one emission. Even the caller and listener are
recorded directions. A second source and a reflected path both remain
possible.

A decisive next test needs new encounters with independent emission
times and synchronized array recordings. Label one versus two known
emissions before examining the activity score, retain uncertain pairs
separately and compare grouping against counting both. Report lost
true second clicks alongside false doubles by date. Freeze a direction
using information available before the bout, then compare it with the
whole-file choice on the same windows. That would separate mistakes in
counting from mistakes in choosing a listener.

[Plan and correction](../../experiments/nearby-peaks/plan.md) ·
[Results, methods and credits](../../experiments/nearby-peaks/README.md).
University of New Hampshire and JASCO Applied Sciences (2025),
[AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12),
NOAA NCEI. This reuses [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings)
and S-AEONL. No independent replication.
