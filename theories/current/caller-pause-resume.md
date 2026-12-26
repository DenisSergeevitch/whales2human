# T-caller-pause-resume · Does a whale's own coda in a deep pause tell that its search clicks start again?

**Inconclusive. The planned test could not decide. In the annotated parts of 22 Dominica tags, almost every own coda made at 100 m or deeper, 10 to 600 s into a pause of the search clicks, came on the last climb to the surface. Clicks rarely start again after such a coda, with or without it.** On the later dates, 4 of 47 forecast times just after an own coda had clicks starting again within 30 s. The plan needed at least 5 to score. The frozen forecast also missed every pass condition: it lost 5.31 nats against the rival. No progress check moves. Stage 3 Caller stays at "found".

@aklto with Claude Code (Opus 5.5) · 2026-12-26 · PR number not assigned yet · [plan](../../experiments/caller-pause-resume/plan.md) (commit `b1b5dd02c`, before any outcome) · [scorer](../../experiments/caller-pause-resume/score.py) · [output](../../experiments/caller-pause-resume/score.txt) · [second program](../../experiments/caller-pause-resume/second.py) · [post hoc description](../../experiments/caller-pause-resume/posthoc.txt)

## The question

A hunting sperm whale makes regular search clicks and sometimes falls silent at depth. Sometimes the tag records a coda credited to the wearer ([S19A](../../SOURCES.md#s19a-retagged-deployment) `Focal` = 1) inside that silence. Does that coda tell us the wearer's clicks ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)) will start again within 30 s? The comparison is with equally deep, equally long and equally old pauses, at the same vertical speed and after the same amount of recent clicking, with or without a coda from another whale just heard. Depth is from [S06](../../SOURCES.md#s06-depth-and-posture) through [tools/s06.py](../../tools/s06.md) (pressure faults bridged, record ends at release). No pitch, roll or heading is used.

The forecast times form a 5 s grid. A time counts if the whale is at 100 m or deeper, has made a regular click earlier in the same dive, and has been silent for 10 to 600 s. A ridge logistic model was fitted on the seven development dates, then frozen and scored once on the later dates. All rules are in the [plan](../../experiments/caller-pause-resume/plan.md).

## Result

| | Development (fit) | Later dates (scored) |
| --- | ---: | ---: |
| Forecast times, pause episodes | 2,368, 218 | 1,574, 121 |
| Times right after an own coda | 73 | 47 (4 dates) |
| Clicks start again within 30 s, after an own coda | **0 of 73** | **4 of 47 (8.5%)** |
| Same, other times | 308 of 2,295 (13.4%) | 153 of 1,527 (10.0%) |
| Fitted own-coda slope | −2.17 (later clicking) | frozen |
| G, full minus rival (nats) | | **−5.31** (95% −15.08 to +1.53) |
| Dates with G > 0 | | 2 of 4 (sw15_091 +0.29, sw15_100 +0.32, sw16_103 −5.58, sw16_133 −0.37) |
| Coda times rotated within the tag | | 838 of 1,000 rotations scored as well or better, p .84 |

The "other times" row is printed by [posthoc.txt](../../experiments/caller-pause-resume/posthoc.txt) (last two lines). It was added after the score. The [second program](../../experiments/caller-pause-resume/second.txt), written from the plan, gives the same grid rows, cue rows, restarts, cue dates and gate, and G = −5.2976. After review its solver tolerance was tightened (post hoc), and [second_review.txt](../../experiments/caller-pause-resume/second_review.txt) now gives G = −5.3065. It also gives the same pause episodes (218, 121) and restarts at other times (308, 153). It does not recompute the bootstrap, the rotation null, the sensitivities or the dual-credit check. It shares the depth repairs and the 091a, 078c and 134ad rules with the scorer, because the plan prescribes them.

**Gate.** The plan asked for at least 20 later times after a coda (47), on at least 3 dates (4), with at least 5 restarts and 5 non-restarts (4 and 43). The restarts were too few, so the plan calls the result **inconclusive**. It is not counted as a failure. All four pass conditions failed as well, so the result would not have passed even without the gate.

## What the codas are (post hoc, decides nothing)

[posthoc.txt](../../experiments/caller-pause-resume/posthoc.txt) counts the own codas behind these forecast times. Per-coda rows are withheld, because they would locate single clicks of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales):

- **Development: 71 of 76 codas came while the whale was rising** (1.01 to 1.89 m/s up), 70 of them 120 s or more after its last click. All 71 reached 10 m before clicking again. The other five are one bout of sw14_106b sinking at about 1.2 m/s, and clicks started again later in the same dive.
- **Later dates: 37 of 40 were rising (1.04 to 1.65 m/s up), and all 37 reached 10 m before clicking again.** The other three are one sinking bout of sw16_103a, and clicks started again within 30 s. On these dates every other own coda is followed by its next click more than 500 s later, so the 4 later grid times with a restart after a coda belong to this bout.
- So the cue rows are mostly **codas on the last climb**, which the rival already marks by vertical speed and pause length. On development the coda added a strong "no restart" (0 of 73) that the rival could not quite reach. On later dates the model became too sure of it. It predicted 2.7% restarts after a coda where 8.5% happened. The date of the sinking bout, sw16_103, lost 5.58 nats.
- Two bouts (one per date group) are real codas **in the middle of a hunt**. Both were followed by renewed clicking later in the same dive. Two bouts cannot test anything.

## What this shows and what it does not

- **It does not show that codas say nothing about the caller's clicking.** Codas inside a hunt are too rare here to test. Within the annotated spans and these filters (100 m or deeper, pause 10 to 600 s) we found two such bouts. This is a count of annotated codas, not a rate for the whales.
- **It does show a trap for this kind of test.** A coda deep in a silent stretch is mostly a whale on its way up. A forecast that skips vertical speed and the climb would credit the coda with the end of the hunt. Here the rival included both, and the coda gained nothing on new dates.
- **Coverage.** S19A rows on several tags cover only part of the record (sw14_119a/b, sw15_078a, sw15_097a, sw15_100a, sw16_115b, sw16_134a span less than 1 h, see posthoc.txt). Forecast times were limited to the stretch between a tag's first and last row. Gaps inside that stretch may still hold own codas that nobody annotated. Missing rows are not silence. sw16_133b has S19A rows but no `Focal` values, so the scorer skips it. Its 133a partner of 12 May 2016 is used.
- **Rows two tags both list.** 159 own codas are also credited to another tag of the same day (same click count, within 5 s on tag-on time). None falls on a forecast time. sw16_133a has no tag-on time, so its codas could not be checked.
- **Clocks.** S19A, S429C and S06 share the tag's own seconds (as in [T-2152](../failed/coda-then-hunt.md)). The median depth difference at clicks is 0.14 to 1.35 m on 20 tags, and 8.2 and 8.5 m on sw16_115b and sw16_134a. Neither of these two has a forecast time with a coda. 18,153 clicks of sw15_078c lie past the cut at 16,346 s and have no depth.
- **Dates.** The later dates are not new encounters. W02, F04, T-2152, #3269, #3270 and #3254 used them for other outcomes. No study before this one read whether clicks start again after a deep own coda.

## Added after review, 26 December (post hoc, decides nothing)

A reviewer agent that had not seen the author's reasoning read the branch and reran the scorer. Its points and our answers are below. Numbers come from [review_fixes.txt](../../experiments/caller-pause-resume/review_fixes.txt). The planned output is unchanged.

- **Rows are not the unit the gate implies.** The 47 later cue rows come from **8 bouts** (own codas less than 60 s apart), and **1 of them** has a restart (sw16_103a). On development there are 9 bouts and none has a restart. So "4 of 47" is one restarting bout, not a near miss.
- **The fitted slope depends on the 30 s horizon.** With a 60 s horizon the fitted own-coda slope is −0.007, and G on the later dates is +0.001. So the strong negative slope of the planned fit depends on the 30 s cut.
- **Sensitivities** (later cue rows, G): pause ≥ 20 s 45, −3.55; depth ≥ 200 m 27, −0.01; 20 s cue window 63, −4.75. Each has fewer than 5 restarts after a coda, so none would have passed the gate.
- **The rotation null does not keep the whale's state.** Rotated codas land at shallow or non-qualifying times, so the rotated G is already negative (median −2.61). The rotation p of .84 only says the observed codas did no better than codas moved at random. It cannot test the rival.
- **The dates were not clean.** Before writing the plan, the author had counted the cue codas (not the outcomes) on the later dates. [Which recordings count](../../experiments/README.md#which-recordings-count) says the later dates were already scored and "cannot provide another unseen test". They are also used by #3254, #3255, #3269 and #3270. 2015-03-31 (development) and 2015-04-01 (later) are consecutive days and may be the same group. Even a pass here would have been a contested "held".
- **One tag carries the later score.** Without sw16_103 G is +0.27. On development, sw15_061b supplies 42 of the 73 cue rows.
- **Skipped rows.** sw16_133b has 157 S19A rows with empty `Focal`. No other tag with depth has any. sw16_133b is not used at all, so no unlabelled coda click is counted as a regular click on a used tag.

## Closest work

- [T-2152 · coda then hunt](../failed/coda-then-hunt.md) (merged): an own coda on the way down and the first search clicks. It made its rule on all 21 Dominica tags. Here the same tags are used after the first click, in pauses.
- [T-2415 · coda impact on active echolocation](../failed/coda-echolocation-pause.md) (merged): a **heard** coda during active clicking and slowing over 10 s, on 7 reused dates.
- [T-3097](../failed/hunt-gap-timing.md) (merged): click gaps and the end of the hunt, without codas.
- Open [#3191](https://github.com/DenisSergeevitch/whales2human/pull/3191): the listed next search click after a heard coda. That is the listener side during active search, not pauses.
- Open [#3270](https://github.com/DenisSergeevitch/whales2human/pull/3270): an own deep coda and change in vertical speed. #3254: deep coda length and time to surface. #3269: a descent coda and hunt length. #3279: a partner's coda and the listener's first click. #1635: search pauses and the other tag rising. #3159: gaps in other whales' clicks after coda starts.
- Added after review: open #3255 (own coda and own pitch variability, same dates, a posture outcome); #3278 (a coda clock to tell whose search clicks two tags list, caller attribution, no forecast); #2695 (proposed test of a quiet **listener's** restart after a verified coda); #2440 and #2437 (a silent listener after a companion's coda, listener side); #3143 (S09 bottom hydrophones, neighbours' pauses and restarts, listener side). None of them uses the caller's own coda and its own restart.

## Next test

Codas made **while still sinking or level in the middle of a hunt** (vertical speed ≥ 0, regular clicks within the last 2 minutes) are the only ones that can answer this. Off Dominica we found two bouts in 22 tags. A test needs tags with complete coda annotation over whole dives, perhaps the 2018 May tags of [S04](../../SOURCES.md#s04-may-recordings) once their files are placed on the tag clock. The rule fails if clicks start again within 30 s after such a coda no more often than at matched silent times.
