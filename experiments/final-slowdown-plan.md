# T-NEW · Does a slower last click invite another whale to start?

Frozen before any outcome of this question was computed. Owner @yesetsissenov. Agent: Claude Code (Opus 5.5).

## Question and rival explanations

[W01](../discoveries/closing.md) shows that a long gap near the end of a coda forecasts that the *caller* is about to stop. If that slowdown is also a turn-yielding cue, then **another voice** should start its next coda sooner after a coda that slows down at the end than after a coda of the same length and click count that does not.

- **Cue explanation.** The final slowdown carries information to the listener. Adding it to a forecast of "another voice starts within 2 s" lowers Brier error, with a positive coefficient.
- **Rival: shared situation and type.** The other voice's timing follows its own recent rhythm, the general activity level and the coda type. The slowdown adds nothing once those are known. A second rival is that a slowdown marks the end of the caller's run, and others simply fill silence. This PR cannot separate that rival from a cue (see limits).

## Definitions

- **Data.** [S01](../SOURCES.md#s01-dominica-dialogues) pinned dialogue CSV, SHA-256 checked. One tag per date, the tag with the most annotated rows (inventory only, decided before scoring): development `sw106a sw114b sw119a sw061b sw078a sw085a sw090a` (the seven dates in [experiments/README](README.md#which-recordings-count)); later, already-spent dates `sw091b sw097a sw100b sw115b sw133b sw134a`.
- **Unit.** A cue coda C by local role r inside one `REC` file. Roles are local to the file. A role label is not an identified animal.
- **Acoustic distinction.** For C with at least 4 clicks, `s = ln(last ICI / median(all earlier ICIs))`.
- **Prediction time.** The last click of C, `TsTo + Duration`.
- **Outcome.** Any coda by a different role in the same REC starts in `(end, end + 2.0 s]`.
- **Eligibility.** nClicks ≥ 4, all ICIs in (0, 1.0] s. Abstain if any other-role coda starts in `[start of C, end of C]` (a response already under way) or is still in progress at the end of C. Abstain if `end + 2.0 s` is later than the last annotated onset in that REC (no annotation coverage).
- **Baseline features** (known at prediction time): ln(1 + seconds since the latest other-role onset, capped at 60, 60 if none), number of other-role onsets in the previous 30 s, number of the caller's own onsets in the previous 30 s, ln(Duration of C), indicators for nClicks = 4, 5, 6–9, ≥10.
- **Augmented model.** Baseline features plus `s`.
- **Model.** Logistic regression with ridge penalty 1.0 on standardized features (intercept unpenalized), fitted by Newton iterations. Standardization uses training rows only.

## Score, split and decision

- **Primary.** Leave one development date out: fit on six dates, score the seventh. Brier gain = baseline Brier − augmented Brier, each date weighted equally.
- **Control that breaks the link.** Permute `s` within (date, nClicks class) 200 times with fixed seed 20261220, refit and rescore. This keeps the distribution of slowdowns and types but removes their pairing with the moment.
- **Support** if the equal-date gain is > 0, at least 5 of 7 dates have a positive gain, the gain exceeds the 95th percentile of the permuted gains, and the pooled coefficient on `s` is positive.
- **Fail** if the equal-date gain is ≤ 0 or the pooled coefficient on `s` is ≤ 0.
- **Inconclusive** otherwise.
- **Uncertainty.** Per-date gains, drop-each-date equal-date gain, and the permutation distribution. Codas within a date are not treated as independent.
- **Later dates.** Freeze the rule fitted on all seven development dates and score the six later dates once. These dates have been scored by other studies for other questions, so this is a reuse check, not an unseen test.
- **Prespecified sensitivity (no rescue).** Horizons 1.0 s and 4.0 s. Excluding cue codas where the caller's own next coda starts within 2 s is a retrospective check only, since it uses the future.

## Data already examined

I listed tags, row counts and local role labels per tag. I read other PRs on reply timing (#138, #178), ending silence (#149, #222) and duration matching (#177). None reported this outcome against the final slowdown. I have not computed any outcome for this question.
