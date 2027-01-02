# Does the order of an intervening coda's first two gaps predict the returning role's opening?

2026-12-29 · @SeiOkami with OpenAI Codex · exploratory, reused annotations · T-1887 follow-up

In [#1887](../../theories/current/uneven-return.md), the magnitude of the spacing difference in A's opening reduced B's date-balanced error by 6.06% against its two previous openings. Reversing A's first two gaps leaves that forecast, the opening span, and the time of A's third click unchanged. A direction-specific prediction should do better with A's observed order than with the reversed order. A shared degree of unevenness can improve the unsigned forecast without B following A's order. If B keeps the order suggested by its own history, A's actual order should lose where it points the other way.

Use the same dates, views, prediction time, follow-up, two early gaps and fixed quarter step as #1887. The distinction here is the sign of the contrast, with a span- and magnitude-preserving reversal and an own-order forecast given the same magnitude. [#3773](../../theories/failed/rhythm-at-fixed-count.md) used the relative length of the middle of three gaps in fixed-count returns. [#3653](../../theories/failed/four-gap-alternation.md) predicted a different four-gap contrast. [#3059](../../theories/failed/third-click-partner-late-contour.md) predicted B's fourth versus third gap after A's third click. [#3936](../../theories/current/fresh-opening-shape.md) made its prediction after B had started. The open [#2486](https://github.com/DenisSergeevitch/whales2human/pull/2486) compares a putative addressee and bystander. [#4113](https://github.com/DenisSergeevitch/whales2human/pull/4113) uses the first gap alone. Here B's first two gaps are still in the future at prediction time.

## Eligibility and forecasts

In the pinned [S01 dialogue table](../../SOURCES.md#s01-dominica-dialogues), number data lines starting at 2. Keep every record on the seven tag prefixes below. Group by exact REC and sort by decimal TsTo in seconds, then by line. Each decision uses three consecutive marked starts B0, B1, A. All three Whale labels must be positive integers, the B values equal and A different. All three start timestamps must be unique in REC. Both adjacent start intervals must be strictly positive and at most 10 s. Each opening needs nClicks ≥ 3 and finite positive ICI1 and ICI2. A row with no valid opening stays in the timeline. The third click of B0 must be strictly before B1's start, and the third click of B1 strictly before A's start. At the third click of A, issue only if no later row has started by then, including equality. Times are from the annotations on one recorder. No clock offset, sound travel correction or use of completed A duration.

Use the next B start after the decision in the same REC, even if other labels start between decision and B. Require this B start within 5 s inclusive, unique at that time across all labels, and its opening valid by the same three-click rule. Its two gaps may extend beyond the horizon. Censor the absent, late, ambiguous or short target without substitution. Keep separate counts for no listed B in the horizon and tied or invalid first B. Starts and annotations that are absent cannot establish silence. In all analyses keep the timeline intact so masking a row never substitutes a different cue or target.

For positive gaps g1 and g2 use signed contrast s = (g2 − g1)/(g2 + g1). Positive means the second gap is longer. With H = (sB0 + sB1)/2, fix the predictions to H, recent own = (3H + sB1)/4, observed A = (3H + sA)/4, reversed A = (3H − sA)/4, and own order with cue magnitude = (3H + sign(H) × |sA|)/4. Here sign(0) = 0. The last forecast carries the cue's degree of unevenness and places the longer gap where B's recent history predicts it. Fixed weights, no fitting. Use the same observed target sB for all five. The conflict subset is fixed at decision time by H × sA < 0. On this subset own order with cue magnitude and reversed A agree. Check that swapping A's two gaps keeps eligibility and exchanges only the two A-order forecasts. Reproduce the published unsigned losses on the full parent screen before the additional exclusions, using |s| as the parent feature and (|sB0| + |sB1|)/2 as its own history. The published benchmarks are 140 issued, 90 scored, and equal-date losses 0.02722638, 0.02557674, 0.02810117 for own history, observed A and recent own.

For the signed primary analysis exclude a prediction or score if one of its four locators is line 52 or 129 from the pinned dialogue table. In sw061b002, sw061b003 and sw061b004 require B's label to be 1 because nonwearer numbers restart across conversations. Apply to actual roles as marked, without treating any label as verified identity. Report the all-parent signed screen for comparison. For the stricter guard, also require all eight used gaps ≥ 0.015 s, the target's start more than 0.020 s after the decision, and no coda in the quadruple both credited to its own wearer and linked by [T-3074](../../tools/coda-pairs.md) to a coda credited to another tag's wearer. For the last criterion read only pairs with table = dialogues, using line and other_line as locators in the same pinned file and Whale = 1 on both sides. Mask both endpoints. The two-tag screen checks conflicting credits, not dual recordings with a single credit. Report coverage and any failed gate after masking. The [known-faults ledger](../../tools/known-faults.csv) also lists a disputed fifth gap on sw119b, sw133a's different clock and the use of IPI for attribution. Neither tag nor IPI is scored. No S19A, movement data, raw audio or other encounter views enter the analysis; we make no assertion that a tag was attached.

## Decision

Measure absolute error on each return and mean error per date, then give dates with scored returns equal weight. The primary contrast is actual A versus own order with cue magnitude. Print per-date and pooled MAEs for all five predictions, case wins, ties and losses, and locators for misses. Repeat for conflicts, the all-parent sample and the stricter guard. Report leave-one-date-out minimum and maximum gain for the two order controls and H, and show separately the sample without the largest date by scored returns (date order breaks a tie). Also report the sign of the gain by date. These are sensitivity checks on reused, potentially related dates.

Require at least 30 scored returns on at least four dates and at least 10 conflicts on at least three. At sufficient support the candidate must reduce pooled MAE by at least 5% against H, recent own, reversed A and own order with cue magnitude, each with positive comparator loss. It must also have strictly lower MAE than own order with cue magnitude on the conflict subset and a positive gain against that same rival after any single date deletion. A miss retires this fixed quarter-step forecast on these rows. Insufficient support or a stricter guard with fewer than 10 conflicts on three dates or no positive conflict gain leaves a positive interpretation unresolved. Five percent reuses #1887's descriptive margin. These are descriptive thresholds, with no claim of biological power to detect a weak or rare response. An improvement limited to unsigned features would leave a direction-specific account open for other models and data.

Only a conditional estimate of a next listed opening can be studied. Published speaker codes use several acoustic and visual cues, but this score cannot verify two source paths, audibility, speaker identity, continuous coverage, or a causal response. Role repeats, shared activity and retrospective segmentation can still affect selection and errors. The next test would use an unused set of continuously recorded exchanges with measured direct paths and independently assigned callers, both cue orders on matched B histories, and coverage through the response window.

## Inputs and replay

[S01](../../SOURCES.md#s01-dominica-dialogues), Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas (2024), Project CETI and Dominica Sperm Whale Project, revision 7228c8eed2cc27ddd23b74c51aeccec9d762389e. File sperm-whale-dialogues.csv SHA-256 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2. Article CC BY 4.0, separate terms in the pinned repository unclear. Link to the input. The T-3074 link ledger tools/coda-pairs.csv at the base commit has SHA-256 61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b on LF bytes. For hashing that ledger alone normalize CRLF to LF. Verify both inputs before scoring.

| Date | Encounter | Scored tag | Recorded uses |
| --- | --- | --- | --- |
| 2014-04-16 | dm106 | sw106a | W02, F05, T-1887 |
| 2014-04-24 | dm114 | sw114b | W02, F05, T-362, T-1887 |
| 2014-04-29 | dm119 | sw119a | W02, F05, T-1887 |
| 2015-03-02 | dm061 | sw061b | W02, F05, T-1887 |
| 2015-03-19 | dm078 | sw078a | W02, F05, T-1887 |
| 2015-03-26 | dm085 | sw085a | W02, F05, T-1887 |
| 2015-03-31 | dm090 | sw090a | W02, F05, T-1887 |

Other views in the [register](../../tools/encounters.csv) share these groups and confer no independence. Published outcomes and methods were read for the proposal. The source digest was verified without scoring. No held-out groups, data request or discovery change.

Use Python 3.9+ from the repository root and pass the verified CSV saved outside the worktree as D/sperm-whale-dialogues.csv.

```sh
python -I experiments/uneven-opening-order/score.py D/sperm-whale-dialogues.csv --cases
python -I experiments/uneven-opening-order/check.py D/sperm-whale-dialogues.csv
```

An independent rational-time scan will compare the eligibility locators and recompute the dated losses and paired differences. Both scripts will leave source rows and acoustic measurements outside the project.
