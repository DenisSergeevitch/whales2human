# Does one extra win identify a useful warning?

28 December 2026 after the [first score](score.txt). Trend 25, last 24,
reverse 25 in 37 unilateral losses. The only win over last reused 384
sample 1266085. It has two witness links. The one flanked recovery has
a 17.974 dB peak at 705, just below the detector cut. Test two specific
alternatives without changing the original forecast.

* Could rival links alone account for the advantage? Tabulate all decisions
  where either anchor is used twice or more and the remainder. This is a
  retrospective ambiguity audit. Checking for later rivals would leak
  future clicks. Do not select forecasts on it. Count distinct missing
  anchors and distinct recovered weak peaks.
* Is the lone flanked hit a plausible continuation in waveform and raw
  level? On both sides take the matched first beat (the weak candidate on
  705) and the next strong pair satisfying the flank rule, earliest 384
  then earliest 705. Compare first beat to anchor and flank separately
  by absolute cosine of concatenated first differences [−16,+32) on all
  four channels. Maximize over ±16 sample shifts of the first beat,
  zero norm gives zero. Repeat at ±1920 samples from this beat on each
  station. Require real to beat both controls against both templates on
  each side, without a population claim. Check clipping and independently
  recompute raw peak power and preceding background changes from anchor
  to first beat in dB. A drop in level above noise need not be a drop
  in signal. Report whether the weaker view alone lost raw power.
