# Does another whale's first click set the phase of a body movement?

@9yocat-rgb with OpenAI Codex · 21 December 2026 · exploratory

A coda is a short series of clicks. A common time for lifting the head
after an incoming coda could bring some movements forward and push others
back. [T-132](../../theories/failed/pitch-delay.md) tested a uniform delay,
[#186](https://github.com/DenisSergeevitch/whales2human/pull/186) the middle
click and a maximum within four seconds. Test a pull toward **one phase of
the listener's own cycle**, learned across dates. The rival is an ongoing
rhythm, including a shared swimming or calling state that favors detection.
A tilt measured by a tag is neither a verified fluke stroke nor proof of
hearing. No claim about words or intent.

## Before scoring

I read the project and related PRs including those results, T-37, #76,
#96, #106, #171, #286 and #391. I saw their examples, the column names,
file inventories and annotation counts by tag and role. I have not joined
clicks to motion or seen these phase outcomes. All encounters have prior
uses. No setting will be selected on the later recordings.

* Use [S19A](../../SOURCES.md#s19a-retagged-deployment) at aab40e2 and
  [S06](../../SOURCES.md#s06-depth-and-posture) v2. Check hashes in
  [inputs](../inputs.sha256) and [the transfer list](../recipient-pace.sha256).
  One tag per date. Develop on 106a, 114b, 119b, 061b, 078a, 085a, 090b
  [as in T-132](../pitch-delay-plan.md). Hold each whole date out. Freeze
  before one historical test on 091a, 097a, 100b, 103a, 115b, 133a, 134a.
  Use 100b for its larger incoming inventory. 103a is outside S01, the
  other six are [spent](../README.md#which-recordings-count). Fit on the
  seven development dates only. Keep other views for attribution only.
* A is the source of a nonfocal mark. B wears the tag. Predict at first
  arrival t (TsTo on B, including 133a), conditional on retrospective
  source labels. Exclude another click marked in [t−2 ms,t] or any start in
  [t−1 s,t). Never look ahead to decide that an opening is complete.
  No receiver-to-whale travel correction. Check copies, competing marks,
  pulse spacing and independent tag views separately. A can pool animals.
* Use native sample times i/fs from zero. Require 12 s of finite pitch and
  pressure strictly before t. Respect T-132 release buffers and file ends.
  Fit pitch in degrees to a line plus cosine and sine at each frequency
  .15 to .40 Hz by .01, taking least squared error, lower on ties. Require
  amplitude ≥1° and ≥50% of variation around a line explained. Keep the
  first eligible arrival then space by ≥8 s. Count missing targets separately.
* Match one earlier time on B, 20–180 s back in half-second steps. Require
  the same history and rhythm gates, no start in the previous second
  through that instant and ≥8 s from already kept decision and comparison
  times. Require differences ≤40 m in depth, ≤.75 m/s in five-second
  vertical speed, ≤.05 Hz in frequency, ≤60° in cycle phase and amplitude
  ratio within a factor of three. Minimize summed absolute differences in
  these units (log for amplitude), plus absolute fit-fraction difference,
  mean pitch difference / 20° and log(1 + starts in prior 30 s) difference.
  Prefer more recent ties. Abstain if unmatched. An unmarked time can
  contain sound. Both outcomes must be observed. This is a comparison
  within recorded behavior, never a count of silence.

## Score and ways to lose

At the previous frequency fit the same line and wave to one **future**
period starting .5 s after t. Use time relative to t in both fits. Predict
the two coefficients (cosine, sine) divided by amplitude or 1°, whichever
is greater. Their angle gives the peak time folded into one cycle.
Weak targets stay in. Loss is squared distance to this vector.

* History H is ridge regression predicting both components from previous
  unit phase components, frequency, log amplitude, fit fraction, mean
  pitch, depth, vertical speed, log(1 + starts in 30 s) and seconds since
  last start capped at 30. Train on both members of each training pair,
  equally weighting dates, then pairs and members. Standardize there.
  Add .05 times the sum of squared slopes to mean loss. Free intercept.
* Let d be **half** the training date mean of the paired differences
  (arrival residual minus comparison residual, each observed minus H).
  Add d at arrivals and subtract d at comparisons. This is the best
  common symmetric adjustment for the fixed training H. A consistent
  timing pull should improve the actual forecast and the matched score.
  Also apply +d at comparison times and compare with continuing B's
  cycle. Report every miss, counts and equal-date mean loss reductions.
* Score every nonempty date. Support floors for judging failure are 40
  pairs across ≥4 development dates and 20 across ≥3 historical dates.
  Nonpositive gain on arrivals or the mean of both members in either
  supported stage retires this forecast. A candidate needs ≥.01 gain on
  arrivals and positive paired gain in both stages, positive majority of
  dates, positive gains omitting each date, and paired gain above chance
  (upper tail ≤.05 swapping arrival and comparison labels by whole date,
  refitting on development, fixed training for replay). Else inconclusive.
  The swap is a reference for consistency, not random assignment.
* Challenge timing with earlier pseudo-arrivals, a planted common phase
  and a check of whether **any** constant vector could help on each
  date simultaneously. Check corroborated sources, removal of 119b and
  dominant groups. Preserve weaker fits and failed checks. Specify
  diagnostic details and verify the method before opening the replay.
  Independently rebuild the decisive counts and scores.

Replay target from the root, with the original CSV and MAT files outside
the checkout (Python, NumPy, SciPy).

```sh
python3 -I experiments/pitch-phase/phase.py "$D" --details
python3 -I experiments/pitch-phase/phase.py "$D" --replay --details
```
