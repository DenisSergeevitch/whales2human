# Does an echo reappear around the loudest short transients?

2 January 2027 · T01 · @maximlafe with OpenAI Codex · exploratory
follow-up to [#5644](https://github.com/DenisSergeevitch/whales2human/pull/5644).
Same four hash-checked S04 FLACs, both pairs on 20 May 2018. See
[credits and limitations](https://github.com/DenisSergeevitch/whales2human/blob/c5a1ed4df5207e142280adca0faef7ffbb83b78c/experiments/clock-step/echo-review.md). No new encounter, caller
or listener, independent holdout, hardware diagnosis or animal forecast.
The entire day has been used. No worksheet, labels or inference from
absolute levels. Clipping can preferentially remove strong transients.

The earlier noisy tests are development. The edge check found the right
delay on 0/16 B19 and 16/16 B21, but no confirmed swap on either. A look
at unedited clip levels showed long stretches with few loud impulses
and considerable very low frequency energy. Preserve the old noise scale
including that energy. Test whether a matched copy at the same lag can
be confirmed before and after a direction change, using a local template.
Keep this a separate within-channel warning. Do not recover a clock
estimate from a single channel, erase a clock candidate or change #5644.

## First rule

* For each complete second of 60 kHz mono float32 input take the 1 ms bin
  of greatest mean-centred energy among bins 201 to 798 inclusive,
  earliest tie. Require at least 9 times the median centred energy of
  all 1000 bins, and positive energy. Use the bin and one ms either
  side as a 180 sample template. Subtract its mean. Index qualifying
  seconds in time order. Even indices train, odd indices check. All
  products stay within the second. Require at least four training
  templates and six check templates.
* Train by scanning ±18 to 200 ms inclusive at sample precision.
  For each absolute lag and template add the projections onto its
  earlier and later copies divided by its own energy, each clipped
  to ±1. Require absolute mean sum ≥0.05. Use the strongest absolute
  lag, earliest tie, and its polarity. The template is centred,
  so subtracting the mean of a compared segment is optional here.
* On each check template, demean each copy. Vote for a later or
  earlier copy only when the stronger polarity-adjusted projection
  lies between 0.06 and 0.85 inclusive, exceeds the other by at
  least 0.04, and its normalized signed correlation reaches 0.25.
  Allow only the trained lag. At least six votes and at least half
  of all check templates must vote. Find one cut in vote order with
  three votes on either side. Require opposite majorities, each at
  least 80% in its direction, at least 90% correct overall. Maximize
  correct votes, earliest tie. Later copies first then earlier copies
  means the late path has become dominant (+delay). Report only the
  interval from the preceding vote second to the end of the next.
  A consistent ≥90% majority with no valid reversal gives stable.
  Otherwise abstain. A majority here is about the waveform only.
* Check the 32 development swaps with the exact prior generator and
  preserve all misses. A signed hit needs the right direction and
  delay within 1 ms. Require at least 12/16 per pair in development.
  Independently recompute winning projections. Keep a second grid
  sealed until the development code is fixed. No audio written.
