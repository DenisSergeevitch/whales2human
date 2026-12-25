# T02 · Another voice's current tempo did not improve the next-opening forecast

**Verdict: failed operational forecast (exploratory), unchanged after the [review correction](#review-correction-cross-tag-focal-claims).** The corrected 54 opportunities on five dates give equal-date log-span RMSE .228978 from history vs .225440 with the incoming tempo (1.54% improvement, below the planned 5%); repeating the wearer's last span gives .191371. All five added slopes are negative and the shifted cue beats the actual one. The shape-control sensitivity also fails. The original 55-event results below are historical and include one disputed focal attribution; they are preserved for audit, not used as the corrected evidence.

Parent: [T02](../current/shared-rhythm.md), [W03](../../discoveries/paired-starts.md). This is a conditional forecast of vocal behavior, not a test of diving, reply probability or translation.

## Hypothesis and source

Sharma et al., Project CETI and the Dominica Sperm Whale Project ([S01](../../SOURCES.md#s01-dominica-dialogues), [2024 paper](https://doi.org/10.1038/s41467-024-47221-8)) documented duration matching and smooth tempo variation in coda exchanges. This motivates a harder prospective-style test: **given the wearer's prior pace, does the newest tempo of another voice predict the wearer's next opening?** We expect a *positive* added coefficient. We test a first-five-click span, which may be part of a longer coda, rather than the original paper's complete-coda duration or within-type rubato; our result does not contradict that paper.

The [frozen plan](../../experiments/tempo-pr9-plan.md) was committed locally before inspecting individual dialogue outcomes (local plan commit `1abb23126eb76cb5ce9c1114fdb9549a92b9d12a`; implementation `478bd98` before scoring). Direct clone was unavailable, so the upstream text snapshot was reconstructed with per-file blob hash checks from main `b97006fdce07f7216b0df52837241671efb828f9`; the original CSV's SHA-256 matched S01. GitHub [mirrors the frozen plan](https://github.com/hey-dmitri/whales2human/blob/a31e7f48a0c84079593184d8d90c5289d320dbbc/experiments/tempo-plan.md) as the first remote commit (published after local scoring; the only plan edit was trailing whitespace). No forecast settings changed after scoring. This uses only seven development dates, not the six spent later dates. The data are reused, so leave-date-out error is exploratory, not independent biological replication.

Role 1 denotes the recorder wearer; role 2 is a local non-focal annotation, not necessarily the same animal throughout a deployment. The original acoustic annotation method used arrival direction, inter-channel delay, spectral and pulse structure to help separate speakers. We did not reassign any waveforms, establish echo-free direct paths, identify the non-focal animal individually, measure hearing or establish recipient intent. Retain only same-REC histories and a single fixed tag per date. Independent recount found no starts within 2 ms across different REC fragments of any selected tag. The one-tag restriction prevents pooling views, but does not resolve competing focal claims; see the review correction below. Distinct dates may still involve the same animals.

## Prediction and comparison

At the fifth annotated click of the non-focal voice, predict log(seconds from click one to five) of the next observed wearer opening, conditional on that opening starting 0.25–10 s later. No other annotated start may intervene; prior wearer history and prior role-2 call must end before the cue, and no other annotated call may span its fifth click. The 0.25 s margin guards against already-started replies at the tag, not all forms of planning. Missing annotations, incomplete calls and no follow-up are abstentions; this is not a real-time response detector.

Compare persistence (last wearer opening), seven-feature ridge history model (two wearer spans, previous non-focal span, elapsed times, recent annotated activity), and the same history model plus current non-focal span. Each model uses only prior information at the fifth arrival; standardize and fit on other dates. Use equal date-weight RMSE on the log-span scale.

## Original result (before focal-claim correction)

Source CSV contains 3,840 annotated rows. 2,442 rows across 98 REC groups on the seven chosen tags remain after excluding 1,398 rows on other/spent tags. Of 939 wearer starts, 884 were not scored:

| First gate that failed | Count |
| --- | ---: |
| Target shorter than five clicks | 25 |
| Immediately preceding annotation not role 2 | 461 |
| Cue shorter than five clicks | 89 |
| Target starts outside 0.25–10 s from cue's fifth click | 170 |
| Tied starts | 3 |
| Missing two wearer and one other prior calls | 32 |
| Prior call too short, stale, or overlaps cue start | 103 |
| Tied historical starts | 1 |
| Other overlapping fifth arrival / invalid rows | 0 |
| **Scored (23 REC groups)** | **55** |

Cue-first coverage check: 827 role-2 openings with at least five clicks, 26 at end of annotated group without a next annotation, 428 next annotations not wearer, 9 next wearer calls under five clicks, 167 too early, 3 too late, 194 passing sequence/time (55 ultimately scored after the history/ambiguity gates). These are not biological reply/no-reply counts. The 55 target locators are unique. All scored predictions require five measured clicks in each opening, plus complete preceding annotations for the three historical calls; each event is a coda-opening opportunity, not five independent click trials.

| Held date | Scored | Last wearer span | History RMSE | History + cue RMSE | Added slope (standardized) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 5 | .072361 | .052392 | .093046 | −.107828 |
| 2014-04-24 | 0 | — | — | — | — |
| 2014-04-29 | 0 | — | — | — | — |
| 2015-03-02 | 23 | .391035 | .398499 | .398090 | −.005270 |
| 2015-03-19 | 9 | .085805 | .157167 | .171865 | −.100911 |
| 2015-03-26 | 9 | .028955 | .210015 | .175704 | −.108440 |
| 2015-03-31 | 9 | .122110 | .139979 | .132481 | −.083696 |
| **Equal date weight** | **55** | **.190398** | **.223584** | **.221402** | **0/5 positive** |

History + cue wins 31 individual opportunities and loses 24 against history alone (absolute log error), but does not beat persistence overall. History + cue improves three dates; exact one-sided whole-date squared-error sign flips give p=.40625 (13/32). The folds share training data, so this is a descriptive clustering-aware uncertainty check, not a calibrated independent-trial p-value; no claim of significance. With only five dates, even 55 opportunities cannot resolve subtle effects.

## Attempts to disprove

| Prespecified check | Comparison (equal-date RMSE, lower better) | Interpretation |
| --- | --- | --- |
| Exclude largest date (23/55 events) | .150953 history vs .147155 + cue | 2.52% gain, still below 5%; fits unchanged |
| Require >=1 s arrival-to-start margin (41 opportunities, five dates) | .255009 history vs .251826 + cue | 1.25% gain; fits unchanged |
| Rotate actual cue opening by one scored event in REC (45 opportunities, five dates) | .159037 actual vs .156921 decoy | The broken cue link is slightly better; singleton REC groups omitted |
| Persistence | .190398 vs .221402 + cue | The simpler competing explanation wins |

Example: source rows 3135/3136 (2014-04-16; CSV header is row 1). Other-role span increased from .220 to .253 s relative to row 3134; wearer span shortened from .187 (row 3133) to .182 s. The history forecast was .193 s and added-cue forecast .212 s, both worse than persistence .187 s. Other large incremental errors are cue/target rows 1336/1337, 3138/3139, 1363/1364 and 1323/1324. Every scored prediction, including misses, is reproduced in the optional event manifest (generated locally from original data).

## Reproduce and next decisive test

Run the [steps](../../experiments/README.md#cross-voice-tempo). The primary pure Python implementation and a second forward cue-first implementation (NumPy augmented least squares, separately reconstructing source rows) agree on all 55 event locators and both models' predictions to 1e-9. Tested with Python 3.9.6 and NumPy 2.0.2; primary script requires only the standard library and can be run under repo-recommended Python 3.11+. The two calculations do not constitute biological replication. No source dataset, model, or the generated event manifest is redistributed.

The failure is specific to this feature, this sample and this model. Unmeasured movement, shared activity, variable call type, source assignment and selection on positive annotated returns are major limitations. The hypothesis does not establish present or absent communication. A decisive next test would use independent simultaneous tags, known distinct callers and recorded movement/coverage, freeze a call-type-matched forecast before the recipient starts, and compare to recipient history and a locally shifted cue. Keep [T02](../current/shared-rhythm.md) open for that test, not for refitting the spent dates.


## Original follow-up: controlling for opening regularity (same PR, same data)

A plausible objection is that the original failure mixes different coda shapes. We froze a [separate sensitivity plan](../../experiments/tempo-shape-plan.md) before calculating this comparison (local plan commit `c389d5b1fa251547fa3f4487736fb7191ab625e0`, implementation `1eb109be4c85c36fd4d7ddbbae310a9c6e8454ed`). It reuses exactly the 55 original opportunities, and the overall outcomes were already known. The publication history mirrors the local plan and code after scoring; this is not a fresh preregistered confirmation.

For the three historical openings and the current non-focal opening, add one flag each: longest of the first four gaps is at most 1.5 times the shortest. This retains the scale-independent regularity component of [W03](../../discoveries/paired-starts.md#how-often-did-both-change) without truncating the tempo range. The flags include current cue shape in **both** models, so the comparison isolates added tempo conditional on coarse shape. It does not identify true coda types or fully control shape ordering. No future target shape, later cue clicks, new thresholds or additional dates are used. Same leave-date-out standardized ridge, same target, same exclusions.

| Held date | n | History + shape RMSE | History + shape + tempo RMSE | Persistence RMSE | Added slope | Both regular |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 5 | .051454 | .093185 | .072361 | −.113108 | 1 |
| 2015-03-02 | 23 | .397562 | .397054 | .391035 | −.006090 | 0 |
| 2015-03-19 | 9 | .150458 | .161572 | .085805 | −.101366 | 0 |
| 2015-03-26 | 9 | .394050 | .350987 | .028955 | −.085728 | 2 |
| 2015-03-31 | 9 | .148066 | .135191 | .122110 | −.081193 | 0 |
| **Equal date weight** | **55** | **.268529** | **.258422** | **.190398** | **0/5 positive** | **3** |

The 3.76% improvement over history + shape misses the frozen 5% threshold, both models lose to persistence, and all five added coefficients have the opposite sign. Three dates improve; descriptive date-level sign-flip p = .343750 (11/32). The original comparison (.223584 vs .221402) remains unchanged. Adding the shape flags worsens absolute forecasting error, consistent with sparse shape categories and small training samples, not proof that shape is irrelevant.

| Check | n / dates | RMSE comparison (lower better) |
| --- | ---: | --- |
| Largest date omitted, fits unchanged | 32 / 4 | .224991 history + shape vs .209915 + tempo vs .084184 persistence |
| Margin >= 1 s, fits unchanged | 41 / 5 | .305542 vs .293735 vs .225431 persistence |
| Shift cue span within REC and same regularity class | 42 / 5 | .250830 actual vs .246396 decoy; .100185 persistence |
| Latest wearer and current cue both regular, fits unchanged | 3 / 2 | .437545 vs .420608 vs .028079 persistence |

Only 6 older wearer, 5 latest wearer, 10 previous other and 12 current other openings are regular; just three meet both-current-and-latest-wearer regularity. Thirteen events are unscorable in the shape-preserving decoy because the REC/shape stratum is a singleton. The both-regular analysis is **underpowered**, not a meaningful matched-type test. The strongest incremental miss is cue/target rows 1336/1337: the target log span is .211847, history + shape forecast .039654 and adding tempo predicts −.006643. The original example 3135/3136 also worsens. Every prediction is in the optional generated manifest.

The operational shape-controlled forecast **fails**. Original cue-first verification and an independently implemented NumPy check from the raw source locators reproduce all 55 events, all flags, both held-date forecasts and all 42 decoys to 1e-9; see [replay steps](../../experiments/README.md#cross-voice-tempo-shape-sensitivity). This is independent arithmetic, not biological replication. No additional source data or waveform reassignment was used. A proper matched-call-type test needs new recordings with enough same-type exchanges, individual identity, direct-path and movement checks; the public dialogue sample cannot supply those guards. Keep the open theory and all original failures visible.


## Review correction: cross-tag focal claims

The [maintainer review of PR #9](https://github.com/DenisSergeevitch/whales2human/pull/9#pullrequestreview-6430858655) independently checked rows 3133–3136 and identified three calls in the March 31 episode that both tags label focal. Thank you to @DenisSergeevitch for identifying the missing guard; [PR #5](https://github.com/DenisSergeevitch/whales2human/pull/5) found the same episode from the alternate tag. The original restriction to one tag per date was insufficient. The [review-driven plan](../../experiments/tempo-identity-plan.md) was committed locally before refitting (`0dd4ea0de5d131cc6ce4a01959464009c3ce5f07`). This is a correction on reused S01 data, not a new independent test. Original plans and all original scores are preserved.

Before selecting the seven fixed tags, compare every focal annotation with positive ICIs to same-date, equal-click-count focal annotations on all other documented development tags. Flag both rows if every gap differs by strictly less than 2 ms, following the archive's near-duplicate criterion. No cross-tag clock alignment is assumed. This is a deliberately conservative **possible** conflicting-claim screen; similar independent calls may match, and missing or differently truncated marks may fail to match. Keep all annotations in sequence and activity counts rather than treating disputed calls as absent. Abstain on an otherwise eligible opportunity if either required focal history or its focal target is flagged. No role-2 claim is treated as a focal identity. The threshold, tag choice, model features, margins, penalty, held-date folds, controls and decision criteria are otherwise unchanged. No later dates used.

| Development date | Candidate dual-focal pairs | Distinct flagged rows | Original n | Corrected n |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 0 | 0 | 5 | 5 |
| 2014-04-24 | 0 | 0 | 0 | 0 |
| 2014-04-29 | 39 | 74 | 0 | 0 |
| 2015-03-02 | 0 | 0 | 23 | 23 |
| 2015-03-19 | 0 | 0 | 9 | 9 |
| 2015-03-26 | 0 | 0 | 9 | 9 |
| 2015-03-31 | 8 | 16 | 9 | 8 |
| **Total** | **47** | **90** | **55** | **54** |

3,030 development rows include 588 additional annotations on alternate tags; 810 rows outside development tags are ignored. There are still 2,442 selected rows / 98 REC groups, 939 focal starts, and all earlier gate counts are unchanged; one additional identity abstention leaves 54 forecasts / 22 REC groups. The only otherwise eligible removed opportunity: cue 2262, target 2263, REC sw090a004_29878. Both required focal histories (2259, 2261) and target (2263) match competing focal marks on sw090b (2547, 2549, 2551) with maximum gap differences 0.0156, 0.0235, 0.1333 ms respectively. This corroborates the review rather than treating the two tags as separate independent observations.

| Held date | n | Persistence RMSE | History | History + cue | Cue slope | History + shape | History + shape + cue | Shape model cue slope |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 5 | .072361 | .068856 | .098324 | −.110777 | .058663 | .097114 | −.115096 |
| 2015-03-02 | 23 | .391035 | .398662 | .398289 | −.004812 | .397454 | .397029 | −.005241 |
| 2015-03-19 | 9 | .085805 | .158785 | .174907 | −.104645 | .151138 | .163973 | −.103337 |
| 2015-03-26 | 9 | .028955 | .227942 | .191268 | −.109954 | .391805 | .348077 | −.087149 |
| 2015-03-31 | 8 | .129495 | .145983 | .136524 | −.083696 | .157043 | .143379 | −.081193 |
| **Equal date weight** | **54** | **.191371** | **.228978** | **.225440** | **0/5 positive** | **.269231** | **.259100** | **0/5 positive** |

| Comparison | Original 55 (unscreened) | Corrected 54 |
| --- | --- | --- |
| History vs history + cue | .223584 vs .221402 (0.98%) | .228978 vs .225440 (1.54%) |
| History + shape vs same + cue | .268529 vs .258422 (3.76%) | .269231 vs .259100 (3.76%) |
| Persistence | .190398 | .191371 |
| Primary rotation (45 each, five dates), actual vs decoy | .159037 vs .156921 | .163904 vs .160319 |
| Shape-preserving rotation (42 each, five dates), actual vs decoy | .250830 vs .246396 | .249047 vs .244317 |
| Positive added slopes, primary / shape | 0/5 / 0/5 | 0/5 / 0/5 |
| Descriptive sign-flip p, primary / shape | .406250 / .343750 | .406250 / .343750 |

Both primary and shape models improve on three held dates and lose to persistence. Primary wins/losses vs history by absolute error: 32/22. Removing the largest date (23 opportunities; fixed fitted models) leaves 31 on four dates: .160641 vs .154501 for primary; .226085 vs .210970 for shape (persistence .086899). Margin >=1 s leaves 40 opportunities across five dates: .260745 vs .256110 for primary, .306295 vs .294441 for shape (persistence .226254). The regular-opening subset is still only 3 on two dates: .432377 vs .413476 (persistence .028079); underpowered. The 5% criterion is missed in both full fits, every slope is opposite the expectation, and the actual cue loses to the shifted one. **Both operational forecasts fail after correction.** No finding or translation progress changes.

The independent cue-first NumPy implementation checks the exact set of 47 pairs and gap differences, every excluded opportunity, all 54 source tuples, predictions and all 45 primary rotations to 1e-9. The independent shape replay checks 54 tuples, flags, predictions and 42 shifted predictions. Both print fold slopes matching the primary implementation. The historical replay also produces byte-identical event manifests to the first publications. Use the corrected commands in [experiments/README.md](../../experiments/README.md#cross-voice-tempo); --legacy-unscreened is only for auditing the original flawed sample. These checks cannot establish biological speaker identity, remove all echoes, verify the recipient heard a cue or substitute for new independent encounters.

## Does the choice of tag change the verdict?

**No allowed tag selection passed the forecast criteria; simply repeating the wearer's last opening was more accurate than either cue-augmented model in every selection.** This is an exploratory stress test of the corrected T02 result, not a replication. The [plan](../../experiments/tempo-tag-plan.md) was preserved before alternate-view scoring in local commit `1d27a1a`. All 48 possible one-tag-per-development-date selections were evaluated, without changing filters, fits, lead time, ridge penalty, or comparisons. The seven development dates and conservative same-day focal-claim screen remain fixed; the six spent dates are not used. Tag views are never pooled as independent encounters.

The independent cue-first reconstruction found 62 distinct eligible annotated events across 25 REC groups in the union of the 13 tag views, excluding two otherwise eligible opportunities (including the original reviewer-identified opportunity). The 47 potential cross-tag focal pairs / 90 marked rows are unchanged. No two annotated starts on one tag in different REC groups were within 2 ms. Only seven tags had any eligible events: sw106a (5), sw114b (4), sw061b (23), sw078a (9), sw085a (9), sw090a (8), sw090b (4). The other six contributed zero. Hence the 48 nominal selections reduce to **16 distinct contributing tag sets**; 14 have at least four scored dates and two have only three. These sets overlap and are not statistical replicates.

| Model | Nominal failed / inconclusive | Distinct failed / inconclusive | Relative RMSE gain range on adequate sets | Cue beats persistence |
| --- | ---: | ---: | ---: | ---: |
| History + cue | 40 / 8 | 14 / 2 | −5.89% to +4.06% | 0/48 (0/16 distinct) |
| History + shape + cue | 40 / 8 | 14 / 2 | −6.85% to +7.89% | 0/48 (0/16 distinct) |

Each selection has 36–58 eligible events over 3–6 scored dates. The original choice exactly reproduces the corrected 54-event scores. There is a revealing counterexample to relying only on improvement over a fitted history model: the most favorable adequate shape-controlled selection (#37; tied with #43, differing only in a tag with no eligible events) clears the 5% incremental gain threshold, yet has zero positive slopes across five held-date fits, p=.1875, loses badly to persistence, and its shifted cue scores better. The best primary gain (#25; tied with #31) is below the frozen 5% threshold.

| Selection | n / dates | History (appropriate model) | + cue | Persistence | Actual cue vs rotated (same rows) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original, primary | 54 / 5 | .228978 | .225440 | .191371 | .163904 vs .160319 |
| Best adequate primary gain, #25 | 49 / 4 | .268999 | .258088 | .210878 | .197887 vs .214714 |
| Original, shape | 54 / 5 | .269231 | .259100 | .191371 | .249047 vs .244317 |
| Best adequate shape gain, #37 | 53 / 5 | .299102 | .275502 | .189042 | .290922 vs .280695 |

RMSE is equal-date weighted on log opening span; lower is better. The primary cue beats history in 24 nominal choices (8 distinct) and beats its rotation in 16 (6 distinct); the shape cue does so in 28 (9 distinct) and 4 (2 distinct), respectively. No combination beats persistence, and none meets the full frozen success rule. The most favorable shape selection overall (#27, +8.48%) has only three dates and is inconclusive, with .566862 cue RMSE vs .238409 persistence. Reporting it as a new positive finding would be selection on underpowered, reused data.

[Full configuration summary](../../experiments/tempo-tag-configurations.csv) contains both models for every choice; [replay and independent verifier](../../experiments/README.md#cross-voice-tempo-tag-view-sensitivity) reproduce all 62 event tuples and all 96 aggregate score/rotation/verdict rows to 1e-9. The 48 selections are a coverage/sensitivity enumeration, not 48 independent tests. Results narrow the tag-choice explanation of the failed operational prediction. They cannot resolve shared activity, unknown sender identity, travel time, or unobserved recipient behavior. Additional synchronized recordings with independently identified callers, complete recipient histories and movement remain necessary. No new discovery or translation-progress check changes.

## Relation to the merged recipient-pace test (#6)

[PR #6, @aumkara](https://github.com/DenisSergeevitch/whales2human/pull/6), [recipient pace](recipient-pace.md), asks the same five-click question on the same seven S01 development dates and also finds repetition wins. **31 of our 54 corrected cue/target pairs (57%) are among its 114** (shared counts by date: 2014-04-16 1; 2015-03-02 16; 2015-03-19 6; 2015-03-26 5; 2015-03-31 3; zero on the two other dates). This includes 327/328 and 1760/1761. This is substantial reuse, not two independent failures.

#6 uses any nonwearer role, first eligible fifth per previous wearer call, a return within 16 s, a five-click competing-mark/identity screen, prior depth and pitch, and level-span MAE (51.12 ms repeat vs 98.11 ms with cue). This test restricts to immediate role-2 → role-1 starts 0.25–10 s after click five, two wearer histories plus prior role-2 history, full-gap focal conflict screening, no prior movement features, and log-span RMSE. It adds shape-conditioned and exhaustive tag-view sensitivity, not new biological observations. #6's seven primary held-date cue coefficients are positive; ours are negative in all five. Differing sample selection, outcome scale, motion covariates, and ridge design could contribute; which explains the sign reversal is unknown. We did not refit either rule to explain the discrepancy.

**Overlap reconstruction:** run `python3 experiments/tempo_overlap.py --dialogues "$D/S01/sperm-whale-dialogues.csv"` using #6's merged `recipient_pace.py` and this branch's `tempo_forecast.py` (NumPy/SciPy required for imports). The audit only reconstructs selection, not motion features or scores. All eight of #6's published no-motion exclusions are necessarily outside its hard-coded release cutoff on 106a; the remaining gate counts and per-date scored counts match exactly (including 114 and 92 focal flags). Because the published selector tests motion before the repeat gate, any additional unavailable motion windows would increase that eight-count. The raw sensor traces were not acquired for this audit. For a full raw-data cross-check, `--sensor-root "$D"` calls #6's unchanged verified input reader using S01/S06.
