# T02 · Does movement during a coda give advance warning of the next voice?

@artkruglov with OpenAI Codex · 22 December 2026 · [Shared rhythm](../theories/current/shared-rhythm.md)

Exploratory. The plan precedes the scores. We already know these dates,
their labels and several sound and movement outcomes from
[#737](../theories/current/wearer-join.md), [#457](../theories/failed/shared-overlap.md),
[#807](../theories/failed/coda-807.md), [#809](../theories/failed/coda-809.md),
[#208](../theories/current/own-tag-reply.md), [#1209](https://github.com/DenisSergeevitch/whales2human/pull/1209)
and [#1225](https://github.com/DenisSergeevitch/whales2human/pull/1225).
Also see [#1272](https://github.com/DenisSergeevitch/whales2human/pull/1272)
and [#1297](https://github.com/DenisSergeevitch/whales2human/pull/1297).
Overlap is common near the opening. Instead freeze a movement reading
well into A's series, before B starts. Does it predict the **first**
marked B start just after the final A click?

## Observation and prediction

Use every [S19A](../SOURCES.md#s19a-retagged-deployment) tag with
[S06](../SOURCES.md#s06-depth-and-posture) v2 acceleration, file seconds
from zero. A is a marked nonfocal coda on B's tag. B is the focal
label. Use exact REC, splitting sw061b00 via [#1028](half-second/sections.py).
Take each A onset as time 0. Decide at +0.50 s if A has at least two
clicks by then and B has no marked clicks from −0.50 through +0.50 s.
No onset earlier than the decision counts as a future response.

- At 10 or 12.5 Hz, use successive 3D tag acceleration differences
  wholly inside [0.10, 0.50) s. Flag a rise if their root mean squared
  length exceeds that in [−0.50, −0.10). Count a flag two seconds
  earlier as a competing forecast. Check the same timestamps ±0.10 s.
  Require finite support, cut the last minute of each trace and stop
  30 s before any earlier [release flag](dive.py). Unknown attachment,
  sensor smoothing and clock errors preclude a precise motor latency.
- Predict that B's first start after decision occurs from A's last
  mark up to but excluding 0.50 s later. Count starts after decision
  but before that last mark as early entries and misses for this target.
  Also distinguish late and absent marks. Check the early entries as
  a secondary target. Neither outcome proves preparation or a reply.
- Score retrospectively on codas ending 0.65 through 1.50 s after onset,
  with the excerpt spanning −0.50 to +2 s. Bound tables by first and
  last marked clicks and May sheets by file duration. Exclude windows
  touching unknown roles, malformed intervals, conflicting same-day
  focal credits (equal counts, every gap within 2 ms across tags), and
  A and B sharing a click within 2 ms. Show later exclusions by flag.
  Check dropping the right-edge requirement and also requiring B to
  stay out through A's end. No negative mark establishes silence.
  These gates use hindsight. Do not feed them to a live detector.
- Use only prefix data for forecasts. Compare the [#368 ridge](buzz-direction/score.py)
  on prior A and B start counts and recencies (5 s cap), last B cycle
  length (5 s cap, 5 if missing), A's clicks so far and last click
  time, B's earlier log movement level, depth and depth change over
  the preceding second. Also compare B history and movement alone.
  Add log(1.5) times (rise − 0.5) to context log odds. Keep this
  direction even if the data suggest quieting. Shared arousal, a
  previous call or tag vibration could predict both motion and calling.

## Decision and checks

Train on the seven [early dates](README.md#which-recordings-count)
through March 2015. Check each early date held out in turn. Score all
seven later dates together using the early fit. Keep views of each date
together. Equal weight per date, average squared probability error within
date. Require at least 20 target starts across at least four later dates.
Otherwise inconclusive. Require improvement over context, B history and
the earlier flag, majority of dates improving over context, positive
gain after deleting any date, both clock shifts still positive and
fewer than 50 of 999 timing controls matching the gain. Rotate flags
in time order within each tag (seed 1225). Low support or a failed
rule cannot settle the biological question.

Check counts and forecasts independently. Perturb future marks and verify
unchanged prefix features. Recount timing separately in the overlapping
[S01](../SOURCES.md#s01-dominica-dialogues) and [S81A](../SOURCES.md#s81a-april-annotations)
views, and on all [S04](../SOURCES.md#s04-may-recordings) first sheets,
excluding repeated b19/21/26 after checking credits and testing removal
of b27 and sw143a 8. Also report early entries at least 100 ms before
the last click. Check coverage and roles in S07 and S62R. No timed
pair from an unassigned clip. No independent holdout or inference
that two identified animals heard each other.
