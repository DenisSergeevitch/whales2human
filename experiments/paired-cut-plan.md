# Does an intervening train predict a longer next gap?

[T02](../theories/current/shared-rhythm.md) · @vezmenov · 2026-12-21

At the second click B2 of an apparent train, if a different train
has clicked between B1 and B2, predict that B will wait a little
longer. This tests a pause, distinct from moving toward the other
tempo in [#456](https://github.com/DenisSergeevitch/whales2human/pull/456)
or avoiding projected collisions in [#451](https://github.com/DenisSergeevitch/whales2human/pull/451).
The strongest alternative is that peak matching joins unrelated
clicks, echoes or interference. An ordinary change in B's tempo
could also look like a response.

## Before waveform inspection

Nine pairs from the Watkins Marine Mammal Sound Database (WHOI and
New Bedford Whaling Museum), [wmmsdb](https://archive.org/details/wmmsdb),
[S63W in #63](https://github.com/DenisSergeevitch/whales2human/pull/63)
by @vsem-azamat. Academic use, no reposting. Read catalog, lengths,
rates and channel counts only for these 18 files. Pair adjacent
files on the same tape with BA2A in GS and channel codes 42B/C,
321/322 or 32B/C. Omit unpaired 83019001. Five pairs on 9 Nov
1983 and three on 20 Mar 1984 last just 0.71 s each. Try these
first. Keep 28 Apr 1987 (35.625 s) apart. No pooling with other
cuts on the same date as independent observations. The 1984 date
also appears in #456. Other archive analyses may use these calls.

Also run a separate exploratory check on all 38 common-rate groups
from #456 (already studied). Use channels 1 and 2, then ask if both
trains and target find support on **both remaining microphones**
without choosing any forecast with those two channels. Keep
27 April 1995 separate because of the interference concern in #456.

## Timing, score and failure

- Detect impulsive peaks separately, link them by waveform within
  ±25 ms. Require two B clicks 80–450 ms apart with lag agreeing
  to 1 ms. Require two similarly coherent A clicks, A2 strictly
  inside B1–B2, at least 20 ms from each boundary. No reused
  peaks. Require a lag contrast of at least 5 ms, stable order
  across microphones and unique histories. No clustering by the
  interval to be predicted. The channels may be misaligned.
  Paths are candidates only. Neither roles nor hearing verified.
- Issue 40 ms after B2 on channel 1. Predict 1.1 times B1–B2
  versus repeating B1–B2, using only the prefix. Target the
  first subsequent linked peak on B's path within 450 ms. Abstain
  on targets possibly underway by issue. Missing or truncated
  continuations remain unknown. Report them. Measure absolute
  error in ms on identical targets. Compare to the same extension
  on histories with no qualifying intervening train. Shift only
  channel 2 by ±120 ms as a false alignment check.
- Within each date average over eligible targets, then weight dates
  equally. Give each date, delete one date, sign flips over dates,
  individual misses and a separate recount. For the new cuts require
  at least three targets each on two dates including 1987, a 5 ms
  gain, positive on both sides of the split and after every deletion,
  better than the no-train change and more targets than either
  false alignment. Missing support or no usable controls means
  inconclusive. The separate four-channel test needs three supported
  dates outside 1995 and the same gain and robustness checks on
  confirmed paths. A failure there cannot settle the short cuts.
  Freeze detector details before scoring.

## Detector fixed before scoring

At the common file rate high-pass causally (4th-order Butterworth,
2 kHz). Use energy in the last 20 samples. Keep maxima within ±8 ms
above 25 times the median of the previous complete 50 ms block,
ignoring first block and incomplete peak neighborhoods. For each
channel-1 peak, candidates are other-channel peaks within ±25 ms.
Compare 64 samples (40 before the energy peak) by absolute normalized
dot product, refining by ±24 samples. Require ≥0.55 and a margin
of ≥0.05 over any other peak. Use the actual peak times. A later
reference peak cannot take back an earlier assignment.

On each path take the immediately preceding link within 1 ms of
the current lag. Apply interval bounds on channel 1. Require both
interior margins on both channels and ≥5 ms between every A and B
lag. Abstain on multiple qualifying A histories. Target the first
subsequent B link within 1 ms of B2's lag. Require both target
peaks after issue and at least 8 ms to the end of each cut.
For the four-channel check require corresponding links from
channel 1 to 3 and 4 for every mark with lag range ≤2 ms per
train per extra channel and no shared peaks. No second contrast
required in the extra views. Report raw and confirmed scores.
Displaced controls shift only channel 2 timestamps. Use analogous
checks on B alone for the no-train comparator.

## Short cuts before opening 1987 or running the separate array check

At [df1d084f](https://github.com/vezmenov/whales2human/commit/df1d084fabe4fc81b0958212c9b6f981c1380786)
the eight short pairs yielded 41 links, 16 histories, **zero**
qualifying cues and 11 no-cue targets. Lengthening raised error
by 12.219238 and 7.427002 ms on the two dates. The support rule
is already out of reach for this panel. The routine applies a
40 ms right guard to all channel-1 marks so that forecasts have
their whole issue window even at a cut boundary. This also loses
potential late targets beyond the minimum 8 ms peak margin.
Keep this conservative rule, report the limitation. Print the
extra-channel links too for independent recounting. The confirmation
flag on two-channel targets is vacuous and only the array has
confirmed scores. No scoring changes.

## After both panels

At [45bcc0cb](https://github.com/vezmenov/whales2human/commit/45bcc0cb)
all nine 1987 targets lost, 219.506836 → 260.409614 ms. Five
unresolved. No array cue case passed the extra channels at true
alignment. Add three diagnostics without changing the scores.

1. Bound any gain from the five missing targets by the distance
   between the two point forecasts (triangle inequality).
2. Flag 1987 cases consistent with a fixed delay between A and B
   (both interval differences ≤2 ms on their respective channels)
   or strong copies (one of the two A marks has absolute normalized
   waveform match ≥0.55 with a B mark on both microphones under
   the same 64-sample, ±24-sample comparison). A weak match cannot
   rule out an echo. Check the B-only and A-only stages of the
   extra-channel screen to locate the losses.
3. Recheck all real-alignment cue cases with the lag tolerance
   halved, by flagging survivors of the original links. This is
   an assignment sensitivity, no new search for a winning rule.
