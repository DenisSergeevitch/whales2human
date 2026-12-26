# T-caller-pause-resume · Does a whale's own coda in a deep pause tell that its search clicks start again?

**Inconclusive. The planned test could not decide. Off Dominica, almost every coda a whale makes deep in a pause of its search clicks comes on its last climb to the surface, so clicks rarely start again after one, with or without the coda.** On the later dates, 4 of 47 forecast times just after an own coda had clicks starting again within 30 s. The plan needed at least 5 to score. The frozen forecast also missed every pass condition: it lost 5.31 nats against the rival. No progress check moves. Stage 3 Caller stays at "found".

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

The "other times" row is printed by [posthoc.txt](../../experiments/caller-pause-resume/posthoc.txt) (last two lines). It was added after the score. The [second program](../../experiments/caller-pause-resume/second.txt), written from the plan, gives the same counts on every line and G = −5.30 (its solver stops 0.009 nats from the first).

**Gate.** The plan asked for at least 20 later times after a coda (47), on at least 3 dates (4), with at least 5 restarts and 5 non-restarts (4 and 43). The restarts were too few, so the plan calls the result **inconclusive**. It is not counted as a failure. All four pass conditions failed as well, so the result would not have passed even without the gate.

## What the codas are (post hoc, decides nothing)

[posthoc.txt](../../experiments/caller-pause-resume/posthoc.txt) counts the own codas behind these forecast times. Per-coda rows are withheld, because they would locate single clicks of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales):

- **Development: 71 of 76 codas came while the whale was rising** (1.01 to 1.89 m/s up), 70 of them 120 s or more after its last click. All 71 reached 10 m before clicking again. The other five are one bout of sw14_106b sinking at about 1.2 m/s, and clicks started again later in the same dive.
- **Later dates: 37 of 40 were rising (1.04 to 1.65 m/s up), and all 37 reached 10 m before clicking again.** The other three are one sinking bout of sw16_103a, and clicks started again within 30 s. On these dates every other own coda is followed by its next click more than 500 s later, so the 4 later grid times with a restart after a coda belong to this bout.
- So the cue rows are mostly **codas on the last climb**, which the rival already marks by vertical speed and pause length. On development the coda added a strong "no restart" (0 of 73) that the rival could not quite reach. On later dates the model became too sure of it. It predicted 2.7% restarts after a coda where 8.5% happened. The date of the sinking bout, sw16_103, lost 5.58 nats.
- Two bouts (one per date group) are real codas **in the middle of a hunt**. Both were followed by renewed clicking later in the same dive. Two bouts cannot test anything.

## What this shows and what it does not

- **It does not show that codas say nothing about the caller's clicking.** Codas inside a hunt are too rare here to test. Off these 22 tags we found two bouts.
- **It does show a trap for this kind of test.** A coda deep in a silent stretch is mostly a whale on its way up. A forecast that skips vertical speed and the climb would credit the coda with the end of the hunt. Here the rival included both, and the coda gained nothing on new dates.
- **Coverage.** S19A rows on several tags cover only part of the record (sw14_119a/b, sw15_078a, sw15_097a, sw15_100a, sw16_115b, sw16_134a span less than 1 h, see posthoc.txt). Forecast times were limited to the stretch between a tag's first and last row. Gaps inside that stretch may still hold own codas that nobody annotated. Missing rows are not silence. sw16_133b has S19A rows but no `Focal` values, so the scorer skips it. Its 133a partner of 12 May 2016 is used.
- **Rows two tags both list.** 159 own codas are also credited to another tag of the same day (same click count, within 5 s on tag-on time). None falls on a forecast time. sw16_133a has no tag-on time, so its codas could not be checked.
- **Clocks.** S19A, S429C and S06 share the tag's own seconds (as in [T-2152](../failed/coda-then-hunt.md)). The median depth difference at clicks is 0.14 to 1.35 m on 20 tags, and 8.2 and 8.5 m on sw16_115b and sw16_134a. Neither of these two has a forecast time with a coda. 18,153 clicks of sw15_078c lie past the cut at 16,346 s and have no depth.
- **Dates.** The later dates are not new encounters. W02, F04, T-2152, #3269, #3270 and #3254 used them for other outcomes. No study before this one read whether clicks start again after a deep own coda.

## Closest work

- [T-2152 · coda then hunt](../failed/coda-then-hunt.md) (merged): an own coda on the way down and the first search clicks. It made its rule on all 21 Dominica tags. Here the same tags are used after the first click, in pauses.
- [T-2415 · coda impact on active echolocation](../failed/coda-echolocation-pause.md) (merged): a **heard** coda during active clicking and slowing over 10 s, on 7 reused dates.
- [T-3097](../failed/hunt-gap-timing.md) (merged): click gaps and the end of the hunt, without codas.
- Open [#3191](https://github.com/DenisSergeevitch/whales2human/pull/3191): the listed next search click after a heard coda. That is the listener side during active search, not pauses.
- Open [#3270](https://github.com/DenisSergeevitch/whales2human/pull/3270): an own deep coda and change in vertical speed. #3254: deep coda length and time to surface. #3269: a descent coda and hunt length. #3279: a partner's coda and the listener's first click. #1635: search pauses and the other tag rising. #3159: gaps in other whales' clicks after coda starts.

## Next test

Codas made **while still sinking or level in the middle of a hunt** (vertical speed ≥ 0, regular clicks within the last 2 minutes) are the only ones that can answer this. Off Dominica we found two bouts in 22 tags. A test needs tags with complete coda annotation over whole dives, perhaps the 2018 May tags of [S04](../../SOURCES.md#s04-may-recordings) once their files are placed on the tag clock. The rule fails if clicks start again within 30 s after such a coda no more often than at matched silent times.
