# Does an unusually timed fifth click predict a larger roll by another whale?

2026-12-21 · @Waland2 with OpenAI Codex · exploratory, before scoring.

[#756](https://github.com/DenisSergeevitch/whales2human/pull/756)
tested uncertainty at click four. I will wait for click five. The same
timing error might be commonplace after a variable opening and extreme
after a regular one. I predict **more roll in the next three seconds**
when the error ranks higher against comparable historical errors, even
given the raw miss and expected spread. Shared activity, a turn already
underway or the timing error alone could account for the apparent change.
Compare [T01](../theories/current/dive-intention.md), #31, #32, #536 and
#666. I have read earlier results on these recordings (including the
[#743 correction](https://github.com/DenisSergeevitch/whales2human/pull/743))
and inspected schemas, file inventories, dates and role counts. No new
paired outcomes or scores examined. No independent replication claim.

## Freeze the acoustic prediction

- [S01](../SOURCES.md#s01-dominica-dialogues) DominicaCodas.csv only
  in 2005–12, ≥5 marks and first four gaps ≥10 ms. Require 4,374 rows,
  80 dates, no shared dates or call IDs with the test material. Abort on
  overlap. For each query, select the 24 closest triples of log gaps
  (Euclidean, break ties in CSV order) before using gap four.
- Let m be their median log fourth gap, w the 90th minus 10th percentiles
  (linear). At click five let e = abs(log gap four − m). The one extra
  predictor u is the fraction of the 24 absolute deviations about m below
  e, giving half credit to ties within 1e−12. This rank measures how
  unusual a miss is, without dividing by tiny widths. It does not measure
  a whale's beliefs. Check the proxy by date with correlation of w and e
  and coverage inside m ± w/2. No calibration claims or tuning.

## Opportunities and clocks

- Use [S19A](../SOURCES.md#s19a-retagged-deployment) on the
  [S06](../SOURCES.md#s06-depth-and-posture) recorder. One view per date.
  Early 106a, 114b, 119a, 061b, 078a, 085a, 090a. Spent later panel
  091b, 097a, 100b, 103a, 115b, 134a. Skip 133 because of the
  [clock dispute](translator/README.md). Hold out each early date and
  every date sharing its known wearer ID together. Fit once on early
  for later. Never adjust on later results.
- A is a possible nonwearer (Focal 0, Whale >1, IDN 0). B wears the tag.
  At A's fifth arrival use only gaps 1–4 ≥10 ms, total ≤2 s. Exclude
  any other annotated click on this tag from 100 ms before onset through
  decision. No use of A's eventual duration, response annotations or
  claimed silence. Check separately for corroboration by exactly one
  other same-day focal prefix (all four gaps differ by <2 ms, no rival
  wearer prefix on B's tag). This diagnostic cannot resolve paths or
  prove hearing. Do not infer global identities from local roles.
- Use the last sensor sample at or before each anchor, with zero-based
  time. Stop before W02 release flags minus 30 s, require complete finite
  windows for true and earlier clocks. Skip steep starting pitch (absolute
  ≥60°) at either clock because roll is hard to interpret there. In fifth
  arrival order, retain the first eligible event and then require ≥3 s
  since the last retained decision for disjoint forecast horizons.
- Roll = circular mean over the trailing 0.4 s at each anchor. Target Y
  is log(1 + largest absolute wrapped roll difference in degrees from the
  decision at +1, +2, +3 s). Repeat the same measure on −3 to 0 and
  −6 to −3 s. Earlier control moves all sensor anchors 12 s back, placing
  its entire outcome before onset. Keep the acoustic context fixed.

## Comparison and decision

Use ridge with unpenalized intercept, training population z scores and
penalty 10, equal rows, no clipping. History H gets both prior Y values,
sin and cos of current roll, signed one- and three-second roll changes,
pitch, depth, three-second pitch, depth and wrapped heading changes,
counts of all starts and nonwearer starts in the 12 s before onset,
the four log gaps, log total span, m, w, distance to neighbour 24 and e.
Compare H + u with H, repeating the last Y, and replacing u cyclically
with the preceding retained rank on that date in training and testing.

Average squared error within date, then equally across dates. Positive
gain = 100 × (1 − augmented loss / H loss). For a candidate require
≥2% gain in **each** panel, positive fitted rank coefficient throughout,
wins on most dates, lower loss than both controls and more gain than on
the earlier clock. Require positive gain on deleting any scored date
(fixed forecasts). Otherwise retire this forecast. Below four usable
dates or 50 events in either panel, or no rank variation, call it
inconclusive. Report paired date bootstrap intervals (10,000 draws,
seed 761), date losses, errors, exclusions, and a refit omitting the
largest early date. Dates can share whales and training sets.

As a falsification check, residualize u on H using the same training
ridge. For each panel bound the possible improvement by allowing an
oracle to choose **any common nonnegative coefficient** for this residual
after seeing outcomes. Minimize the equal-date quadratic exactly. This
addresses attenuation or poor slope estimation, only for this additive
update to these fixed predictions. Also check the quieter subset with
less than 5° preceding peak change. Neither check rescues a failed rule.

Planned replay from the root with Python, NumPy and SciPy, pinned
inputs outside the checkout. `--details` will print every line locator,
predicted and observed value, and gain or loss. Reconstruct selection
and key scores separately before reporting.

```sh
python3 -I experiments/fifth_rank.py "$D" --details
```

## After development, before scoring later dates

At `6c246209` the 419 early cases on six contributing dates gave H
.62360682, H + rank .61645057, persistence .54261825 and rotated
.62645002. The +1.148% gain misses 2% and loses to persistence.
Deleting 061b **and refitting** gives −.122%. The unrestricted choice
of one positive weight on the fixed residual could save 3.201% relative
to H, still behind persistence. Keep the failure and all original rules.

One additional diagnostic, exploratory on early dates. Could the small
gain be a feature of the recording segment alone? Hold H and fitted
weights fixed. Within each date and S19A REC, rotate the **whole additive
correction** across the retained cases. Average squared loss over all
cyclic positions including the original one, giving each case the same
weight as before. This preserves the mean and spread of corrections
within recording. Count movable cases and report the difference from
the true loss, leaving singletons fixed. Positive difference favors
the real pairing. This check need not preserve the relation between the
correction and the individual opening. It cannot rescue the prediction.
Apply once alongside the unchanged forecast on the later panel.

## After the later score

The locked replay `cd1fb166` gave .91782118 → .95522486 on 68
later cases over five dates (−4.075%, one win, best nonnegative weight
zero). Mean displaced loss was .62378064 early and .93781016 later.
Retire the forecast. No decision threshold or fitting change.

Only three cases supply two fifths of the later date weight. As a
post hoc influence check, tabulate the same predictions with equal
weight per case and after removing **both** dates with at most two cases
in the later panel. Report the corresponding best possible gains too.
Inspect pitch during follow-up for unstable roll readings. This is
an outcome audit, never a selection rule for a live forecast.
