# Does a longer gap before A resumes predict which train ends first?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory question 25 of 50

Decide when A has made four consecutive regular intervals after a gap,
while B is still in the same regular train as at A's return. Predict B
ending first within 30 s, A first, or neither (include simultaneous ends).
Can the length of A's preceding detection gap improve predictions on
the other tagged pair above recent behavior and shared time?

Reuse the [S299R](../SOURCES.md#s299r-regular-search-trains) train annotations and
[S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) times and depths of detections, with the
fixed two 2017 overlaps and nominal clocks of
[#1120](https://github.com/DenisSergeevitch/whales2human/pull/1120) and
[#1223](https://github.com/DenisSergeevitch/whales2human/pull/1223).
Previous analyses saw both days, several train end and detector forecasts
and their timing limitations. This target and gap comparison are unscored.
Retain their pins and early clock diagnostic. No additional tag synchronization
or attribution of either whale hearing the other is assumed.

* In both directions use a gap over 1.5 s followed by four intervals
  each 0.2 to 1.5 s, inclusive. Score at detection five. Require the
  preceding detection and the next 30 s of clock coverage inside overlap.
  The new five detections lie in one A regular train (100 ms start tolerance)
  and B stays in a regular train from the first through the fifth.
  Use the containing annotations' ends. Keep all qualifying returns.
* Require five recent B detections since B started and by decision, finite
  depths and a previously completed intertrain gap on both tracks.
  B inputs are elapsed fraction of overlap, B train age, current depth,
  slope between first and last of the recent five, median interval of
  those five and previous nonnegative gap between regular trains before B.
  Add A age, median interval, previous intertrain gap ending **before**
  A's current train and elapsed time since return for context. Add the
  logarithm of the preceding detection gap last. No train-end summaries
  as predictors.
* Transfer in both directions between days, standardize in training only,
  fit one-hot ridge (penalty 10, unpenalized mean), project predictions
  onto the probability simplex and score mean sum of squared errors.
  Report counts and direction of change per day. Require at least 20
  examples on each held-out day. Require lower loss than B and context
  separately on each, also moving B one second either way. Check how
  often the identity of the first finisher changes under these shifts.
* As a deletion control, take uninterrupted regular runs of at least 14 detections.
  Use exactly one control per run, first survivor then
  eight hidden then five observed, same eligibility and models. Require
  a larger reduction vs context on real gaps than on these controls on
  each day. If the control lacks support, leave specificity open.

Failure on either day retires the stated improvement. Missing support
leaves that comparison open. Check with a second implementation. This is
a retrospective annotation forecast. Endpoints, depth, orientation and
detection gaps can share foraging and recording conditions.
