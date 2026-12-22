# T-1176 · A buzz's own sound did not reliably mark the caller's last buzz of the dive

22 December 2026 · @aklto with Claude Code (Opus 5.5) · [#1176](https://github.com/DenisSergeevitch/whales2human/pull/1176) · [Frozen plan](../../experiments/last-buzz-plan.md) ([commit 2ae0e8ff8](https://github.com/aklto/whales2human/commit/2ae0e8ff82c50656ae3a080483e6b216d00cd148)) · [Replay](../../experiments/README.md#last-buzz-of-the-dive)

**Failed on the frozen rule. On ten 2024 tags, adding a buzz's duration and click rate to a dive-phase and movement forecast raised mean log loss from 0.741 to 0.780 nats per buzz (gain −0.038; tag bootstrap 95 % −0.147 to +0.023; 6 of 10 tags improved).** One tag decides that sign: U006 contributes a single buzz, the only one in its dive, and the sound model made that miss worse. Without that tag the gain is +0.014 (post hoc, below). That is not a held result. It is a rule that failed its test, and the post hoc numbers show by how little.

## Question

The caller stage asks whether a sound predicts what the same whale does next, on recordings not used to choose the rule. [W02](../../discoveries/dive.md) relates coda openings to dive length, but every Dominica date that has both caller-attributed codas and a depth record has already been spent. The plan lists the other collections we checked. None has codas together with the caller's depth. This study uses the closest available alternative. A **feeding buzz** is a biosonar sound produced by the tag wearer. Does its sound tell, at its end, whether it is the wearer's **last buzz of the dive**? In other words, does the whale make no further prey-capture attempt before the dive ends? A buzz is not a communicative coda, so this result does not move the progress bar.

**Scope (post hoc, after the second review).** This study is related to Stage 3, not a Stage 3 test. Stage 3 ties a *call* to what the caller does next, and a buzz is not a call. The outcome, "no later buzz listed in the dive", is also a property of the annotated sound sequence, which is closer to Stage 2. Reading it as the whale's decision to stop foraging assumes complete annotation. Merged precedents for same-animal buzz studies on this release are [T-590](../current/tempo-pause.md), [T-600](tempo-step.md) and [T-699](../current/buzz-roll.md).

## Data and split

[Zaffina et al. release 8ae26d8](../../SOURCES.md#s590z-dominica-feeding-buzzes), CC BY 4.0. Credit the Dominica Sperm Whale Project (2014–18 field records), Project CETI (2024 records), the field and annotation teams, and Zaffina et al. for processing and release.

| Set | Role | Buzzes used | Dives | Groups | Last buzzes |
| --- | --- | ---: | ---: | ---: | ---: |
| DSWP 2014–18 | chose and fitted the rule | 3,685 of 3,686 | 243 | 20 whales | 243 |
| CETI 2024 | held test | 231 of 336 | 19 | 10 tags | 19 |

In the 2024 file, 105 buzzes lack kinematic fields and were excluded; the plan counted these exclusions in advance. "Last" is defined on all listed buzzes of a dive before that exclusion. The two sets are different years and projects in the same population. The release has no identity crosswalk, so the same animals may appear in both. At best this test could pass **held**, not **transferred**.

## Forecast (frozen)

At the end of each buzz, give the probability that it is the last buzz listed in its dive. The baseline uses log buzz order, mean depth, depth relative to the deepest earlier buzz in that dive, and the vertical velocity and direction before the buzz. The sound model adds log duration and median click rate. Both are ridge logistic models (0.01 penalty) with each whale weighted equally, fitted once on DSWP and never refitted. The score is the mean log loss per tag. **Held** required a positive mean gain, a bootstrap lower bound above zero and at least 60 % of tags improved.

## Result

| Tag | Buzzes | Last | Base log loss | + sound | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| U001 | 15 | 1 | 0.2081 | 0.2082 | −0.0001 |
| U004 | 26 | 2 | 0.1680 | 0.1401 | +0.0279 |
| U005 | 12 | 1 | 0.2207 | 0.2079 | +0.0128 |
| U006 | 1 | 1 | 5.0346 | 5.5470 | −0.5124 |
| U008 | 28 | 2 | 0.2998 | 0.3049 | −0.0051 |
| U009 | 10 | 1 | 0.2581 | 0.2059 | +0.0522 |
| U010 | 54 | 4 | 0.1821 | 0.1816 | +0.0005 |
| U011 | 67 | 5 | 0.1733 | 0.1771 | −0.0038 |
| U012 | 10 | 1 | 0.2601 | 0.2295 | +0.0306 |
| U013 | 8 | 1 | 0.6075 | 0.5934 | +0.0141 |
| **Mean (equal tags)** | 231 | 19 | **0.7412** | **0.7796** | **−0.0383** |

The mean Brier score improved slightly (0.1631 to 0.1606), but the planned score was log loss. **Verdict: failed.**

**The counterexample.** U006's only complete buzz is order 1 in dive V009, at 634 m, with near-zero vertical speed (−0.006 m/s, coded as rising). Its rate was fast (70.7 clicks/s). The baseline gave it a 0.65 % chance of being last. The sound model lowered that to 0.39 %, because on DSWP fast buzzes were less often last. That is U006's only buzz in the whole file. The release gives two partial clues. Its dive maximum depth (`depth_max_dive_m`) is empty for this dive, which suggests an incomplete dive profile. Among the 19 tested dives, only U011 V022 shares that gap, so its "last" label is also doubtful. But the next echolocation train began 2.23 s after U006's buzz (`post_buzz_pause_s`), so the sound record did not end with the buzz. A truncated dive record and a real one-buzz dive both remain possible. If the record was truncated, the "last" label is an artifact. Either way, the frozen tag-equal score gave this one buzz 10 % of the weight. Its gain of −0.512 outweighs the other nine tags combined. (Earlier wording: "A one-buzz dive is exactly the case a dive-phase forecast cannot anticipate. The sound made that miss worse." Corrected after the first review because it was unsupported. Wording before the second review: "with near-zero vertical speed and the whale not yet rising" and "A truncated record would explain it more simply than a real one-buzz dive, and the release cannot tell the two apart." Corrected post hoc, after independent review: in this release −1 means rising, and the two fields above were not reported.)

**Direction on 2024 dives (descriptive).** In 12 of 18 dives with at least three buzzes, the last buzz was longer than the median of the others (DSWP: 66 %). In 10 of 18 it was *faster* (DSWP: 32 %). In 2 of 18 it was deeper (DSWP: 12 %). The duration pattern went the same way and the rate pattern did not. With 18 dives, both are weak evidence. For example, 12 of 18 is compatible with no preference (two-sided binomial p ≈ 0.24). The DSWP shares come from the plan's exploration, which no listed command printed. Post hoc, after the second review, `last_buzz_review.py` recounts them: 65.8 %, 31.7 % and 11.5 % of 243 dives (65.4 % longer on the 3,685 complete rows).

## Post hoc sensitivities (after the verdict; not used for it)

- **Without single-buzz tags** (here only U006): gain +0.0143, bootstrap +0.0033 to +0.0269, 6 of 9 tags improved. These numbers would pass the frozen criteria, but this exclusion was chosen after seeing U006.
- **Event-weighted** log loss: 0.2383 against 0.2343, gain +0.0040.
- **One sound feature at a time** (DSWP-fitted): duration alone −0.0055 with all tags and +0.0108 without U006; rate alone −0.0347 and +0.0041.
- **Development check**, leave-one-whale-out on DSWP: gain +0.0028 (bootstrap +0.0010 to +0.0046), 16 of 20 whales improved. Even where the rule was chosen, the effect was small.
- **Without the two tested dives that lack a dive maximum depth** (U006 V009 and U011 V022; added after the second review): gain +0.0147 (bootstrap +0.0038 to +0.0270), 6 of 9 tags improved. Like the U006 exclusion, this was chosen after seeing the result.

## Corrections after review (post hoc)

A first independent review of the branch found no wrong numbers. A second review later found one wrong figure in the frozen plan and one wrong description on this page ([below](#second-review-post-hoc)). The first review raised the following points, each handled here.

- **Excluded tags.** The 105 buzzes without kinematics are three whole tags: U002 (63 buzzes, 3 dives), U003 (19, 1) and U007 (23, 1). Together they hold 5 of the file's 24 dives and 5 last buzzes. The exclusion follows the frozen plan. It removes whole tags rather than selecting buzzes, so it cannot pick favourable rows within a tag. The test still has only 10 of 13 tags. *Added after the second review:* the filter is still not neutral to the cue. [T-704](../current/sensor-loss.md) audited exactly these units: tags with motion data had a higher typical click rate than tags without it in 26 of 30 pairs. So the test sample is selected on tag-level click rate, half of the cue. This does not change the failed verdict.
- **Dates and encounters.** The release gives no recording dates for either collection, and its 2024 file has no date column. We cannot name the dates in each split. We also cannot check whether two 2024 tags were on the same group on the same day. The tag bootstrap treats the ten tags as independent. Concurrent tags would make the interval too narrow. That would not change the failed verdict.
- **Recount scope.** `last_buzz_recount.py` deliberately reimplements the *same frozen specification*, with a different reader and solver. It is an implementation check, not an independent design. After review it also recounts the post hoc numbers that the text relies on: without U006, +0.014333 (CI +0.003277 to +0.026858), 6 of 9 tags improved; event-weighted, +0.004028. It also lists the excluded tags. It does not recount the development leave-one-whale-out figure or the single-feature sensitivities.
- **How informative.** The frozen metric let one buzz decide the verdict. On the other nine tags the gain is small. The verdict is formally *failed*, but the fairer reading is that these 2024 data barely inform the question either way.

### Second review (post hoc)

A second independent review checked the branch against the data. Its points are handled here. The plan and the frozen scorer are unchanged. New numbers come from `experiments/last_buzz_review.py`, which reuses the frozen reader and models. None of this changes the verdict.

- **Wrong figure in the plan.** The plan says "88 % of last buzzes began while rising". That is wrong. On DSWP, 177 of 243 last buzzes (72.8 %) have `vertical_direction_before` = −1, which goes with negative pre-buzz velocity, i.e. rising. The 88 % is 1 − 12.3 %: the share of dives where the last buzz's direction code was *not above* the median of the others. The figure was exploratory and did not enter the rule. The plan stays frozen; this note corrects it.
- **Sign of the direction code.** In both collections, −1 goes with negative pre-buzz velocity (mean −0.57 m/s on DSWP, −0.66 on CETI). Positive pre-buzz velocity correlates with the buzz being deeper than the previous one (+0.46 on DSWP, +0.52 on CETI). So −1 means rising. The baseline's negative coefficients on both terms favour rising buzzes as last. U006 was coded as rising, so the earlier "not yet rising" was wrong.
- **DSWP shares had no command.** The 66 %, 32 % and 12 % in the plan came from an exploration script outside the repository. The review script now prints them: 160, 77 and 28 of 243 dives (65.8 %, 31.7 %, 11.5 %).
- **U006's record.** Two release fields bear on truncation (see the counterexample). U006 V009 and U011 V022 are the only tested dives with no dive maximum depth. The pause after the last listed buzz is present in all 19 tested dives (2.23 s for U006, 8.09 s for U011 V022). Dropping both dives gives the post hoc gain above.
- **Curated DSWP buzz orders.** In DSWP, 27 of 243 dives have missing `buzz_order_in_dive` values (32 orders missing), and 3 dives do not start at 1. CETI 2024 orders are complete. If a dropped buzz was the dive's final one, the DSWP "last listed" label is wrong for that dive. The depth relative to earlier buzzes then uses an incomplete history. Log order uses the release's numbering, which keeps the gaps. This affects the fitted rule, not the 2024 labels.
- **2024 results known before freezing.** Published results on the same 2024 tags were known from this repository when the plan was written: [T-590](../current/tempo-pause.md) (a faster rate predicted a shorter pause to the next train on 9 of 10 tags) and [T-704](../current/sensor-loss.md). The plan justified the rate direction from DSWP only, but T-590 points the same way. The rate direction was therefore not chosen blind to 2024 results. The test failed, so this cannot have flattered it.
- **Scope.** See the scope note under [Question](#question).
- **Exact optimum.** The frozen scorer's BFGS stops slightly short of the optimum. Newton steps from its solution give 0.741159 against 0.779541, gain −0.038381, the same gain as the recount. The frozen output stays primary, quoted to four decimals: 0.7412 against 0.7796, gain −0.0383 (recount −0.0384).
- **Wording.** The failed-theories index said "Duration repeated its direction". Duration alone scored −0.0055 on all 2024 tags, and 12 of 18 has p ≈ 0.24, so that row is corrected. The first-review note above now says what it found and what it missed.
- **Sources.** The plan's notes on S429C, S23, S05 and S506M come from their SOURCES.md entries and earlier results in this repository. Those files were not opened for this study. Only S04 worksheets, the S148M field definitions and the S590Z files were opened.

## What this does and does not show

- The forecast addresses the caller's own next transition (no more prey capture in this dive), with dive phase and movement controlled at the moment of the buzz. It failed on the frozen rule. If any signal exists, it is small (about 0.003–0.014 nats per buzz) and fragile, and the click-rate half of the rule did not repeat in 2024.
- Prey type or capture success could drive both buzz length and the decision to stop. No listener is involved, and nothing here says another whale hears or uses a buzz.
- A dive's listed last buzz can be a non-final buzz if annotation was missed or the record ended. Missing annotation is not silence.
- Ten tags, 19 dives and 19 positive events give little power. Repeat animals between years cannot be excluded.
- *Added after the second review:* the frozen kinematics filter keeps tags whose click rates differ from the excluded ones ([T-704](../current/sensor-loss.md), 26 of 30 pairs). The 2024 sample is therefore selected on part of the cue.
- *Added after the second review:* 27 of 243 DSWP dives have gaps in their buzz orders. Some DSWP "last listed" labels and depth histories may be wrong. The outcome is a property of the annotation, so the behavioural reading depends on complete annotation in both collections.

## Next test

Fix the rule as it stands now, including how single-buzz dives are handled, before seeing more data. Then test it on another independent buzz collection with kinematics, such as further CETI seasons or the Azores S744A tags. For the caller stage itself, a coda-based caller link needs a new collection with caller-attributed codas and the caller's depth.

## Related work

[T-590](../current/tempo-pause.md) used the same split for tempo and the pause before the next train. [T-571](final-buzz.md) tested another whale's lull against the last buzz minute. Open [#1144](https://github.com/DenisSergeevitch/whales2human/pull/1144), [#1114](https://github.com/DenisSergeevitch/whales2human/pull/1114), [#1110](https://github.com/DenisSergeevitch/whales2human/pull/1110), [#1038](https://github.com/DenisSergeevitch/whales2human/pull/1038) and [#1010](https://github.com/DenisSergeevitch/whales2human/pull/1010) each test a buzz against *another* whale's strokes, depth move or retreat. These are listener designs; this study looks at the caller's own next step (citations added after review). Open [#1111](https://github.com/DenisSergeevitch/whales2human/pull/1111) tests a caller's last coda against its next coda, not its behaviour. Open [#356](https://github.com/DenisSergeevitch/whales2human/pull/356) and [#224](https://github.com/DenisSergeevitch/whales2human/pull/224) weigh W02 against descent speed. None scores a buzz against the caller's own end of foraging.

*Added after the second review.* Merged same-animal buzz studies on this release: [T-590](../current/tempo-pause.md), [T-600](tempo-step.md) (tempo change and a vertical reversal) and [T-699](../current/buzz-roll.md) (rate peak and the next buzz's roll). [T-704](../current/sensor-loss.md) audited the motion coverage that defines this test's 2024 sample. Many more PRs test a buzz against another whale, for example [#163](https://github.com/DenisSergeevitch/whales2human/pull/163), [#191](https://github.com/DenisSergeevitch/whales2human/pull/191) (a more recent buzz worsened another whale's departure forecast on 3 of 4 pairs), [#194](https://github.com/DenisSergeevitch/whales2human/pull/194), [#326](https://github.com/DenisSergeevitch/whales2human/pull/326) and [#746](https://github.com/DenisSergeevitch/whales2human/pull/746); the list above is not complete. Closer to this study by outcome are [#175](https://github.com/DenisSergeevitch/whales2human/pull/175) (the next buzz gap on the other tag), [#402](https://github.com/DenisSergeevitch/whales2human/pull/402) (another whale's buzz ending), and [#360](https://github.com/DenisSergeevitch/whales2human/pull/360) and merged [#1120](https://github.com/DenisSergeevitch/whales2human/pull/1120) (a switch to buzzing). All are listener designs. Opened on 22 December, after the PR search for the plan: [#1154](https://github.com/DenisSergeevitch/whales2human/pull/1154) (repeated buzzes against another whale's strokes and vertical movement), [#1162](https://github.com/DenisSergeevitch/whales2human/pull/1162) (a deep buzz and another whale's return to an older feeding layer), [#1163](https://github.com/DenisSergeevitch/whales2human/pull/1163) (an adult's buzz and a calf's roll) and [#1166](https://github.com/DenisSergeevitch/whales2human/pull/1166) (a buzz and another whale's depth forecast), besides #1144 above. Each concerns a buzz and another whale. The claim that none tests the caller's own end of foraging rests on PR titles and the opening of each body, not on full texts.
