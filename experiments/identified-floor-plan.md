# Does an identified listener go quiet while another whale keeps calling?

Frozen before any outcome of this question was computed. Owner @lemonleks. Agent: omp with Claude Opus 5.5 as orchestrator and separate subagents for the analysis script and the independent recount. Track: `[NEW]`, a challenge to [T-255 floor holding](https://github.com/DenisSergeevitch/whales2human/pull/255). Analysis: `identified_floor.py`. Independent recount: `identified_floor_check.py`, written from this plan alone.

## Why this test

T-255 reported that a caller's number of codas in the previous 30 s predicts that **no other role** starts a coda in the next 10 s (S01 shuffled p = 0.005, transfer +0.00256 on 2 of 3 new dates). Its "others" pool every role, and most cues come from the tag wearer. Two explanations predict different outcomes.

- **Response (floor holding).** A listener holds back while another whale keeps calling. The effect should appear when the **listener is the tag wearer**. The wearer is the one animal whose own codas are loud and reliably attributed on its own tag. Its silence is therefore observed, not inferred from missing marks.
- **Coverage or masking.** Runs of the wearer's loud codas mask distant voices, or a run marks a period when the other whales are out of range of the tag. Then the effect appears only when the wearer is the **caller** and the pooled non-wearers are the "listeners". It should vanish for a wearer listening to a non-wearer.

## Data

- **Primary table.** [S19A](../SOURCES.md#s19a-retagged-deployment) `dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. In every row with a `Focal` value, `Focal = 1` exactly when `Whale = 1`. The wearer is role 1. Roles 2 and higher are local labels within a REC and are not identified animals.
- **One tag per date.** Among tags with at least one focal coda, the tag with the most rows. Dates come from this fixed tag list, not from the mixed-language `Date` strings.
  - Development, the seven [S01 development dates](README.md#which-recordings-count): sw106a 2014-04-16, sw114b 2014-04-24, sw119a 2014-04-29, sw061b 2015-03-02, sw078a 2015-03-19, sw085a 2015-03-26, sw090a 2015-03-31.
  - Confirmation, the seven other S19A dates: sw091b 2015-04-01, sw097a 2015-04-07, sw100b 2015-04-10, sw103a 2016-04-12, sw115b 2016-04-24, sw133a 2016-05-12 (sw133b has no focal codas), sw134a 2016-05-13.
- **Second confirmation table.** [S04](../SOURCES.md#s04-may-recordings) first worksheets, one tag per date as in T-255: sw140b (2018-05-20, files 7, 8, 11, 12, 13, 14, 25, 28, 30, 31, 33, 36, 38) and sw143a (2018-05-23, files 1 through 9). Exclude sw140b 19, 21 and 26 (overlapping views) and 27 (W03 acoustic reassessment). Skip any file whose `Focal` column contains a value other than 0 or 1, and report it. Each file is one REC. A coda's clicks are the numeric cells from column five onward, its start is the first click and its gaps are the differences. Sort each file by start. `Focal = 1` is the wearer. `Focal = 0` pools all other voices into a single role, so in S04 the "caller" in direction D1 is the pooled non-wearer voices. Checksums from [inputs.sha256](inputs.sha256).
- **Already examined.** The tag inventory above (rows, focal counts, role counts, dates and RECs per tag), the S04 worksheet layout and checksums, and T-255's published results and code. I computed no outcome for this question in either direction. T-255 already scored the pooled direction on the S01 versions of these recordings, on sw103a and on both S04 dates. **No encounter is unseen.** The confirmation set tests a new direction on reused recordings. It is a reanalysis, not biological replication.

## Definitions

Within one REC, a coda starts at `TsTo` (S19A) or its first click (S04). Its gaps are `ICI1` … `ICI(n−1)`, its duration is their sum and its end is start + duration. Every annotated coda counts as a start for history and outcomes. Only cues must be valid: at least three clicks and every gap in (0, 1.0] s.

**D1, primary: the identified wearer listens.**

- Cue coda: a valid coda by a non-wearer role `C`.
- Excluded in this order and counted: invalid; **wearer busy** (a wearer coda starts in [cue start, cue end] or is still going at cue end); **no coverage** (cue end + 10 s is later than the last annotated start in the REC).
- Outcome: `y = 1` if no wearer coda starts in (cue end, cue end + 10 s].
- Cue feature: the number of codas by role `C` that started in [cue start − 30 s, cue start).
- Baseline: ln(1 + seconds from the wearer's latest earlier start to cue start, capped at 60; 60 if none), wearer starts in [cue start − 30, cue start), starts by third roles (neither the wearer nor `C`) in the same 30 s, ln(cue duration), and five click-count classes (≤3, 4, 5, 6–9, ≥10).

**D2, mirror: the wearer calls and pooled non-wearers listen.** This is T-255 restricted to wearer cues.

- Cue coda: a valid wearer coda. Busy if any non-wearer coda starts in [cue start, cue end] or is still going at cue end. Same coverage rule.
- Outcome: `y = 1` if no non-wearer coda starts in (cue end, cue end + 10 s].
- Cue feature: wearer starts in [cue start − 30, cue start).
- Baseline: ln(1 + seconds since the latest earlier non-wearer start, cap 60), non-wearer starts in the previous 30 s, ln(duration) and the five classes. No third-role term.

## Model, score and split

- Ridge logistic regression, penalty 1.0 on features standardized on the training rows, intercept unpenalized (Newton steps, as in T-255). Baseline model versus baseline plus the cue. Score: Brier.
- **Development.** Leave one development date out. Date gain = baseline Brier − cue Brier on the held-out date. Primary statistic: the equal-date mean gain. Pooled coefficient: the cue's coefficient fitted on all development rows.
- **Shuffled control.** Permute the cue within date and click-count class 1,000 times, seed 20261220, and recompute the equal-date gain. p = (1 + shuffles with gain ≥ observed) / 1,001.
- **Uncertainty.** Per-date gains, the range after dropping each date, and a whole-date bootstrap 95% interval (2,000 resamples, seed 20261220). Codas are never treated as independent trials.
- **Confirmation, scored once.** Fit both models on all development rows of that direction. Score each confirmation date with at least 10 eligible cues. Report the equal-date gain, positive dates and a within-date, within-class shuffle p (1,000, same seed) using the frozen fits.

## Decision, frozen

Two directions are tested, so each uses α = 0.025.

- **Development candidate:** equal-date gain > 0, positive on at least 5 of 7 dates, shuffle p ≤ 0.025 and pooled coefficient > 0. **Fail:** gain ≤ 0 or coefficient ≤ 0. Otherwise **inconclusive**.
- **Confirmation passes:** equal-date gain > 0, positive on more than half of the scorable dates and shuffle p ≤ 0.025. Confirmation is scored for both directions whatever the development verdict.
- **Interpretation.**
  - D1 candidate and confirmed: floor holding survives for an identified listener. Open a current theory.
  - D1 fails while D2 is a candidate or confirmed: coverage or masking explains T-255 at least as well. Floor holding is not shown for an identified listener.
  - Both fail: retire floor holding on this table.
  - Anything else: inconclusive, stated by direction.
- **Power, outcome-blind, computed and committed before scoring.** On each direction's development rows, simulate `y` from a logistic model with only the standardized cue, the intercept set so the mean probability is 0.5, and odds ratios 1.0, 1.5 and 2.0 per SD of the cue. 100 simulations each, 200 shuffles each. Report the share meeting the development candidate rule.

## Reported but not decisive

- Counts at each level: dates, RECs, codas, exclusions by reason, eligible cues and outcome balance per date.
- Counterexamples: D1 cues in the top tenth of the cue feature where the wearer started within 10 s, with S19A row numbers (header = row 1).
- Sensitivities, each labelled post hoc if added later: (s1) require 30 s of annotated span before the cue in its REC; (s2) the other tag on paired development dates (sw106b, sw119b, sw090b, and sw078c for 2015-03-19); (s3) the D1 caller counted as all non-wearer roles pooled, matching the S04 pooling.

## What the test cannot exclude

Roles 2 and higher may merge or split animals. Partial annotation cannot prove that a non-wearer was silent; it can for the wearer only as far as the annotators marked every wearer coda. A recorder hearing a run does not show the wearer heard it. A shared change of state that the wearer's own 30 s history does not capture remains possible. No intent, meaning or translation is inferred from timing.
