# T02 · Can the wearer's movements warn of its own next coda?

@artkruglov with OpenAI Codex · 22 December 2026 · [Shared rhythm](../theories/current/shared-rhythm.md)

Exploratory. A count before fitting found 1,044 half-second target
bins including 231 later, before checking sensor support. No movement
comparisons for this rule yet. These dates and their outcomes have
been used before. [#760](../theories/failed/hydrotime.md) ranked
returns inside gaps with a known return. [#807](../theories/failed/coda-807.md)
compared movement around known starts. [#866](../theories/failed/omnibus-voices.md)
tested calling history. [#1325](https://github.com/DenisSergeevitch/whales2human/pull/1325)
had only one later start just after the other voice ended. Here a
clock issues forecasts without waiting for a second voice or knowing
whether another marked call will follow.

## Observation and decision

Take all 23 [S19A](../SOURCES.md#s19a-retagged-deployment) tags and
[S06](../SOURCES.md#s06-depth-and-posture) v2 movement. B means Focal=1.
Use exact REC, splitting sw061b00 by [the S01 crosswalk](half-second/sections.py).
Use S19A tag seconds with sample zero at zero, including [133a](../theories/failed/recipient-pace.md#may-12-clock-check).
No clock correction inferred from the movement being tested.

- At half-second ticks t at least one second into the marked section,
  require a marked start of either role in [t−5,t) and no B clicks
  in [t−1,t). Stop at the last minute of sensor data or 30 s before
  a known earlier release as in [W02](dive.py). Use finite past samples
  only. Do not select gaps by a future B return. A section can
  contribute even without a single focal mark.
- Primary target is at least one marked B start in [t+1,t+1.5).
  Also report intervening starts. Secondary target [t,t+0.5) tests
  the last second of movement right up to a possible onset. The
  same decisions serve both. Overlapping acoustic events do not
  establish a specific caller or a listener.
- Tally issue and retrospective gates separately. Require the last
  annotated click to reach t+1.5. Exclude windows [t−5,t+1.5) touching
  missing roles, invalid intervals, or focal credits with equally long
  focal sequences on another same-day tag within 2 ms on every gap.
  Count later censoring and repeat dropping the right-edge requirement
  as a check on missing *marks*. Excerpt selection, filtering delay
  and attachment remain uncertain. A blank is no evidence of silence.
- Recheck half-second grid origin +0.25 s and move the sensor lookup
  back 0.20 s for a guard. Check a stricter risk set requiring a prior
  B start in the last five seconds. Recount with overlapping
  [S81A](../SOURCES.md#s81a-april-annotations) and
  [S01](../SOURCES.md#s01-dominica-dialogues) labels, subtracting
  7,446.3355 s on S01 sw133a. Do not combine reannotations.

## Models and failure rule

Compare training prevalence, latest movement alone, context, and
context plus that same movement. Use [standardized logistic ridge](buzz-direction/score.py)
with slope penalty 10. For each of acceleration and unit magnetic
direction in [t−1,t), use log RMS step, log end-to-end distance,
log ratio of second to first half RMS steps and largest squared
step as a fraction of total. Context has the same summaries one
second earlier, depth and its change in that earlier second, both
roles' past five-second start counts, start and click recencies,
and B's preceding onset interval (cap times at 5 s, including missing).
Prior calling cycles, ongoing swimming or lingering motion from a
previous series might predict the label without any preparation.

Use the [seven development dates](README.md#which-recordings-count)
through March 2015 for training, checking each early date held out.
Freeze everything for all seven later dates. These are reused, with
repeated individuals. Equal dates, mean squared probability error
within each. Also show hits, misses and false alarms above each
model's training 90th percentile, fixed before transfer. No tuning
to enforce a later alarm budget.

Require ≥100 later positive bins on ≥5 dates or call the test
inconclusive. For a useful one-second warning require motion alone
to beat prevalence and the combined model to beat context by ≥1%
relative error, on average, with combined gains on ≥5 dates, positive
after removing any one and fewer than 50/999 matching shifts. Rotate
the latest motion contribution within REC in time order, holding
the trained fit fixed (seed 1325). Require positive combined gains
on the delayed and offset grids too. Otherwise retire this warning
on the sample. The immediate forecast cannot rescue a failed lead.
Check counts and predictions independently. No claim about intention.
