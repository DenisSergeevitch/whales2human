# Re-check of T-1420 off Dominica: a sperm whale's click pace did not forecast the start of its climb

@aklto with Claude Code (Opus 5.5, corrections of the second review by Opus 5.6) · 26 December 2026 · branch `caller-click-ascent`. [Plan](../../experiments/caller-click-ascent/plan.md) · outputs: [development](../../experiments/caller-click-ascent/dev.txt) · [frozen result](../../experiments/caller-click-ascent/result.txt) · [recount](../../experiments/caller-click-ascent/recount.txt) · post hoc: [first checks](../../experiments/caller-click-ascent/robust.txt) · [checks after the first review](../../experiments/caller-click-ascent/review_checks.txt) · [checks after the second review](../../experiments/caller-click-ascent/climb_checks.txt) · [replay](../../experiments/README.md#caller-click-ascent). Parent: [W02](../../discoveries/dive.md).

**[T-1420](caller-ascent.md) (@meowfield, [#1420](https://github.com/DenisSergeevitch/whales2human/pull/1420)) asked this first, also off Dominica, and found no clear gain.** On 1,096 windows with 125 ascents on 19 Dominica dates, the gain from the whale's own click timing was −0.00063 nats (−0.01043 to +0.00908), so the forecast got slightly worse. Against its curved movement rival the gain was +0.00155, slightly better, given without an interval. Two post hoc fits there gave gains of −0.00604 and −0.00412. Its Dominica set is 32 tags on 19 dates of the same click table, and all 24 tags of this study are on that list. This page is a re-check with other rules, on dates already used, and not a new test.

**The frozen rule of this study printed HELD. We do not claim that the forecast held.** Click pace improved a movement forecast of "the final climb starts within 60 s" by +0.00110 nats (+0.00048 to +0.00157) on five later dates. That line depends on two things, both found after the score:

1. **Most of the "starts" are climbs already under way.** In 78% of the held-out event rows (196 of 252) the whale was already rising faster than 0.35 m/s. Rows with a whale already rising carry 25% of the weight and 91% of the gain. Where the whale was not yet climbing, the refitted gain is +0.00001 (−0.00018 to +0.00015).
2. **One tag was left out for a mistaken reason.** With `sw16_134a` back and nothing else changed, the frozen scorer prints **NOT HELD (inconclusive)**: +0.00091 (−0.00002 to +0.00143).

**Stage 3 Caller does not move.** Regular echolocation clicks are biosonar and not a call, as in [#1939](https://github.com/DenisSergeevitch/whales2human/pull/1939) and #1176. The check "held" is not passed.

## What was asked

Every 10 s while a tagged whale is at least 200 m deep in a dive to 300 m or more, after its first listed click: does the final climb begin within the next 60 s? The plan sets the start of the climb, `A`, at the last second of the dive at 0.8 of its greatest depth or deeper. **This is where the definition fails.** A whale that leaves the bottom of an 800 m dive has already risen 160 m when `A` comes. In the median dive the whale had been climbing steadily for 58 s at `A`.

The movement model (the rival) knows depth, vertical speed over 30 s, repaired pitch, a horizontal-speed proxy, time since the dive began, greatest depth so far and depth relative to it. Three summaries of the wearer's own clicks in the last 30 s were compared on seven development dates: time since the last click (C1), median interval of 0.2 to 2.5 s (C2, pace) and number of clicks (C3). C2 won with +0.00012 nats (C1 −0.00002, C3 −0.00017). It was positive in only 4 of 7 folds.

## Data

- **Clicks:** [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) `clall.txt` (Marques et al. supplement; Dominica Sperm Whale Project deployments), SHA-256 `26606776…08eb2`.
- **Movement:** [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs et al.) prh files, 23 of 23 checksums match, read through [tools/s06.py](../../tools/s06.md) and the pitch repair `put_right` of [drifting-posture.md](../../discoveries/drifting-posture.md). `sw16_115b` is left out (no posture repair).
- **Development:** 2014-04-16, 04-24, 04-29, 2015-03-02, 03-19, 03-26 and 03-31. 16 tags, 94 dives, 18,922 grid times, 564 events.
- **Held out:** 2015-04-01 (091a/b), 04-07 (097a), 04-10 (100a/b), 2016-04-12 (103a) and 05-12 (133a). 7 tags, 42 dives, 8,218 grid times, 252 events. An event is a grid time with `A` at most 60 s ahead, six per dive.
- **Exclusions:** three deep dives without a listed click (119b 2, 078c 1), and `sw16_134a` ([below](#the-tag-left-out)).

## The frozen output

| Held-out date | Dives | Gain (nats) |
| --- | ---: | ---: |
| 2015-04-01 | 14 | +0.00139 |
| 2015-04-07 | 6 | +0.00028 |
| 2015-04-10 | 10 | +0.00135 |
| 2016-04-12 | 6 | +0.00155 |
| 2016-05-12 | 6 | +0.00036 |
| **All** | **42** | **+0.00110** (+0.00048 to +0.00157) |

Log loss 0.09839 for movement alone, 0.09730 with pace, 34 of 42 dives above zero, `VERDICT: HELD`. All four planned criteria were met. The gain is about 1% of the log loss. **The sign is the reverse of the one the plan expected:** faster clicking went with a sooner `A` (standardized coefficient −0.124). The criteria did not test the sign. The largest counterexample is the `sw15_097a` dive starting at 434 s (−0.0024).

## What it depends on (post hoc, after the second review)

### Climbs already under way

"Climbing" is a 30 s vertical speed below −0.35 m/s. This is the screen by which T-1420 left such moments out. Our plan did not have one.

| Held-out rows | Gain (nats) | Two-stage 95% | Dates above 0 |
| --- | ---: | --- | ---: |
| All, as published | +0.00110 | +0.00048 to +0.00157 | 5 of 5 |
| Not yet climbing, refitted (56 events) | +0.00001 | −0.00018 to +0.00015 | 2 of 5 |
| Not yet climbing, frozen fit | +0.00013 | −0.00060 to +0.00074 | 2 of 5 |
| Already climbing, refitted (196 events) | +0.00594 | +0.00181 to +0.00972 | 4 of 5 |
| Outcome moved to the beginning of the final rise | −0.00005 | −0.00011 to +0.00002 | 2 of 5 |

Other cuts, −0.2, −0.5 and −0.7 m/s, give refitted gains of −0.00001, +0.00007 and +0.00017, all with intervals across zero. On development dates 73% of the event rows were already climbing.

So the pace adds a little to telling a climb under way from other movement, and nothing that we can see before the climb begins. With T-1420's screen the two studies agree. [T-2463](../current/ascent-descent-click-pace.md) had found faster clicking on the way up than on the way down at the same depth on 32 of 32 Dominica tags, which has the same sign. We did not test whether that is the reason.

### The tag left out

The plan drops a tag if the depths in the click table differ from the S06 depths by more than 2 m in the median. `sw16_134a` (`sw16_134ad` in S429C, 3 deep dives, 2016-05-13) differs by 8.46 m, and we wrote that the two series "do not match". **They do match.** Their correlation is 0.9999, a straight line of slope 0.983 leaves a median error of 0.97 m, and the best time offset is +1 s. It is a difference of scale, not of clock or whale, and the scorer never uses the depths of the click table. The rule was in the plan commit, before any score.

[With the tag back](../../experiments/caller-click-ascent/result_with_134a.txt), all three of its dives are negative (−0.00176) and the third criterion fails. The lower bound then lies almost exactly at zero: −0.00001 with 200,000 resamples, below zero for 15 of 20 bootstrap seeds, and +0.00002 with the seed of the recount. The gain on rows already climbing also loses its margin (+0.00509, −0.00066 to +0.00884, with the clock below repaired).

### A clock fault on 091a

The S06 record of `sw15_091a`, a held-out tag, skips 11.23 s at 6,432 s, and its click times do not ([evidence](next-click.md#a-clock-that-is-11-seconds-off)). We neither repaired nor mentioned it. **Our clock check could not see it.** The depths in the click table were read from the same faulty record, so they agree with S06 to 0.13 m after the skip as well. The check shows that both files come from one record, not that sound and movement are in step.

With 11.23 s taken off the later click times the gain is +0.00115 (+0.00049 to +0.00162), and on rows not yet climbing +0.00002 (−0.00018 to +0.00016). `sw15_078c`, a development tag, skips too, but the same page finds its clicks and sensors in step on both sides. Shifting it anyway by 9 to 17 s gives +0.00117 to +0.00122.

### A weak movement rival

The rival is linear. Letting it bend improves it far more than the clicks do (091a repaired):

| Rival | Rival log loss | Gain from pace | Two-stage 95% | Development gain |
| --- | ---: | ---: | --- | ---: |
| Linear, 7 features | 0.09785 | +0.00115 | +0.00049 to +0.00162 | +0.00012 |
| Hinges on the 7 features | 0.07716 | +0.00073 | +0.00018 to +0.00112 | +0.00002 |
| Hinges, five more movement features | 0.07128 | +0.00045 | +0.00005 to +0.00074 | −0.00009 |
| The same, with speed and pitch of the last 5 s | 0.06944 | +0.00040 | +0.00004 to +0.00066 | −0.00009 |

In the last two rows the development gain is negative, so the first criterion would fail.

## Earlier checks (post hoc)

| Check | Held-out gain |
| --- | ---: |
| Linear rival with vertical speed over 10, 60 and 180 s, depth SD over 60 s and pitch change | +0.00075 |
| The same pace from 60 to 90 s earlier | +0.00006 |
| Climb at 0.7 / 0.9 of the greatest depth | +0.00167 / +0.00029 |
| Horizon 120 s | +0.00125 |
| Click times rotated within each dive, 200 times | none reached +0.00110 (p ≤ 0.005, the floor of 200 rotations) |
| Date-only bootstrap | +0.00058 to +0.00142 |
| Sign test over 5 dates, one-sided | p 0.031, the smallest value five dates can give |
| The three single-tag dates alone | +0.00073 on 18 dives (−0.00008 to +0.00158) |
| Windows with imputed pace dropped | +0.00111 |

None of these separates a climb under way from one about to begin. The rotations break the tie to both.

`recount.py` has its own reader, dive finder, fits and bootstrap, and shares only the input readers and the plan's definitions. It gives the same counts, cue, +0.00110 and HELD. It now also gives the split by climbing (196 of 252, +0.00001, +0.00594) and the run with `sw16_134a` (+0.00091).

## Corrections

- **The plan is wrong on earlier work, and stays as committed.** It says that T-1420 "did not score Dominica". T-1420 did, on a separate panel. It also says that this owner's first-buzz study (#3267) used clicks of some of these tags. It scored none of them: its Dominica tags are of 2017 and 2018.
- **Earlier revisions of this branch** called the forecast held, first with Caller raised to 2 of 4, then with no stage change. Both are withdrawn. The sentence "None of these forecasts the start of the climb from the whale's own click pace" was false because of T-1420.
- **Rules that are only in the code.** The cue window runs to the end of second `t`, so it covers the 30 s from t − 29 to t + 1. The ridge term is 1.0 × b² without a factor of one half. The fill value for missing pace uses all seven development dates, also inside the folds.
- **What the commits show.** The plan was committed 84 s before the scorer, which came together with its development output, and the held-out output 38 s later. The order is right. The history cannot show that nothing was computed earlier or that the held-out dates were scored once.

## Limits

- **Reused dates.** Beside T-1420, these dates served coda studies ([F04](dive-state.md), W02 later dates, this owner's coda-dive studies), and their clicks served [T-2893](../current/own-clock.md) and open #2973, #2929 and #2974. They ["cannot provide another unseen test"](../../experiments/README.md#which-recordings-count).
- **Everything under "What it depends on" was chosen after the score.** 56 events before the climb, on 42 dives and 5 dates, exclude a gain above about 0.0002 nats in the refitted model, not every use of clicks.
- **Whose clicks.** On two-tag dates a partner's clicks may be listed, and shared descents on 091 and 100 are not merged.
- **Speed through water is not measured.** One sea, one population.

## Next test

Fix the outcome at the beginning of the rise, leave out moments when the whale already climbs, use a movement rival that can bend, and check the clock between sound and sensors on each tag. Score it on tags of another sea with continuous depth. T-1920 is a reason to expect little: a Dominica pattern of the same cue was gone on 35 tags elsewhere.

## Related work

**Merged:**
- [T-1420](caller-ascent.md): the same question, see the top. It scored a 100 m rise within 240 s, had depth only at clicks, left out whales already climbing, and left out 091a after the clock fault.
- [T-1920](look-ahead.md) (@boris-timofeenko): the whale's own click gap and its next vertical move. Off Dominica a shorter gap went with going up (slope +0.071 on 15 tags, +0.065 on 14 without a Norwegian male that stood there by mistake, both p .002). On 35 tags of other seas it was −0.003. It warned that the Dominica pattern "may be motion already under way".
- [T-2817](../current/own-move-summary.md) (@Danikanik), the question guide on a whale's own next move. It lists T-1420 under "Turns up", where click timing did not help, and warns that "some forecasts are the start of the move itself". This study ran into just that. The answer of the guide stays the same.
- [T-2463](../current/ascent-descent-click-pace.md) (@kviz781): pace on the way up and down at the same depth. [T-2928](s429c-ascent-click-deceleration.md) (@kviz781): a change of pace along the final ascent, not supported once depth is controlled.
- [T-2893](../current/own-clock.md): elapsed time and the end of the hunt. [T-2501](../current/three-more-pairs.md): silent minutes off Dominica came with a climb. [Next buzz](../current/next-buzz.md) (#1939): a biosonar forecast with no stage change.

**Open:**
- #3267 (aklto): click pace and the first buzz, trained on tags of 2003-2013 and tested on tags of 2016-2021. No tag is shared with this study.
- #3328 (TeaOwl): repairs the 091a and 078c clocks for a forecast of the other whale's depth. #3329 (TeaOwl): the other tag's click pace and depth reversals.
- #2972 (kviz781): click-to-click jitter on the way up against the way down, reported as different. #2973, #2929 and #2974 (kviz781): bottom click pace, its drift and skew. #3146 (sliday): long gaps on ascent off Norway.
- #3210, #3229 and #2279 (SeiOkami), #3154 (ivan-magda), #3268, #3254 and #3270 (aklto): other cues or other outcomes around the climb.
