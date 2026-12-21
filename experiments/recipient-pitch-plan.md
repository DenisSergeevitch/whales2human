# T01 · Will the wearer tip its nose down?

Exploratory, 2026-12-20. Freeze before computing sensor outcomes. I read the
[launch findings](../discoveries/dive.md), [F02](../theories/failed/descent-command.md),
[F04](../theories/failed/dive-state.md), open PRs including
[#1](https://github.com/DenisSergeevitch/whales2human/pull/1) and
[#2](https://github.com/DenisSergeevitch/whales2human/pull/2), the file schemas
and recording/role counts. Those depth studies share recordings. Here the
outcome is an earlier *posture change*. No pitch outcomes computed for this
test yet. No new field encounters. Owner and PR to be recorded on submission.

## Forecast

A rapid opening by another source predicts **more downward rotation** over
the next five seconds in a shallow wearer that is not already diving. The
rival is coordinated activity with the wearer already preparing to turn.

- Use [S01](../SOURCES.md#s01-dominica-dialogues) and
  [S06 v2](../SOURCES.md#s06-depth-and-posture), SHA-256 in inputs.sha256.
  Only the [seven development dates](README.md#which-recordings-count).
  One view per day, alphabetically first available tag in that manifest,
  last instead as a sensitivity. Never pool the views. Exclude the six
  spent dates. S01 role 1 = presumed wearer per W02, other numeric roles
  = potential callers local to that tag. No assumption of a stable partner.
- Decide one second after first arrival on the wearer's clock. Require five
  clicks by then. Fast means first through fifth strictly under 500 ms.
  Use only that prefix. Reject ambiguous openings with another same-tag
  start within 100 ms, any other marked click within 2 ms of those five
  by decision, or a prefix within 2 ms per gap of a same-tag start in the
  previous second (possible echo). Report interleaved calls separately.
  No sender location, direct path or hearing guarantee.
- Use 10 Hz index floor(10 × decision), sample zero at file start. Require
  finite depth and pitch from 20 s before through 5 s after, stopping
  30 s before W02 release flags. Use one-second trailing medians at each
  whole second. Require 0–20 m now, pitch above −10° at each of the last
  six medians (−5 through 0), downward speed below 0.3 m/s over 5 s and
  less than 5° pitch drop over that span. Keep first eligible decision,
  then skip decisions less than 6 s after the last accepted one. Log
  exclusions. No reliance on unmarked intervals for absence.
- Target Y = current pitch minus pitch at +5 s, degrees, positive nose down.
  Forecast using current depth and pitch, their 5 s changes, minimum pitch
  over −5…0, fraction of the last 10 one-second depth medians ≤10 m, and
  counts of wearer and other starts in the 10 s preceding the first click.
  Add only the fast bit in model two. Both use ridge regression (training
  mean and population SD, constant scale 1, intercept unpenalized, sum of
  squared errors plus 10 × sum of squared slopes), leaving one date out.
  No fitting on the test day. Also report a persistence forecast Y = 0.

## How this could fail

Primary score is the **equal-date mean absolute error** in degrees. Display
paired errors and all source lines including every miss (larger error with
tempo). Count >0 actual rotations per group and show the distribution by
date. Require ≥4 scored dates, ≥10 events per tempo and ≥3 dates with both,
else inconclusive. Retire this forecast on this sample if improvement is
below 0.25° or a fitted fast slope is nonpositive. The margin is a practical
screen, not a physiological threshold. For a candidate also require positive
gain after deleting each date and refitting, and chance tail ≤0.05 against
999 within-tag, within-fixed-120 s-bin circular shifts of the fast bit,
refitting, NumPy default_rng(20261220), plus-one correction. Show how often
labels can actually change. Require ≥10 movable events. These shifts
preserve local prevalence and all outcomes. They are a stress test, not
random assignment. Report date-level uncertainty, not click-level precision.

Try to break the claim with the alternate tags, exclusion of any interleaved
starts/clicks in the first second, and a backwards control on the same
opportunities. For that control predict rotation from −10 to −5 s with
history shifted back 10 s and the original (future) fast bit. It can
expose shared state or selection. A nonpositive alternate or clean gain,
or a backwards gain at least as large, blocks promotion. If guards are too
sparse, leave that uncertainty explicit. Independently reconstruct at
least the primary selection and score before interpretation.

Run from the checkout with the [launch inputs](README.md#dive-forecasts)
under D, using NumPy and SciPy.

```sh
python3 -I experiments/recipient_pitch.py "$D" --details
```

A positive screen would still need new paired tags with verified delays,
source assignments and both animals' earlier movements. A failed screen
retires only this specific pitch forecast.
