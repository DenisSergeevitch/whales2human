# Plan: does a rare coda predict that the listener turns?

Frozen before any heading value was aligned to a coda. Exploratory with respect to the data: other contributors have scored these recordings for other cues and outcomes. I have seen row counts per tag and the value ranges of the sensor variables, but no heading change near any coda.

## Question

An orienting response is a common reaction to an unexpected sound. If a sperm whale hears another whale produce a coda with an unusual number of clicks, does the listener turn more in the next 20 s than its own recent turning and posture predict?

- **Acoustic distinction (cue).** The click-count rarity of another voice's coda: `r = -ln((n_k + 1) / (N + 40))`. Here `n_k` counts non-wearer codas (role ≥ 2) with the same click count in the whole S01 dialogue file on the **training dates only**, `N` is their total and 40 is a fixed number of click-count bins. Rarity is recomputed inside every fold.
- **Caller.** Any voice with local role ≥ 2 on a tag (not the wearer). A role number is local to a recording.
- **Recipient.** The tag wearer (role 1), whose heading the tag measures. A coda annotated on the wearer's tag reached the tag. That does not prove the wearer attended to it.
- **Prediction time t0.** The time of the cue coda's last click, `TsTo + sum(ICIs)`, on the tag clock. All features use sensor samples with index `floor(t * fs) ≤ floor(t0 * fs)` and annotated codas whose last click is at or before t0.
- **Behavior and horizon.** Total absolute heading change over (t0, t0 + 20 s]. Heading is sampled at indices `floor((t0 + j) * fs)` for j = 0..20. The turning amount is the sum of |wrapped differences| in degrees. Outcome `y = ln(1 + turn)`.
- **Expected direction.** A positive coefficient on rarity: rarer codas precede more turning.

## Data

- [S01](../SOURCES.md#s01-dominica-dialogues) `sperm-whale-dialogues.csv` gives codas, local roles and tag-clock times. `DominicaCodas.csv` gives the date. The two are joined through `codaNUM2018` in [S19A](../SOURCES.md#s19a-dominica-retagged-ipis) (`REC`, `TsTo` rounded to 1 ms). Each tag's date is the unanimous `Date` of its joined codas. A tag without a joined date is excluded.
- [S06](../SOURCES.md#s06-depth-and-posture) Jacobs et al. v2 `prh` files: `head`, `pitch` and `p` at the file's `fs` (10 or 12.5 Hz). Sensor files available locally: 106a, 106b, 119a, 119b, 078a, 078b, 078c, 090a, 090b, 091a, 091b, 100a, 100b, 133a, 133b. Annotated tags without a local sensor file (061b, 085a, 114a, 114b, 097a, 115b, 134a; download returned HTTP 403) are reported as excluded. Every file is checked against the repository SHA-256 manifests.
- **Development dates** (from the experiments README): 2014-04-16, 2014-04-24, 2014-04-29, 2015-03-02, 2015-03-19, 2015-03-26, 2015-03-31. **Later dates**: 2015-04-01 onward. The later dates were scored by others for other questions. No setting here is chosen on them.

## Who qualifies (each decided only with marks and samples available at t0)

Every non-wearer coda on an S01 tag is counted once as retained or excluded, in this order of reasons:

1. `no_sensor`: there is no local sensor file for the tag.
2. `no_date`: no joined `DominicaCodas` date.
3. `coverage`: t0 − 60 s lies before the file start, or t0 + 20 s lies after the file end or within 30 s of the known release time (release times as in `listener.py`). `head`, `pitch` and `p` must be finite on [t0 − 60, t0 + 20]. This is missing follow-up and not an outcome.
4. `duplicate`: before selection, role-1 (wearer) codas that appear on another tag of the same date are flagged on **both** tags. A duplicate has equal click count and every gap within 2 ms. A case is blocked if the cue is a flagged row, or if any flagged row ends within the history window [t0 − 60, t0]. Flagged rows are blocked whatever the window boundaries. The number of cases removed is reported.
5. `collision`: another annotated mark on the same tag (any row, any role) falls within 2 ms of one of the cue's clicks. Only marks at or before t0 count.
6. `steep`: |pitch| > 70° at any sample in [t0 − 20, t0], where heading is unstable. Only past samples are used.
7. `overlap`: an earlier retained case on the same tag has t0 within the preceding 20 s. Cases are thinned greedily in time order, so outcome windows do not overlap.

## Model and score

- **Baseline features (at or before t0):** ln(1 + turn over [t0 − 20, t0]), ln(1 + turn over [t0 − 60, t0 − 20]), depth `p` at t0, vertical speed `(p(t0) − p(t0 − 5 s)) / 5`, mean |pitch| over [t0 − 5, t0], the number of annotated wearer codas and the number of other annotated non-wearer codas ending in [t0 − 60, t0]. These counts are of annotated codas only. An empty window is not silence.
- **Cue model:** baseline + rarity.
- **Fit:** ridge regression. Features are standardized with training means and SDs. The intercept is unpenalized. The objective is `mean((y − Xb)^2) + 0.01 * ||b||^2`.
- **Score:** test MSE gain = MSE(baseline) − MSE(cue). A positive gain means rarity helped.
- **Development:** leave one development date out (train on the other development dates).
- **Confirmation (primary):** train on all development dates and score the three later dates.

## What would make the prediction fail

The hypothesis is supported only if all of these hold on the later dates:

1. the pooled MSE gain is > 0;
2. the rarity coefficient fitted on the development dates is > 0;
3. the gain is > 0 on at least 2 of the 3 later dates;
4. the pooled gain exceeds the 95th percentile of 200 placebo runs. Each run permutes rarity within each tag (seed 20261220) in both training and test data and refits.

Otherwise the result is a failed prediction. If fewer than 20 retained later cases remain, the result is inconclusive.

## Competing explanations and checks

- **Recent turning and posture** (baseline): a whale that is already turning or near the surface keeps turning.
- **Coda length, not rarity:** long codas are both rare and long. A secondary model adds ln(click count) to the baseline. It then tests whether rarity still helps.
- **Date or state marking:** #261 found that rarity can mark dates. The date-grouped split, the within-tag placebo and the date breakdown address this. A positive placebo comparison would only be "consistent with" a cue effect. It does not identify a cause.
- **Dominant group:** drop each development date from **training**, refit and rescore the later dates. Also report each later date separately.
- **Shared cue events:** a third whale's coda can appear on two tags. I report how many retained cases share a cue across tags. Dates stay grouped.

## Independent check

A second script implements the same eligibility, features, ridge objective and penalty scaling by a different code path (explicit per-sample loops; augmented least squares instead of normal equations). It must reproduce every count, and predictions and gains to within 1e-6. A self-test confirms that changing any sensor sample after t0 leaves the features unchanged. Further self-tests confirm that a flagged wearer row in the history blocks a case and that a mark after t0 cannot veto selection.

## Prior work checked

I read the snapshot of all 360 upstream PRs (open, closed and merged) and our own unsubmitted local results.

- **#261 and #262** use the same click-count rarity cue, but only for acoustic outcomes: an uncommon reply and reply latency. Neither uses movement.
- **#13, #39, #59, #60, #103 and #329** forecast the wearer's turning from other cues: opening tempo, fourth-click timing, pulse spacing, third-click gap shortening and gap order. None uses rarity or click count.
- **#90** (body-axis alignment after five clicks) and **#31 and #32** (roll) use different outcomes and cues.
- **Our local results** used vowel → vertical move, a sudden move locked to coda ends, closing distance, stay-down and rise. None pairs a novelty cue with turning.

This test therefore pairs a cue never used for movement with a turning outcome never tested with that cue.
