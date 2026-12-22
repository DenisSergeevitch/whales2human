# T-NEW · Does anything in the coda a wearer just heard predict what it clicks next? (plan)

Owner: @maxoon-netizen. Agent: Claude Code (Opus 5.5), run autonomously under the repository's [`$autoresearch`](../.agents/skills/autoresearch/SKILL.md) skill. **Frozen plan, committed before any outcome is scored.** Later changes go in a dated *Revisions* section and never overwrite this text.

## Why this test

[T-866](https://github.com/DenisSergeevitch/whales2human/pull/866) found that the other voices' codas did not improve a forecast of **when** the tag wearer calls next. This test asks the complementary omnibus question: does the latest complete coda from another voice improve a forecast of **what** the wearer clicks next, measured as the click count of its next coda, beyond the wearer's own history? Narrow copying rules have failed before: [T-15](../theories/failed/count-copy.md) on count copying, [T-135](../theories/failed/type-switch.md) on type switches and T-317 on type copying. They each tested one fixed rule. This test lets a model use any pattern in the heard coda, for example copying, avoiding or a regular transition. If even that fails, the narrow failures are bounded together. If it succeeds, a **placebo** checks the strongest rival: shared repertoire or bout state.

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Columns: `Tag`, `REC`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Duration` (only for incomplete gap vectors) and `Focal`. Roles, dates and exclusions are exactly as in T-866.
- **Primary:** the 7 development dates (13 tags), with one date left out per fold. **Secondary, reused dates, not confirmation:** the six spent later dates and sw103a, fitted on all development dates and scored once. sw133b is excluded because `Focal` is blank.
- **Data examined before this plan:** T-866 inspected the same tags for wearer *timing* and the near-start diagnostic, which compared other-voice and wearer click counts at near-simultaneous starts (204 of 358 shared a count). No forecast of the wearer's next click count has been fitted or scored. Because that diagnostic was seen, this test is **exploratory**.

## Opportunity and target

- **Opportunity:** a wearer coda Bₖ in the same tag and `REC` as the preceding wearer coda B₍ₖ₋₁₎, with 0 < start(Bₖ) − end(B₍ₖ₋₁₎) ≤ 30 s. These are the same eligible gaps as T-866.
- **Prediction time:** start(Bₖ).
- **Cue:** the latest other-voice coda that **ended** before start(Bₖ) and after end(B₍ₖ₋₁₎), so the wearer could have heard it all since its own last call. Opportunities without such a coda are kept and flagged as "no cue". The same flag appears in every model.
- **Target:** the click-count class of Bₖ: ≤3, 4, 5, 6, 7 or ≥8 (6 classes, fixed here).

## Models (multinomial logistic, L2 λ = 1 on standardised features, intercepts unpenalised, L-BFGS)

| Model | Features |
| --- | --- |
| M0 wearer history | One-hot class of B₍ₖ₋₁₎, one-hot class of B₍ₖ₋₂₎ (same REC, plus a missing flag), log gap before Bₖ, log duration of B₍ₖ₋₁₎ |
| M1 + shared slow state | log(1 + other-voice codas started in the 60 s before start(Bₖ)), the no-cue flag |
| M2 + heard coda | One-hot class of the cue coda, its log duration, whether its class equals B₍ₖ₋₁₎'s class, log time from its end to start(Bₖ) |
| P placebo | M1 plus the same features computed from the **next** other-voice coda that starts after start(Bₖ) within 30 s. The wearer cannot have heard it at prediction time. A no-cue flag applies when none exists. |

## Score, comparisons and decision rule

The score is held-out log-likelihood in bits per wearer coda. Date gain is the mean gain over that date's opportunities. The statistic is the unweighted mean of the 7 date gains.

| Question | Comparison | Null |
| --- | --- | --- |
| **Primary:** does the heard coda tell us what the wearer clicks next? | M2 vs M1 | 200 within-REC circular shifts of the whole other-voice stream (offset 25–75% of the REC span), refitted each time |
| Omnibus | M2 vs M0 | same shifts |
| Rival: shared repertoire or bout state | P vs M1, compared with M2 vs M1 | — |

The primary comparison is **supported (exploratory)** only if all of these hold:

1. statistic ≥ 0.02 bits per wearer coda;
2. ≥ 5 of 7 dates positive;
3. statistic above the null 95th percentile;
4. positive without the largest date (2015-03-02);
5. statistic greater than the placebo gain (P − M1).

The comparison **fails** if 1 or 3 fails. If 1–4 pass but 5 fails, the verdict is **explained by shared state**. Any other combination is **inconclusive**. The predicted direction is a positive gain carried by count matching.

## Sensitivity (pre-specified)

Exclude cues whose gaps are all within 10 ms of B₍ₖ₋₁₎ or Bₖ with the same click count (possible double credit). Exclude cues that started within 0.5 s of start(B₍ₖ₋₁₎) (the T-866 overlap set). Rescore the primary without null replicates.

## Reporting

Report counts (opportunities, with and without cue, exclusions) and the class distribution. Report per-date gains for M2−M1, M2−M0 and P−M1, null percentiles, the drop-largest result, the sensitivity and secondary scores. Report a 6×6 table of cue class against Bₖ class beside B₍ₖ₋₁₎ class against Bₖ class (development dates). Report the ten opportunities where M2 lost most to M1, as S19A rows. An independent checker recounts opportunities, cues and classes with plain loops, refits by Newton's method, and must match date gains within 0.001 bits.

## Claim limit

This is an exploratory reanalysis of reused annotations. Click count is a coarse view of coda type. A pooled "other voice" is not an identified caller. Hearing is assumed from a coda having ended before the wearer started. Travel time is unknown.

## Revisions (after the plan commit 688f4056)

- **Implementation detail, disclosed:** both scripts use a reference-class parameterisation (class ≤3 fixed at zero) and a 1e-3 penalty on the intercepts for numerical stability when a class is rare in a training fold. The plan said "unpenalised". The penalty was set before the first score. Everything else is as written.
- **Checker fix:** the first checker run used full Newton steps, which diverged on six folds. It now halves steps on the penalised objective. Only the checker changed. Afterwards it matched every date gain within 0.0005 bits.
- **Post hoc, labelled in the results:** `--lam 10/100/1000` reruns, added after the first score showed large losses, to ask whether the failure was only overfitting. They do not change the frozen verdict.
- **2026-12-22, after review, post hoc:** the plan did not exclude wearer codas credited `Focal = 1` on two tags of the same date, as [Which recordings count](README.md#which-recordings-count) requires for wearer studies. `--drop-disputed` drops those targets (equal click count, every gap within 2 ms on another tag that day): 76 development targets and 16 reused. Heard coda −0.135, placebo −0.152, share 0.945. The verdict still fails. The original 991-target scores are kept as the frozen result. Result-page wording was also narrowed: "ruled out any learnable relationship" became "this model found no gain of 0.02 bits", and the placebo reading now names the other whale responding to the wearer as an alternative to shared repertoire or bout state.
