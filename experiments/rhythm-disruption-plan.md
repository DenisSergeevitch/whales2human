# Plan · Does a break in the incoming rhythm raise the wearer's activity?

@felixjkee with Claude (Opus 5.5) and OpenAI Codex (gpt-6.3-astra). This plan was written before any movement data for this question was opened. **Exploratory**: it uses the seven S01 development dates, and [#18](https://github.com/DenisSergeevitch/whales2human/pull/18) already published activity outcomes on the same tags. No spent date is used. It follows [T-835](https://github.com/DenisSergeevitch/whales2human/pull/835), which found that a binary tempo cue almost never differed from the incoming call before it. This cue was chosen because it does differ.

## Question and rival

- **Acoustic distinction.** Code the four gaps of an incoming opening as three successive changes, each shorter (< −10 ms), stable (within ±10 ms) or longer (> +10 ms). This is the opening's contour. **Disruption** is the number of the three positions whose code differs from the contour of the preceding incoming opening (0–3).
- **Prediction.** Greater disruption predicts greater activity in the tag wearer over the following seconds. This holds beyond the wearer's own earlier activity, posture and calling context, and beyond the previous incoming contour.
- **Strongest rival.** A shared state, such as excited socializing, both varies the rhythm and raises activity, so disruption would mark the situation rather than cause a response. The rival predicts that disruption "forecasts" activity **before** the call as well as after it.

## Who qualifies

- **Dates and tags.** One primary tag per development date: 106a, 114b, 119a, 061b, 078a, 085a, 090a, as in #18. The suspected release times come from `acceleration.py`.
- **Caller.** Any non-wearer local role (`Whale` ≠ 1). **Recipient.** The wearer (role 1). Roles are local, and the wearer's hearing is assumed.
- **Current opening.** A non-wearer S01 call with at least five clicks and all four opening gaps of at least 15 ms. No other annotated click may fall within 5 ms of any of its five clicks, counting marks from 0.5 s before its first click through its fifth (the #18 conflict rule). It must not be a possible copy of an earlier opening on the tag (the #18 copy rule). There is no thinning: every qualifying opening is a forecast.
- **Previous opening.** The latest other non-wearer opening in the same `REC` that passes the same acoustic rules. Its fifth click must fall strictly before the current first click and at most 10 s before it. It must not be a possible copy of the current opening. A forecast without one abstains.
- **Movement coverage.** Use the #18 `measurements` (acceleration magnitude, depth, pitch at 10 Hz, cut 30 s before release). Every window below must lie inside the record. Otherwise the forecast is excluded and counted.

## Prediction time, target and baseline

Indices are `first = int(10·t1)` and `fifth = int(10·t5)`. The forecast is issued at click five.

- **Target.** Use #18's target: the natural log of the standard deviation of acceleration magnitude over samples `[fifth+10, fifth+110)`, that is seconds 1–11 after click five.
- **Baseline H.** The #18 predictors: log activity in `[first−210, first−110)` and `[first−110, first−10)`, mean depth and pitch over the two 5 s halves of `[first−110, first−10)` (erratum, see below), and the counts of wearer and non-wearer starts between 21 s and 1 s before the first click. We add five more:
  - log activity in `[first−10, fifth)` (movement through issue, at least 5 samples, otherwise excluded);
  - the three previous contour codes (−1, 0, +1);
  - log current and previous opening span (first to fifth click);
  - log of the delay from the previous fifth click to the current first click;
  - whether the local role changed.
- **Cue model D.** H plus disruption.
- **Fit.** Ridge with penalty 10 on predictors standardized on the training rows, with an unpenalized intercept, as in `acceleration.predict`. Leave one fold out. The folds are the dates, except that 078a and 085a are held out **together** (same wearer, S01/S19A IDN 5151), which gives six folds. Scores are averaged within each date, then equally across the seven dates.

## Score, controls and decision

- **Gain** G = MSE(H) − MSE(D), with dates weighted equally. **Relative gain** = G / MSE(H).
- **Conditional rotation.** Within each stratum of date × previous contour × role change, shift the current contours circularly in time order. Recompute disruption, refit D and repeat 999 times with `numpy.random.default_rng(0)`. The tail is (1 + number of draws with G ≥ observed) / 1000.
- **Pre-onset placebo.** Move both indices back by `s = (fifth − first) + 120` samples. The placebo fifth click then falls 12 s before the real first click, and the placebo target is exactly `[first−110, first−10)`, the 10 s ending 1 s before the call. Compute every movement predictor from the shifted indices and leave the acoustic and context predictors unchanged. Placebo coverage is checked separately: a forecast that lacks placebo coverage is still scored on the real target. Report the placebo G and relative gain on the forecasts that have both.
- **Sensitivities**, reported only: the previous opening from the same local role; non-overlapping forecasts (keep a forecast only if its fifth click is at least 11 s after the last kept one, in time order per tag); omitting 2015-03-02; and the fitted disruption slope per fold.

**Supported, as an exploratory candidate,** only if all of the following hold:

1. the relative gain is at least **2%**;
2. the slope is positive in at least 5 of 6 folds;
3. the conditional rotation tail is at most **0.05**;
4. G stays positive after omitting 2015-03-02;
5. the placebo relative gain is below 2% and below the real relative gain.

**Failed** if G ≤ 0 or the slope is negative in most folds. **Inconclusive** otherwise. Before scoring, the design also needs at least 40 forecasts with disruption > 0 on at least 4 dates. Otherwise it is an identification gap.

## What was already seen

A Codex scouting run counted eligible pairs and disruption from S01 alone (870 pairs, 626 with disruption > 0; per date 23, 11, 25, 322, 63, 103, 79) without opening any movement file. Claude ran #13 and #18 code earlier in this session for T-835. #18's published activity results on these tags are known. No model with disruption, or any target for these forecasts, has been computed.

## Erratum before scoring

The frozen text at `10daa623` described the #18 posture predictors as the two halves of the last 5 s before `first−10`. The #18 code (`acceleration.window`) uses the two 5 s halves of the 10 s `[first−110, first−10)`. We follow #18, as the plan intended. This correction was made before any target or model was computed.

## Inputs

The S01 dialogue CSV and the seven primary S06 v2 `prh10.mat` files, checked against [inputs.sha256](inputs.sha256). Raw files stay outside the checkout.
