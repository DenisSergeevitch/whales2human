# T-NEW · Does anything the other voices click predict when the tag wearer calls next? (plan)

Owner: @maxoon-netizen. Agent: Claude Code (Opus 5.5), run autonomously under the repository's [`$autoresearch`](../.agents/skills/autoresearch/SKILL.md) skill. **This file is the frozen plan. It is committed before any outcome is scored.** Later changes go in a dated *Revisions* section below and never overwrite this text.

## Why this test

More than twenty single-cue listener forecasts on the Dominica annotations have failed or stayed inconclusive. They include tempo ([T-34](../theories/failed/listener-tempo.md), T-269, T-473), coda type ([T-135](../theories/failed/type-switch.md), T-317), count copying ([T-15](../theories/failed/count-copy.md)), identity codas ([T-189](../theories/failed/identity-reply.md)) and turn length ([T-161](../theories/failed/turn-length.md)). Each tested **one** cue against **one** target. A failure of each cue does not show that the other voices carry *no* usable information. This test asks the omnibus question first, in the style of Granger causality for point processes. Given the wearer's own calling history, does **anything** in the other voices' recent codas improve a forecast of when the wearer starts its next coda? The nested models then locate where any gain sits: slow shared calling rate, fine turn timing or the form of the clicks.

If the omnibus gain is absent, that bounds every single-cue test on these annotations at once. If it is present, the decomposition shows whether the clicks' **form** adds anything beyond **when** the other voice called.

## Data (decided before scoring)

- [S19A](../SOURCES.md#s19a-retagged-deployment) retagged table, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Columns used: `Tag`, `REC`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Duration` (only when the stored gaps are incomplete), `Focal`. `Whale`, `Name`, `IDN`, pair and history fields are **not** used.
- **Development dates (primary score):** the seven S01 development dates and 13 tags listed in [experiments/README.md](README.md#which-recordings-count): sw106a/b (2014-04-16), sw114a/b (2014-04-24), sw119a/b (2014-04-29), sw061b (2015-03-02), sw078a/b/c (2015-03-19), sw085a (2015-03-26), sw090a/b (2015-03-31).
- **Secondary score (reused dates, not confirmation):** the six already-scored later dates (sw091a/b, sw097a, sw100a/b, sw115b, sw133a, sw134a) and sw103a (2016-04-12, used before in T-37 and T-13). sw133b is excluded because its `Focal` is blank. These dates were previously spent on other questions. They are out of sample for **this** model, which is fitted only on the development dates. They cannot independently replicate anything.
- Data examined before this plan: per-tag row counts, `Focal` coverage per tag and dates. No inter-coda gaps or outcomes were computed.

## Units, roles and the forecast

- **Wearer (B):** `Focal == 1` codas on a tag. **Other voices (A):** `Focal == 0` codas on the same tag and `REC`. A pools every non-focal voice. It is not one identified whale. Focal assignment is the source authors' and is not re-verified here (see limits).
- Coda start = `TsTo`. Coda end = start + sum of the first `nClicks − 1` stored gaps. If fewer than `nClicks − 1` positive gaps are stored, end = start + `Duration`.
- **Opportunity (one wearer gap):** consecutive wearer codas B₍ₖ₋₁₎, Bₖ in the same tag and `REC`, ordered by start, with 0 < start(Bₖ) − end(B₍ₖ₋₁₎) ≤ 30 s.
- **Discrete-time hazard.** The gap is cut into 0.25 s bins from end(B₍ₖ₋₁₎). The outcome in a bin is 1 if Bₖ starts in it. Bins up to and including that one are scored, with each bin's prediction made at the bin's start time *t* using only codas that **started before t**.
- **Conditioning (coverage).** Opportunities are conditional on the next annotated wearer coda occurring within 30 s. No gap is treated as silence beyond that. An unannotated wearer coda inside a gap would corrupt the outcome. An unannotated A coda only removes information, which is conservative.

## Nested models (logistic regression on bins)

| Model | Adds |
| --- | --- |
| M0 wearer history and shared clock | Six piecewise-constant hazard levels for the time since end(B₍ₖ₋₁₎) (0–0.5, 0.5–1, 1–2, 2–4, 4–8, 8–30 s). log nClicks and log duration of B₍ₖ₋₁₎. log of the previous wearer gap, with a missing flag. log(1 + wearer codas started in the last 60 s). |
| M1 + slow shared state | log(1 + A codas started in the last 30 s). A flag for no A coda in the last 30 s. |
| M2 + fine turn timing | Whether an A coda is in progress at *t*. Four indicators for the end of the latest finished A coda at 0–1, 1–2, 2–4 or 4–8 s before *t*. |
| M3 + click form | log nClicks and log duration of the latest finished A coda within 30 s, set to 0 when none. |

The fit uses L2 regularisation (λ = 1 on features standardised with training-fold statistics only; intercept unpenalised) with L-BFGS. The hyperparameters are fixed here and not tuned.

## Score and split

- Leave one development date out. Fit on six dates and score the held-out date. Every tag and recording from a date stays in one fold, so simultaneous views of one exchange are never split.
- Per opportunity: held-out log-likelihood in bits, summed over its bins. Gain = LL(larger model) − LL(smaller model). **Date gain** = mean gain over that date's opportunities. **Statistic** = unweighted mean of the seven date gains.

## Comparisons and decision rule

| Question | Comparison | Null that breaks only the proposed link |
| --- | --- | --- |
| **Primary, omnibus:** do the other voices help at all? | M3 vs M0 | 200 within-REC circular shifts of the whole A stream. Each shift is an offset uniform in 25–75% of the REC span (first start to last end of any coda on that tag and REC), wrapped. A's own rhythm and recording-level rate are preserved. Its alignment with the wearer is broken. |
| Secondary: turn timing beyond shared slow state | M2 vs M1 | Same shifts |
| Secondary: **form of the clicks** beyond their timing | M3 vs M2 | 200 shuffles of (nClicks, duration) pairs among A codas within the same tag and REC. A timing is kept, form is broken. |

Each comparison is **supported (exploratory)** only if all of the following hold:

1. the statistic is > 0 and ≥ **0.02 bits per wearer gap**;
2. the date gain is positive on ≥ 5 of 7 dates;
3. the statistic exceeds the 95th percentile of its null, with each null replicate refitted under the same leave-one-date-out rule;
4. the statistic stays positive when the largest date (2015-03-02, sw061b) is dropped.

The comparison **fails** if criterion 1 or 3 fails. Otherwise it is **inconclusive**. The predicted direction is a positive omnibus gain, carried mainly by fine timing (M2 vs M1). The prediction about click form (M3 vs M2) is a positive gain.

## Strongest competing explanation

**Shared situation.** Both the wearer and other whales call more during social bouts, so any A feature tracks the wearer's rate without the wearer hearing anything. M1 absorbs a 30 s local rate, and the circular-shift null preserves recording-level rhythm. Neither excludes a common cause acting on a time scale shorter than 30 s. A positive M2 vs M1 gain would therefore show turn timing, not that hearing A causes the wearer's start. **Misattribution** is a second rival: a wearer coda mislabelled non-focal, or a cross-tag echo, would make A appear to end just before B. As a pre-specified sensitivity, the analysis is repeated after removing A codas that start within 0.5 s of any wearer coda start on the same tag.

## What will be reported

Counts at every level: dates, tags, recordings, wearer codas, A codas, eligible gaps, bins and exclusions with reasons. Also reported are per-date gains for every comparison, null percentiles, the drop-largest-date result, the sensitivity analysis, the secondary reused-date score, fitted M3 coefficients by fold and the ten wearer gaps where M3 lost most against M0 (row locators only). Anything changed after seeing outcomes is labelled post hoc.

## Independent check

A second, separately written script recounts opportunities, events and bins from the CSV without importing the first. It refits M0 and M3 with a different optimiser (Newton/IRLS rather than L-BFGS) and must reproduce the date gains to within 0.001 bits.

## Claim limit

This is an exploratory reanalysis of annotations already used by earlier tests. Biological replication needs new encounters. A timing correlation is not evidence of meaning, intent or causation. A pooled "other voices" stream is not an identified caller.

## Revisions (after the plan commit e07a46f4)

- **2026-12-21, bug fix, no effect on the primary score.** The first full run crashed in the secondary reused-date step (`dict(**...)` with tuple keys) after the primary and sensitivity scores had printed. The merge was fixed and the secondary step was rerun. No model, rule or threshold changed.
- **2026-12-21, post hoc, labelled in the results.** These were added after the sensitivity result was seen: (1) the near-start removal applied to the reused dates, and (2) `omnibus_near_onsets.py`, which describes the removed codas (offsets, shared click count, near-identical gaps). Neither changes a frozen verdict.
- **2026-12-22, after review, post hoc (`--review`).** (1) Date-resampled intervals and leave-one-date-out means; the omnibus failure is now called a failed threshold, not evidence of no gain, and the form claim is limited to gains of 0.02 bits or more in this model. (2) The planned near-start removal selects codas by the outcome; control removal windows and random removals were added, and they show it does not isolate overlap. (3) A nested past-only test adds one feature, "another voice started in the last 0.5 s" (control: 4.0–4.5 s), to M1. The frozen models, rules and verdicts are unchanged; the two new features are not used by M0–M3.
