# Plan · How large a listener response could our designs have detected?

@felixjkee with Claude (Opus 5.5) and OpenAI Codex (gpt-6.3-astra). This plan was written before any injected data were generated or scored. It is a **calibration** on the seven S01 development dates, not a test of a new cue, and it moves no progress check.

## Question

More than 60 listener predictions have failed, many on the same seven development dates and the same seven S06 tags. A failure means little unless we know how large a real response would have had to be for the design to pass. [T-89](../theories/failed/positive-control.md) tried to answer this with known sonar and killer-whale exposures, but only 1 of 31 exposures could be scored.

We instead add a synthetic response of known size to the real movement records after each cue, then rerun each design's own frozen decision rule unchanged. The pass rate at each size estimates the design's sensitivity, and the smallest size passed in at least 80% of replicates is its **detectable effect (DE80)**.

The three designs are:

- **#13** ([recipient_turn.py](recipient_turn.py), [plan](turn-plan.md)): a slow opening predicts a larger 10 s body-axis turn.
- **#18** ([acceleration.py](acceleration.py), [plan](acceleration-plan.md)): a fast opening raises log activity 1–11 s after click five by a fixed +25%.
- **T-874** ([rhythm_disruption.py](rhythm_disruption.py), [plan](rhythm-disruption-plan.md)): contour disruption raises the same activity target.

## Injected responses

Freeze each design's original eligible rows, including its validity checks and #18's thinning. Inject only after the design's cue rows. Preserve acoustic selection, thinning and context. Recompute every movement predictor, target and movement-dependent restriction (settled membership, isolated and no-prior-rise subsets, placebo) from the injected series. Assert that the injected series leaves every original row eligible; report any that do not. The same series feeds all forecasts on a tag, so a response can enter the history of later forecasts, as a real one would. Responses are applied in time order of their fifth clicks and compound where they overlap.

- **Turn (#13).** For every slow opening, let `i = int(10·t5)`.
  - Draw a latency `L ~ U(0, 5)` s and a unit rotation axis `u` uniformly on the circle perpendicular to the current, already-modified instantaneous forward vector at `i`.
  - From sample `s = i + 1 + round(10L)` onward, rotate the current instantaneous forward vectors about `u` by Rodrigues' formula. The angle is θ(j) = δ[1 − cos(πj/30)]/2 for j = 1…30 samples after `s`, then δ thereafter.
  - Recompute pitch as `arcsin` of the vertical component and heading as `atan2`, then the trailing ten-sample normalized axes, all history and settled membership. Depth and vertical speed are preserved, so posture and depth can become inconsistent. This is an orientation-only perturbation.
  - Grid: δ ∈ {0, 2, 5, 10, 20, 40}°.
- **Activity (#18, T-874).** Modify column zero (acceleration magnitude) of `acceleration.measurements()`.
  - Let `v = int(10·t5)` and draw `L ~ U(0, 2)` s. The response interval is the 100 samples starting at `v + 10 + round(10L)`, cut at the record end, so 80–100 of its samples fall inside the nominal target window.
  - Within the interval, replace `m` by `m̄ + f·(m − m̄)`, where `m̄` is the current mean over the interval, taken just before this operation. This multiplies the population SD over that interval by `f`. Report any negative synthetic magnitude.
  - Recompute all windows, including T-874's through-issue activity and its placebo, and #18's ±5-sample shifted readings.
  - **#18** uses `f = 1 + κ` after fast openings, with κ ∈ {0, 0.10, 0.25, 0.50, 1.00}. κ is a nominal fractional SD increase. #18's fixed forecast still adds ln 1.25 regardless of κ.
  - **T-874** uses `f = 1 + κ·d` after every forecast with disruption d (0–3), with κ ∈ {0, 0.05, 0.10, 0.20, 0.40} per step. Report overlap counts.
  - Depth and pitch are unchanged.
- **Replicates.** There are 200 per nonzero size. Draws come from `numpy.random.default_rng([design_id, r])`, with design_id 13, 18 or 874 and r = 1–200. They are taken per cue in deployment order, then fifth-click order, then CSV-row order. The same draws are reused across sizes. Each design's internal null seeds stay unchanged. Size 0 is the unaltered data, run once, and must reproduce the published scores.

## Decision rules (as each design froze them)

- **#13.** It counts as a pass if all of these hold:
  - at least 20 forecasts per tempo overall and at least 4 dates with both tempos, with all dates scored;
  - an equal-date mean absolute error saving of at least 1°;
  - a positive slow coefficient in every primary leave-date-out fold;
  - a positive saving after deleting and refitting each date;
  - a shift upper tail of at most .05. Use 999 cyclic shifts within each tag (seed 0), counting shifted savings ≥ observed − 1e−10 with the plus-one correction;
  - a positive saving after refitting on the settled forecasts alone.

  The alternate-instrument condition is omitted, because those tags are not among our inputs. #13 pass rates are therefore upper bounds for a relaxed rule.
- **#18.** It counts as a pass if all of these hold:
  - support of at least 20 fast cues across at least 4 dates and at least 20 slower cues;
  - valid readings at all three shifts;
  - training on all retained rows;
  - an equal-date, fast-only, fixed-rule gain in squared log error of at least 0.01;
  - a positive gain after deleting and refitting each date, including dates without fast cues;
  - a primary block-rotation tail of at most 0.05 (9,999 draws, seed 20261220, as `acceleration.rotations`);
  - a positive gain on isolated fast rows, on fast rows with no prior rise over 25%, and on fast rows with all gaps ≥ 15 ms, each using the primary predictions;
  - a positive gain after refitting at the −5 and +5 sample shifts on the same injected series.
- **T-874.** Use the script and plan at `f51ccb34`. It counts as a pass if:
  - at least 40 disrupted forecasts on each of at least 4 dates;
  - six folds and seven-date weighting;
  - relative gain of at least 2%;
  - at least 5 of 6 positive fold slopes;
  - rotation tail of at most 0.05;
  - a positive gain without 2015-03-02;
  - a placebo relative gain below 2% and below the real relative gain, both refitted on their common eligible rows.

## Outputs

For each design and size, report:

- the pass rate with a Wilson 95% interval;
- the pass rate of each criterion, to show which one blocks detection;
- the realized mean change in the target on cue forecasts (injected minus original), and for T-874 by disruption level including d = 0, together with signed realized turn changes for #13.

The scales are:

- the original median 10 s turn over #13 forecasts;
- for activity, the median absolute difference between consecutive non-overlapping same-tag log-SD targets in each activity design.

Report the first size whose pass rate reaches 0.80 (DE80), or "not reached", and keep non-monotone results.

## Interpretation fixed in advance

Report DE80 and the realized change at DE80 as ratios of the design's own scale, descriptively. Call a design **blind on these data** if its DE80 is not reached or its realized change at DE80 exceeds that scale. Call it **sensitive** if the realized change at DE80 is at most half the scale. Otherwise call it **moderately sensitive**.

Pass rates are conditional on these recordings and the injection assumptions. They bound only responses of the injected form: immediate within the window, monotone and the same for every cue. They cannot exclude delayed, brief, caller-specific or direction-reversing responses. They establish neither biological plausibility nor the absence of real responses. A failure of a design that is sensitive here is evidence against responses of that form and size. A failure of a blind design is not.

## What was already seen

All three designs' published results on these data are known. Claude wrote T-874. Codex reviewed a draft of this plan, and its corrections (the #18 subset and shift checks, the Rodrigues rotation, replicate seeds and the scale definitions) are included before freezing. No injected series or replicate scores have been computed.

## Inputs

The S01 dialogue CSV and the seven primary S06 v2 `prh10.mat` files, checked against [inputs.sha256](inputs.sha256). The design scripts are used unchanged and imported from the branch's `experiments/` directory. T-874's script and plan come from [#874](https://github.com/DenisSergeevitch/whales2human/pull/874) at `f51ccb34` and are copied unchanged.
