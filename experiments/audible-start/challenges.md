# Checks added after the forecast failed

The first run gave −0.44133 and +0.12279 nats per 1,000 forecasts
on May 20 and 23. The labeled flag helped on both. Global frame AUC
exceeded .97, but among as many top frames as actual openings just
21/128 and 4/43 were correct. We now ask what the detector separates.
These checks cannot change the original verdict.

* Compare the score on click one directly with click two from the same
  marked other coda and with the highest score anywhere else in the
  600 ms cue band. Count how often the maximum is on a marked opening,
  allowing one adjacent frame separately. Check for same-frame second
  clicks. Compare onset scores with level alone on those paired clicks.
* Does the marked flag still help when the comparator knows that some
  other-role click occurred in the band? Add that binary label to the
  baseline, then separately add the marked opening or detector. As a
  further diagnostic give the detector the time of each marked opening,
  taking its score only there (zero if absent). This uses retrospective
  knowledge and cannot qualify as an audio forecast.
* Check that truncating audio at the decision leaves past features
  unchanged. Independently rebuild the clock list and score differences
  from raw file lengths, workbook marks and exported forecast probabilities.
