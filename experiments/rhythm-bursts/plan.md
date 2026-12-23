# Does a break in a click pattern predict a brief burst of movement?

@DenisSamilton with OpenAI Codex · 2026-12-22 · [T01](../../theories/current/dive-intention.md)

**Exploratory.** [#18](../../theories/failed/acceleration.md) and
[#874](../../theories/failed/rhythm-disruption.md) tested how much the
tag moved. Even with the same total movement, a brief response might
concentrate the movement into fewer seconds. I have seen those outcomes,
the earlier turn and timing studies, release flags, input headers and
checksums. I have not computed this target. No new or reserved encounters.

## One forecast

Use the [#874 opening and previous-opening rules](../rhythm-disruption-plan.md)
on [S01](../../SOURCES.md#s01-dominica-dialogues) at 7228c8e. At click
five recorded on B's tag, take A as the provisional outside voice
(local Whale > 1). Require four gaps ≥15 ms, no competing click within
5 ms through issue, and no earlier possible copy. Compare with the latest
qualifying outside opening in that REC ending strictly before onset by
≤10 s. Compare each gap to its predecessor (shorter, within ±10 ms,
longer). Count the positions that changed between openings, 0–3.
More changes should predict **fewer effective seconds** of movement.

Require both openings to agree with a unique [S19A](../../SOURCES.md#s19a-retagged-deployment)
row (aab40e2, same tag, onset and each of four gaps within 1 ms, same
local role and Focal 0). Do not replace an excluded predecessor. Exclude
S01 lines 2100 and 2152 and possible other-tag copies on that date
(each of the first three gaps within 1 ms, per [#114](../masked.py)).
These are retrospective labels. No claim of individual identity, direct
sound, hearing or response onset. Check two-tag support separately.

Use [S06 v2](../../SOURCES.md#s06-depth-and-posture) at 10 Hz
([S18](../../SOURCES.md#s18-tag-fields)). Floor first and fifth arrival
seconds × 10 to indices f and v. For each step take the Euclidean length
of the change in the three components of A. Sum ten steps per second
for ten seconds (101 readings from v+10 through v+110 inclusive).
For these ten sums b, predict (sum b)² / sum(b²), from 1 for all change
in one bin to 10 for equal bins. This ignores a common scale factor.
Use the [#18 release cuts](../acceleration.py). Abstain on missing or
nonfinite inputs or zero totals, counting later losses separately by cue.

## Comparison and decisions

Shared activity could change both calling rhythm and movement before
the cue. Keep the [#874 baseline](../rhythm-disruption-plan.md), including
its 10 s posture correction, movement through issue, prior contour, both
spans, delay, role switch and recent starts. Add effective seconds and
log total step length in each preceding 10 s (101 readings ending at
f−110 and f−10). Compare this history to history plus change count.
Fit #874 ridge (training standardization, penalty 10, free intercept)
on all other folds. Compare also repeating the last effective seconds.

| Recording date | B | Held out together |
| --- | --- | --- |
| 2014-04-16 | 106a | 106 |
| 2014-04-24 | 114b | 114 |
| 2014-04-29 | 119a | 119 |
| 2015-03-02 | 061b | 061 |
| 2015-03-19 | 078a | 078 + 085 (wearer 5151) |
| 2015-03-26 | 085a | 078 + 085 |
| 2015-03-31 | 090a | 090 |

Bind all tags, excerpts and reannotations on each development date.
Use alternate tags only for checks. Omit other dates, including spent
F04, and unresolved dates. Repeated callers and social groups remain
possible. Average squared error within date, then equally across dates.
Gain is history error minus augmented error. Require at least four dates
with ≥10 scored changes and ≥3 unchanged openings each or call it
inconclusive. With support, retire this forecast if gain is nonpositive
or the slope is nonnegative in a majority of folds.

For a candidate require ≥2% saving (the practical target from #874),
negative slopes in ≥5 of 6 folds, improvement over repetition, positive
gain on every fold deletion with refitting, and both controls below.
Otherwise inconclusive. Report all date scores and a delete-fold
jackknife standard error for gain. The six groups limit inference.

- Rotate current contours within REC × previous contour × role switch
  in issue order. Use sorted strata, independent uniform offsets
  including zero, NumPy default_rng(0), 999 refits. Require add-one
  upper tail ≤.05 with ties against. Report movable counts.
- Use #874's backward control (shift movement indices back v−f+120,
  keep acoustic context). Target ends 1 s before onset. Require smaller
  relative gain there than forward on common rows and below 2%.

Refit with nonoverlapping targets (greedy ≥11 s between issues), same
role pairs only, and sensor shifts ±0.5 s. Check uncertain attachment
by requiring follow-up before the last depth >5 m. Test that deleting
later marks leaves decisions unchanged. Audit alternate wearer matches
against displaced clocks using [#688 offsets](../incoming/audit.py).
These are diagnostics. Also inject a 0.5 effective second reduction per
change into the response (floor 1) and refit as a sensitivity check.
No threshold search. Recount the primary result independently.

From the root, with Python ≥3.11, NumPy and SciPy, keep S01, S06 and
S19A under D as in [inputs.sha256](../inputs.sha256). Run
`python3 -I experiments/rhythm-bursts/score.py "$D" --rows "$D/bursts.csv"`.
Report S01 lines, predictions, target and errors for every scored pair.
Next seek new synchronized pairs with verified attachment and independent
caller localization, recording movement on both before and after arrival.
