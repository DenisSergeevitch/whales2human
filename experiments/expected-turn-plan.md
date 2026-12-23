# Does an on-time return predict less turning?

@ormeilu with OpenAI Codex · exploratory LISTEN test under
[T01](../theories/current/dive-intention.md) and
[T02](../theories/current/shared-rhythm.md).

[PR #429](https://github.com/DenisSergeevitch/whales2human/pull/429)
reports less rotation 2–4 s after a companion's coda, but also before it.
[PR #453](https://github.com/DenisSergeevitch/whales2human/pull/453)
tested a fixed reduction at actual onsets. Instead, put an appointment on
the clock **before** the next call. If the wearer's movement simply follows
a shared rhythm, whether another series actually gets marked near the
expected time may add nothing. If the arrival matters, expect less turning
given a mark, beyond the rhythm and movement leading up to it.

## Opportunities

- Use [S19A](../SOURCES.md#s19a-retagged-deployment) on one 10 Hz
  [S06](../SOURCES.md#s06-depth-and-posture) tag per date. B is the
  wearer. A is a local non-wearer role (Focal 0, Whale > 1, IDN 0)
  within one REC. Use tag arrivals, never a clock from another tag.
  Condition on published source labels, not a real-time detector.
- Each consecutive pair of A starts u,v 2–8 s apart schedules t = 2v − u.
  At t + 0.6 s, cue = another A onset within t ± 0.6 s inclusive.
  Abstain if A restarted after v but before that band, or there is more
  than one A onset in it. Reject an anchor or return onset within 5 ms
  of another row's click known at decision. Do not select for later calls
  or replies. A zero is no such **mark**, never evidence of silence.
- Process by decision time then second anchor CSV line. Require finite
  sensor data from t − 20 through t + 4 s, the W02 release margins of
  [T-336](three_click_pitch.py) and a 60 s end buffer. Keep the first
  eligible slot then skip slots less than 2 s from the last kept one
  on that tag to prevent overlapping outcomes. Report exclusions and
  every scored slot, including errors. No double-counting alternate tags.

## Comparison and stopping rule

Predict log(1 + degrees per second) of B's 3D rotation path over
[t + 2,t + 4]. Sum successive 0.1 s rotation angles in ZYX order
(heading, negative pitch, roll, as in #453). Floor sensor indices.
Use ridge with intercept unpenalized, training means and population SDs,
mean squared error plus 0.05 times squared standardized coefficients.
Baseline uses five consecutive 2 s log rates ending at decision, depth,
pitch, 2 and 10 s vertical speeds, v − u, B and other onset counts
in 20 s and time since last B onset capped at 20 s. Cut acoustic history
just before the band. Add only the cue. Also compare repeating the most
recent log rate. Average losses within date, then equally across dates.

- Development as in [T-336](three-click-pitch-plan.md) on 106a, 114b,
  119a, 061b, 078a, 085a, 090a. Leave out each date, keeping 078a/085a
  (same wearer) together. Then train on all development and apply once
  to 097a, 100b and 103a. These are additional 10 Hz dates in the
  [manifest](lead-runs/motion.tsv) excluding 091 with its disputed
  clock. The [spent dates](README.md#which-recordings-count) cannot
  confirm or tune anything. Report both panels even on failure.
- Require ≥100 development slots with both classes on ≥4 dates. Below
  that, inconclusive. Retire this forecast if adding the cue does not
  save ≥1% of development loss or its full-development coefficient is
  nonnegative. For support also require beating persistence, improvement
  after dropping the largest date and refitting, a positive gain on the
  later panel with ≥2 dates containing both classes, and a one-sided
  add-one tail ≤.05 against 999 cyclic cue rotations within tag and REC
  (seed 429, refit each time). Otherwise unresolved. Report delete-date
  variation, not click-level confidence limits.
- Challenge with a prior outcome [t − 4,t − 2] using the same motion
  features ending at t − 5.4 and acoustic history before t − 6.6,
  holding the slot and anchor gap fixed. This is a timing diagnostic,
  not a live forecast. A comparable earlier saving undermines response
  specificity. Audit source ambiguity using within-click pulse spacing,
  competing marks and other tag views. Independently rebuild the score.

Before this plan I read earlier results including #429, #453, #454,
#551, T-37 and T-132, checked the file inventories, schema, tag and
role totals, and started downloading inputs. No slot scores or motion
traces inspected. No new biological replication or inference of hearing.
Planned replay from the root with pinned S19A and S06 inputs outside Git
and NumPy/SciPy as in T-336:

```sh
python3 -I experiments/expected_turn.py "$D" --details
python3 -I experiments/expected_turn.py "$D" --later --details
```
