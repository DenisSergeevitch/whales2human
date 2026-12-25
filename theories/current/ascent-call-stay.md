# Does a call on the way up say how long the caller stays up?

**It could not be tested: on the later dates only 2 of 29 returns from a deep dive came with the whale's own coda on the way up.** The plan needed at least 5. The rule had already failed on the development dates. There, a coda on the ascent went with a slightly *shorter* stay once the dive and the whale's movement were known (coefficient −0.04 on the log stay, against an expected positive sign). **Verdict: inconclusive. Stage 3 `held` is not passed and the progress bar does not move.**

Branch `caller-ascent-coda-stay` · owner: the contributor of this fork (handle to be filled at submission) · Claude (Opus 5.5) through Claude Code · 25 December 2026 · PR not yet opened · [Plan, committed before any stay was computed](../../experiments/caller-ascent-stay/plan.md) · [Scorer](../../experiments/caller-ascent-stay/score.py) · [Output](../../experiments/caller-ascent-stay/output-later.txt) · [Independent recount](../../experiments/caller-ascent-stay/check.py) · [Replay](../../experiments/README.md#t-ascent-call-stay)

## The question

When a tagged sperm whale comes back from a deep dive, it rests near the surface before it dives again. Codas are mostly made near the surface and in social groups there (Whitehead and Weilgart 1991; Watwood and others 2006). So a whale that calls on its way up might be heading for a social time at the surface, which would last longer than a plain rest. **Expected: a coda on the final ascent goes with a longer stay.** The rival is recovery and movement: the stay grows with how deep and long the dive was, and depends on how the whale arrives. [T-1862](../failed/breath-ahead.md) had found rests about 19% longer per km of depth.

The cue was chosen from the literature before any data were opened. The model was fitted on the seven development dates only and scored once on the later dates.

## What was measured

- **Data.** Coda times and caller labels from [S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag and others, from Dominica Sperm Whale Project recordings and annotations). Depth and pitch from [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs and others), read through [tools/s06.py](../../tools/s06.md) with depth faults bridged and each record cut where the tag came off. Heading and roll were not used.
- **Unit: one return from a deep dive** (below 10 m for at least 5 minutes and reaching 100 m). The **stay** runs from the first moment back at 10 m to the next passing of 30 m.
- **Cue.** At least one coda credited to the tag wearer (`Whale = 1`, 3 or more clicks) that started after the last moment at 100 m and ended before the return to 10 m.
- **Rival.** Log maximum depth and log length of the dive, vertical speed and a horizontal-speed proxy in the last minute, time since the tag went on, and time of day. Linear fit of the log stay.
- **Only returns inside the stretch that S19A annotated on that tag** (from its first to its last listed coda). Outside it a missing coda means nothing.

## Result

| Set | Returns | With an ascent coda | Dates | Gain of the cue model in mean squared error |
| --- | ---: | ---: | ---: | --- |
| Development (fit) | 37 | 6 | 6 | coefficient of the cue −0.0415; leave-one-date-out gain −8.3%, 1 of 6 dates positive |
| Later (scored once) | 29 | 2 | 4 | −0.07% (95% from whole-date resampling −0.0039 to +0.0029 in squared error) |

- **Support rule failed:** 2 returns with the cue where the plan required 5. The verdict is inconclusive whatever the scores.
- **Criteria P1 to P4:** P1 (positive development coefficient) failed, P2 (gain at least 3%) failed, P3 (lower limit above zero) failed, P4 (gain on half of the dates with both kinds of return) passed on 1 of 2 dates. Even with enough support the rule would have failed.
- **The two later returns with a coda.** sw091b at 27,455 s (5 own codas on the way up, stayed 10.0 min, rival forecast 17.1, with the cue 16.5) and sw103a at 3,616 s (3 codas, stayed 12.0 min, forecast 11.5, with the cue 11.1). The 27 without a coda stayed a geometric mean of 14.2 min, the 2 with one 11.0 min. This is the wrong direction, on two cases.
- **Secondary checks (fixed in advance, verdict unchanged).** A placebo cue, an own coda earlier in the same dive, made the forecast worse (−27%). Without the pitch-based speed proxy the cue changes nothing (−0.04%). With one tag per date, so no dive is shared, 15 later returns give +2.3% (−0.092 to +0.203), with a positive development coefficient (+0.31): on these numbers nothing can be told. The count of codas instead of yes or no gives −0.8%.
- **An independent recount** with separately written code (run-length segmentation, pandas, normal equations) gives the same 37 and 29 returns, 6 and 2 with the cue, development coefficient −0.0415 and later gain −0.0007.

## Why so few

Most returns pass the last 100 m without a listed wearer coda. On the later dates, three tags (sw097a, sw115b, sw134a) have annotation stretches of only 3 to 8 minutes and give no return at all. Many wearer codas below 10 m are made going down, which is where [W02](../../discoveries/dive.md) looks. A coda on the way up from a deep dive is rare in these tables.

## What this cannot say

- **The dates are not unseen.** The later dates are [already scored](../../experiments/README.md#which-recordings-count) and sw103a was used before for other outcomes. They were not used to choose this rule, but even a pass would not have counted as `held` without the maintainer's say. No public coda table with the caller's depth exists outside these 14 dates ([last-buzz plan](../../experiments/last-buzz-plan.md), [calling-together](../failed/calling-together.md)).
- **Coverage.** The annotated stretch from first to last listed coda may hold unannotated recording gaps. A return can look silent because nobody annotated it.
- **Caller.** `Whale = 1` is an annotation role. A coda credited to two wearers of one day can appear on both tags. Whole dates were resampled together for that reason.
- **The rival is poorly calibrated on the later dates** (forecasts of 30 to 50 minutes against stays of about 10 to 20 on sw091a, sw100b and sw133b). The time since tag-on and time-of-day terms carry poorly from the development dates. This affects both models in the same way and does not favour the cue.
- One stay lasted 161 min (sw100b at 9,372 s). It is kept as planned.
- **A slip in the plan.** It says "ten tags, 8 dates" for the later set. The dates it lists are 7. The scorer uses exactly the listed tags and dates.

## After review (post hoc, 25 December 2026; verdict unchanged)

A separate reviewer agent read the branch. Earlier text and output are kept. Changes:

- **Recount widened.** `check.py` now also recomputes P1 to P4 and the whole-date bootstrap with its own code: `P1 False P2 False P3 False (boot 2.5% -0.00388) P4 True (1/2 dates)`, the same as the scorer. It still reads S06 through the same repair tool `tools/s06.py` and does not check the SHA-256 pins (the scorer does), so on the data side it is not independent. It does not recompute the secondary checks.
- **Shared dives.** Same-date tag pairs (091a/b, 100a/b, 133a/b) can record one group's dives twice. On the unaligned tag clocks, at most one later return looks shared: sw100a at 9,652 s and sw100b at 9,372 s. The 133a and 133b returns differ in depth (610 to 866 m against 148 to 287 m). The bootstrap resamples whole dates. The OLS fit and G still treat returns as independent, and successive dives of one tag are not.
- **Where the returns come from.** Development returns come from 6 of 7 dates, and the 6 cue returns come from only 3 tags (sw061b 4, sw090a 1, sw114b 1). P1 therefore rests mostly on sw061b. Tags with no return at all: sw078a, sw106b, sw114a, sw119a, sw119b (development) and sw097a, sw115b, sw134a (later). Five of them (sw106b, sw114a, sw097a, sw115b, sw134a) have annotated stretches under 15 minutes, which cannot hold a whole ascent.
- **The cue is narrow.** It requires the whole coda inside the last 100 m of the ascent. That is one reason only 8 of 66 returns qualify.
- **Cutoffs not new.** 10 m, 30 m, 100 m, 300 s and the 5-sample median come from earlier tracks run on these same Dominica records (W02, T-1590, T-1862). The cue was chosen from the literature, but the cutoffs were first used on these recordings. The agent had not opened these depth records or coda times for this question before the plan. Earlier runs of the same contributor (not public) used the same dates for other coda-dive outcomes.
- **Wording.** "The wrong direction, on two cases" above is a description of 2 against 27 returns with no measure of uncertainty. It is not evidence of a reversed effect. P4 "passed" on only 2 dates with both kinds of return, so it carries no weight. The bootstrap resamples 4 dates, so its limits are coarse. With one tag per date the development sign turns positive (+0.31, later +2.3%, −0.092 to +0.203). The sign of the cue is therefore not stable, which is one more reason to call the test inconclusive. The placebo (an own coda earlier in the dive) went with shorter stays on the later dates (−27%, interval below zero). This was not planned as a finding and it is not interpreted here.
- **One long stay.** The 161-minute stay (sw100b) makes up about 12% of the later rival error. It was kept as planned and not checked for non-diving behaviour.

## Next test

Tags with caller-attributed codas, the caller's depth and documented annotation coverage over whole surface stays, on dates nobody has scored. About 30 returns with an ascent coda would be needed, more than the 8 found on all 14 Dominica dates together.

## Closest work

[T-1590 surface opening](surface-opening.md) (codas in the top 10 m against time to the next dive, inconclusive), [T-428](dive-depth.md) (surface codas against the next dive's depth, inconclusive), [W02](../../discoveries/dive.md) (opening at depth against time away), open [#2966](https://github.com/DenisSergeevitch/whales2human/pull/2966) (a call while coming up against *another* whale leaving), open [#2907](https://github.com/DenisSergeevitch/whales2human/pull/2907) (a whale's own click record against the end of its rest, no codas).
