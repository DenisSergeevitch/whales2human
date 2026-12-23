# Plan: does the lead-placebo result transfer to the May 2018 tags?

Frozen in its own commit, before any wearer-start count against a non-wearer onset **after**
the prediction time, or in the ±0.5 s or 0.5–1 s windows, was computed on S04. This is part of
[T-865](../theories/current/lead-placebo.md) ([#865](https://github.com/DenisSergeevitch/whales2human/pull/865)).
Owner @YevgeniyMovsesov. Agent: Claude Opus 5.5 (Claude Code).

## Why

On S19A (2014–2016) the frozen lag/lead comparison was directional (HR_lag/HR_lead 1.57,
1.12–2.19). Post hoc, it was symmetric within ±0.5 s (1.04, 0.80–1.34), and the asymmetry came
from a shortage of onsets 0.5–1 s after the wearer started (O/E_own 0.78). Those post hoc
readings need recordings that were not used to choose them. The May 2018 tags (sw140a and
sw140b on 20 May, sw143a on 23 May) are other whales on other days, annotated by another team
(Gubnitsky et al. 2025, [S04](../SOURCES.md#s04-may-recordings)).

**Already seen:** the #737 holdout on these tags for the heard cue only (O 53, E_own 28.14,
HR 2.10; 0–0.2 s bin 7 vs 6.88), the case counts in its plan (258 cases, 248 starts), and the
existence of #493 (non-wearer onsets after wearer onsets, other recipient and clock; we have not
read its numbers). **Not seen:** anything about onsets after t on the wearer's clock, or the
±0.5 s windows. So the lead side and the windows are a first look. The study remains
exploratory on reused recordings.

## Data and intervals

Identical to the frozen #737 May plan
([may-wearer-join-plan.md at `705154db`](https://github.com/Takexito/whales2human/blob/705154db9ab70bcccf4651ff1d4fbe2554b2c78f/experiments/may-wearer-join-plan.md)).
That covers the 27 first-sheet S04 worksheets hashed in [inputs.sha256](inputs.sha256), the
column rules, the unknown-end and blocked-span rules, cross-view duplicates of any role on
another tag of the same date, 30 s clusters per sheet, cases and follow-up, the base
covariates, tag strata, and Breslow Cox with ridge λ = 1. The date check against S19A/S01 is
not repeated. The dates come from the S04 source record.

New implementation in `experiments/lead_placebo.py` (`--may`). It does not run the #737
scorer. **Reproduction gate:** 258 intervals, 248 events, O 53 and E_own 28.14 (±0.01) for the
heard cue in the #737 full model. If the gate fails, the reader is fixed from the #737 May plan
text only, with every attempt logged here. No lead number is printed before the gate passes.

## Scored once

The one model holds x = (z_on, z_lead, z_end, a, b, w), as on S19A. δ = β_on − β_lead.

**Uncertainty.** There are only two dates, so a date jackknife is not usable. Instead we use a
cluster bootstrap: resample the activity clusters with replacement within each tag. An event
term carries its full risk set, and the event belongs to the cluster of its interval. The run
uses 999 resamples with `random.Random(20261221)` and a percentile 95% interval. Like the #737
profile interval, it treats risk-set terms as fixed. It is approximate.

**Verdict on the frozen lag/lead comparison (checked in order):**

1. **Evidence gap** if fewer than 100 events, or E_own < 15 for either cue.
2. **Directional transfers** if δ > 0, the bootstrap lower bound > 0, and δ > 0 on each date
   fitted alone.
3. **Symmetric** if the interval for exp(δ) contains 1 with an upper bound < 1.5, or if δ ≤ 0
   with an upper bound < 1.5.
4. Otherwise **inconclusive**.

**Advance predictions from the S19A post hoc findings:**

- **P1, bunching within ±0.5 s is symmetric.** In the same model with (t − 0.5, t] and
  (t, t + 0.5], the bootstrap interval for HR_lag/HR_lead contains 1. It **fails** if the
  interval excludes 1 in either direction.
- **P2, a shortage 0.5–1 s after the start.** O/E_own for an onset in (t + 0.5, t + 1] is below
  1, with a bootstrap upper bound below 1. It **fails** if O/E_own ≥ 1. It is **underpowered**
  if E_own < 10. Otherwise it is weak (below 1 but not clearly).

**Reported, no prediction:** the six-window lag profile, the D2 split by wearer coda length,
per-date and per-tag O/E_own, and the shared-click screen from the #737 May plan.

## What would change our minds

If P1 fails with a clear lag advantage within 0.5 s, the S19A symmetry was specific to those
tags and a heard-onset reading regains ground. If P2 fails, the S19A asymmetry was carried by a
shortage that does not transfer. In that case the frozen S19A "directional" verdict does not
generalize.
