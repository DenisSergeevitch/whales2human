# Does knowing who clicked improve a forecast of the wearer's next turn?

2026-12-21 · @ormeilu with OpenAI Codex · exploratory listener test following
[T-37](../../theories/current/entry-motion.md) and
[@lazarevtill's #429](https://github.com/DenisSergeevitch/whales2human/pull/429).

I have read the earlier dip before and after a call in #429, the two-tag
comparisons [#436](https://github.com/DenisSergeevitch/whales2human/pull/436)
and [#454](https://github.com/DenisSergeevitch/whales2human/pull/454) and
the exchange comparison [#551](https://github.com/DenisSergeevitch/whales2human/pull/551).
These dates are used. I checked the annotation schema, tag counts, wearer
IDs and sensor inventory. I have yet to compute this contrast.

## Prediction

At one second after the first marked click on B's tag, predict B's **net
rotation rate from +2 to +4 seconds**. Given a coda opening, expect less
rotation if it came from another whale A than if B produced it. A may be
any nonwearer. Compare two forecasts at the same actual openings, including
ones that get answered. This avoids inferring quiet from missing marks.
Shared swimming rhythm and B's own calling effort could distinguish the
two groups even if B made no response.

Use [S19A](../../SOURCES.md#s19a-retagged-deployment) retag.csv at aab40e2
and [S06](../../SOURCES.md#s06-depth-and-posture) v2 PRH files from
[the hash list](../translator/sensors.sha256). Assume the local Focal
annotation is available as an oracle by the decision, independent of
future movement. A retrospective label can use a longer sequence. This
tests the value of the label given an annotated prefix, not live detection.
Use only B's clock. A direct arrival would already be at B's recorder, but
an echo, wrong credit, path delay to the ear or lack of hearing is possible.

## Cases and forecasts

- One view per date. Use the T-37 development tags 106a, 114b, 119b,
  061b, 078a, 085a, 090b. Predict each from the others, excluding all
  dates with the same wearer IDN as the test tag. Freeze code before
  checking 097a, 100b, 103a, 115b, 134a once from the development set
  with the same exclusion. 9999 is unknown. Skip April 1 (clock dispute
  in #429) and May 12 (missing focal credits on b and timing concerns
  on a). These later checks cannot confirm a biological effect.
- Rebuild clicks from TsTo and up to 40 gaps. Require Focal 0 with
  Whale > 1 or Focal 1 with Whale 1, two positive gaps totalling
  at most 1 s. As an offline credit guard discard both wearer rows
  matching across tags that day by equal count and all gaps within
  2 ms as in [T-244](../../theories/failed/vowel-move.md). Omit disputed
  rows also from activity history. Count all rows for collisions.
- No other start from −1 through +1 s inclusive, no other row's mark
  known by issue within 2 ms of any of the first three clicks.
  Require finite depth, pitch, roll and heading from −14 through +4 s.
  Apply [W02](../dive.py)'s 30 s release buffers. Greedily keep the
  earliest eligible onset and require at least 2 s between retained
  starts per tag (tie by CSV line). Never screen on later replies.
- Floor each sample index from local seconds and file fs. Take the
  shortest 3D angle between orientations Rz(head) Ry(−pitch) Rx(roll),
  in degrees, divided by nominal window seconds. Use ln(1 + rate)
  for target and rotation features. B history is depth and pitch at
  issue, sine and cosine of roll, depth changes over 2 and 8 s, pitch
  change over 2 s, eight successive 1 s rotation rates ending at issue,
  and four successive 2 s rates spanning the same 8 s. Add first two
  gaps, plus count and time since last start (cap/default 10 s) for
  each role group in the 10 s strictly before onset on that tag.
  Only the second model gets the current incoming indicator.
- Fit ridge separately on training rows with population z scores
  (constant columns zero), unpenalized intercept, penalty 10 on the
  **sum** of squared errors. No clipping. Average squared log error
  within each date then equally across dates. Report incoming separately.
  Also compare with repeating the latest 2 s rotation.

## What could defeat it?

Require at least four development and three later dates with at least
five of each source, or call support inconclusive. Keep all scorable dates
in means. Require a negative incoming coefficient on all seven dates fit
together, at least **1%** reduction in date-mean error over history in
development and positive savings later. One percent is a practical
prediction target, not a biological cutoff. Require positive incoming-only
savings on both panels, improvement over repetition and positive development
savings on deleting any one date and refitting. Report a delete-date
jackknife SE. Failure on a supported panel retires this forecast.

Rotate current labels cyclically within each tag and REC in retained time
order, leaving actual histories fixed. Refit on 999 draws (NumPy default_rng
seed 429, sorted tag/REC keys, independent offsets including zero). Require
add-one upper tail ≤ .05 in development. This checks local timing specificity,
not exchangeability. For a backward control move all sensor windows and the
activity history 6 s earlier on the same calls, leaving the two gaps and
label in place. The target is now −4 to −2 s. Require a larger proportional
gain forward in development. Repeat without heading (set head to zero).
Require positive development savings there too. No control can prove hearing.

Report sequential losses, per-date counts and misses, repeated wearers and
a concrete counterexample. Bound the saving possible even with hindsight
by subtracting the best single nonnegative constant from the history
forecast on incoming rows only. Reconstruct the primary cases and scores
independently. Planned replay from the root with Python 3.12, NumPy 2.2.6
and SciPy 1.15.3 using an external directory containing the pinned files:

```sh
python3 -I experiments/incoming/score.py "$D"
python3 -I experiments/incoming/score.py "$D" --later
```
