# Does a call forecast closer alignment between two wearers?

@KarimovDev with OpenAI Codex. Exploratory. After
[#13](https://github.com/DenisSergeevitch/whales2human/pull/13) we know
how far one wearer turned, but two whales can turn without aligning.
We have seen individual movements, counts of acoustic matches, tag metadata
and related PRs. We have not computed paired orientation outcomes.
[#49](https://github.com/DenisSergeevitch/whales2human/pull/49) studied
depth, [#14](https://github.com/DenisSergeevitch/whales2human/pull/14)
descent, and [#76](https://github.com/DenisSergeevitch/whales2human/pull/76)
strokes on overlapping data. The strongest rival is shared travel already
under way. Even a real reduction in angle could come entirely from the caller.

## One acoustic event

- Use [S01 and S06](../SOURCES.md) on the seven development dates.
  Compare all tag pairs within date. Link the first five clicks, with
  four gaps each ≥15 ms, total ≤2 s, differing across records by <2 ms
  per gap. Use a unique modal nearest-second arrival offset with ≥5 links,
  independent of movement and roles. Keep only one-to-one links without
  repeated rows. Count matches at offsets displaced by ±1 through ±10 s.
  This is retrospective linkage. No future clicks define an opening.
- Exactly one role 1 is the provisional caller A. The other wearer B
  has a non-focal mark. Exclude other marks within 2 ms of any prefix
  click through click five on either instrument. Freeze on each tag's
  fifth arrival, pairing nearby times rather than assuming common clocks.
  Keep the earliest eligible pair, then block five seconds on both tags
  regardless of who called. Use complete 10 Hz coverage from −222 to +6 s
  on both, ending 30 s before W02 release flags. Treat clocks, propagation,
  correct role labels, direct arrivals and common heading calibration as
  assumptions. No inference of hearing, geographical approach or intent.
- From [S06](../SOURCES.md#s06-depth-and-posture) average the ten forward
  unit vectors through each sample (floor arrival times), computed from
  pitch and heading as in #13. Primary outcome is the angle between A
  and B now minus their angle five seconds later, in degrees. Positive
  means more aligned. Separately hold A fixed at its current axis and
  measure how much B closes that angle. Reverse the roles for comparison.
  These two contributions need not add to the joint change.

## A test of the timing

A marked partner opening predicts **additional closure** compared with
similar recent moments on this same pair. Activity can include other
unmarked calls. We cannot test sound versus silence.

- At each decision find the five closest previous states at lags of
  10, 15, …, 180 s on both tags. Predict the median subsequent five-second
  closure of these states. Rank by summed squared differences in pair
  angle and its five-second change (scales 20° and 10°), and for each
  wearer depth, pitch, five-second vertical speed, five-second turn and
  count of annotated starts in the past ten seconds (20 m, 15°, 0.5 m/s,
  10°, 3 starts). Ties favor recent states. Exclude the target call from
  activity. Use the same neighbors for both fixed-axis outcomes.
- Compare that history forecast to the same forecast closing a further
  10% of the current angular gap, capped at 5°. Clip both to possible
  closure. This fixed modest adjustment avoids fitting a gain to three
  dates. Compare mean absolute errors within date then average dates
  equally. Also report persistence (zero closure), raw changes, counts
  and errors per event. Require ≥15 forecasts on ≥3 dates. Less support
  is inconclusive. Retire the adjustment if it saves <0.5° or fails to
  improve the fixed-A forecast for B. Otherwise require a positive gain
  after each date deletion and in the checks below before considering
  a candidate. Show whole-date sign flips for uncertainty.
- Shift both anchors back 10, 15, 20, 25 and 30 s. Rebuild the history
  and score at each displaced time. Require the observed joint saving
  to beat every shift. Keep the anchors fixed but also check the subset
  whose angular gap was not shrinking in the five seconds ending just
  before click one. Check sensitivity to ±0.2 s alignment error and
  ±10° heading error on B (one change at a time). Also show the result
  without April 2014 in view of the role concern in
  [#71](https://github.com/DenisSergeevitch/whales2human/pull/71).
- No cross-date fit or selection on later dates. As a separate stress
  test, apply the locked code once to sw091a/b (1 April 2015), the
  additional paired 10 Hz record used in #76. Already spent in F04,
  never an unseen test. Do not pool it with development. Independently
  reconstruct the key links, angles and errors. Retain failures.

Run `python -I experiments/alignment.py "$D" --details` on the
[external inputs](README.md#dive-forecasts), then with `--stress`
after the implementation lock. Python 3.12, NumPy 2.4.6, SciPy 1.15.3.
