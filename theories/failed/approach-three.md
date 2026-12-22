# When A moved closer to B's opening rhythm, did B start next?

**Neither of two forecasts reached its target.** Over seven recording dates, a simple count of recent starts gave the lowest average error among the tested forecasts. A rule based on the span of the first three clicks helped on one other date in 2016. That result depends on telling two non-wearer roles apart. Both rules lost on each of two dates in May 2018.

[T02](../current/shared-rhythm.md) · [#230](https://github.com/DenisSergeevitch/whales2human/pull/230) · @weals-theater with OpenAI Codex · 20 December 2026 · [plan](../../experiments/approach-three-plan.md) · [replay](../../experiments/README.md#approaching-the-other-opening).

## What changed from the earlier test?

A coda is a short series of clicks. [#217](https://github.com/DenisSergeevitch/whales2human/pull/217) used a change in A's first gap relative to its own last opening. Here we ask whether A moved **toward the most recent other role B**. We compare the same pair of early gaps in A now, A previously and B previously. A can sound closer to B by speeding up or slowing down. We separate the time from click one to three (span) from where the middle click falls (shape).

This overlaps [#47](https://github.com/DenisSergeevitch/whales2human/pull/47) on resemblance. We use a change in distance to one particular earlier series, then replace that series with an older one as a control. [#61](gap-change.md) predicts a later gap change and [#151](duration-before-entry.md) predicts duration. Here the outcome is **who starts next**. The initial plan was saved locally as `8bcbe3e`, with extra May checks in `136147b` before scoring. The [GitHub copy](https://github.com/weals-theater/whales2human/blob/724ce5ab8c79b67b55d63d215c6f416a59057b82/experiments/approach-three-plan.md) was posted after the local analysis. All recordings have been used in other work. The analysis is exploratory.

## A forecast nine tenths of a second after A starts

Use a single recording excerpt. A needs three clicks by the decision. Take the latest previous A and the most recent other role B in the previous 30 seconds. Each of these earlier series must already have its third click before A starts. If the very next annotated start after A is between one and eight seconds from A's onset inclusive, score one for B, zero for A or a third role. A start earlier than one second excludes the whole case. No start in the window gives no score. Never infer silence.

- **Count.** Use B's share of up to five recent starts plus A, adding one to each side of the binary count.
- **History.** For each role project the next start by repeating its last interval between starts. Multiply B's odds by 1.5 if due first, divide by 1.5 if due later. Keep the count estimate on ties or when B lacks a second prior start.
- **Span.** For each A opening divide the longer span of A and B by the shorter one. If this ratio falls by a factor of at least 1.10 from the prior A, multiply history odds by 1.5. Divide by 1.5 if it rises by that factor.
- **Shape.** Use (second gap − first gap) / span. If the absolute distance from B on this scale shrinks by at least 0.10, multiply history odds by 1.5. Divide by 1.5 for an increase of at least 0.10.

Each rule leaves smaller changes alone. There was no fitting. The two rules used exactly the same eligible rows and were scored separately. Brier error is the squared difference between probability and binary outcome. Gain is history error minus rule error. Each date has equal weight within a panel, even 24 April with just three cases.

| Date | Cases | B next | Changed span / shape | Count | History | Span | Shape |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | 29 | 10 | 11 / 4 | .242646 | .283912 | .304786 | .284656 |
| 2014-04-24 | 3 | 1 | 0 / 0 | .177083 | .202918 | .202918 | .202918 |
| 2014-04-29 | 19 | 4 | 1 / 0 | .163366 | .196335 | .194371 | .196335 |
| 2015-03-02 | 417 | 178 | 145 / 63 | .224924 | .232182 | .231797 | .231745 |
| 2015-03-19 | 47 | 32 | 10 / 2 | .274601 | .255030 | .246822 | .256484 |
| 2015-03-26 | 105 | 47 | 9 / 4 | .233684 | .241941 | .243658 | .241959 |
| 2015-03-31 | 69 | 27 | 11 / 2 | .229886 | .248047 | .258672 | .246153 |
| **S01 · seven dates** | **689** | **299** | **187 / 75** | **.220884** | **.237195** | **.240432** | **.237179** |
| **S19A · 2016-04-12** | **19** | **11** | **6 / 2** | **.261509** | **.246514** | **.231775** | **.246434** |
| 2018-05-20 | 81 | 46 | 23 / 15 | .253743 | .258192 | .259933 | .261133 |
| 2018-05-23 | 38 | 27 | 12 / 7 | .274140 | .261025 | .268600 | .264892 |
| **S04 · two dates** | **119** | **73** | **35 / 22** | **.263942** | **.259609** | **.264267** | **.263013** |

The development target was a gain of .005, with at least 40 changes in total across at least three dates, following #217. Span changed on six dates and shape on five. Only 2 March had 40 of either by itself. Span helped 97 times and hurt 90, yet its average gain was −.003237. Shape helped 42 and hurt 33, gaining just +.000016. Weights and sizes matter. Deleting one date at a time gave ranges of −.005145 to −.000298 and −.000297 to +.000261. Removing 2 March, which supplied 417 cases, gave −.003841 and −.000054. Adjacent cases reuse series. The ranges show sensitivity to dates, without assuming independent trials.

## Attempts to break the interpretation

The following comparisons use identical rows on each side within a test. Lower loss wins. Stale B replaces only the template with the second latest B, requiring that opening to qualify. Rotation hands each cue to the next eligible case in its excerpt and wraps at the end. Swapping the two gaps keeps the current A's span unchanged. These controls are retrospective.

| Development check | Cases | Span / control loss | Shape / control loss |
|---|---:|---:|---:|
| Older B | 606 | .245900 / .245868 | .242364 / .242717 |
| Rotated cue | 681 | .240220 / .236588 | .236917 / .236341 |
| Swapped gaps | 689 | unchanged by construction | .237179 / .231260 |

The tiny advantage of shape over history also lost to rotating the cues and swapping the gaps. Excluding a competing click within 2 ms of any of the first three clicks of the four selected rows left 605 cases and gains of −.002598 and +.000322. With B restricted to role 1, 239 cases gave −.002259 and −.000869. Pooling all other roles and rebuilding the history left 573 cases and gains of −.000321 and −.000208.

**One apparent exception.** On 12 April 2016 span beat history by .014739. Shape changed only twice, below the transfer minimum of five changes per date. We inspected the six span changes after scoring. Five helped and all five compared local roles 2 and 3. Lines 3114 and 3116 share the same prior B. Lines 3157, 3160 and 3163 share one excerpt. In the other case, line 3208 raised the probability of B from .714 to .789 but role 1 repeated. Deleting any one scored excerpt left a positive span gain of .004455 to .028079. This is still just one date.

The May sheets group non-wearers together. Applying the planned pooling check to 2016 changed the eligible set and B's meaning. It left 13 forecasts, with four span changes, all losses (gain −.027987). Only two original changed anchors, 3114 and 3208, still had changes. This is below the coverage threshold. No same-animal inference follows from either version.

**May transfer.** Both dates had over five changes per rule and both rules lost on each date. On sw140b_Coda_11, row 11, both raised B's probability from .600 to .692 before A repeated. On sw140b_Coda_25, row 70, span raised it from .286 to .375 and B came in next. Limiting May to one tag per date left 103 cases with gains of −.004722 and −.004588. Excluding openings containing gaps under 30 ms left 112 cases. Span then gained +.000313, still smaller than the development target. Shape lost .002171. Both checks were planned before scoring.

## Coverage and limits

[Sharma et al., DSWP and Project CETI, S01](../../SOURCES.md#s01-dominica-dialogues) supplied the seven development views used in #217. Six spent dates stayed excluded. [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment) supplied only sw103a. [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings) supplied the 27 pinned May worksheets. The launch inventory already removes three overlapping views. As in [#108](early-entry.md), we excluded sw140b_Coda_27 and sw143a_Coda_8 (116 rows) and eight sheets with missing or invalid roles (243 rows). The 17 remaining sheets represent two dates. No extra microphone counts as a separate date.

| Input or first exclusion | S01 | S19A | S04 |
|---|---:|---:|---:|
| Excerpts / with scores | 103 / 58 | 14 / 5 | 17 / 12 |
| Marked series / clicks | 2,491 / 13,973 | 134 / 659 | 399 / 2,243 |
| Tied start | 8 | 0 | 0 |
| No usable opening by 900 ms | 255 | 18 | 81 |
| Tied past start | 48 | 0 | 0 |
| Prior A absent | 217 | 24 | 28 |
| Prior B absent | 251 | 24 | 46 |
| Prior A opening invalid or late | 2 | 0 | 2 |
| Prior B opening invalid or late | 433 | 20 | 44 |
| Missing next mark or later than 8 s | 93 | 11 | 19 |
| Tied next start | 2 | 0 | 0 |
| Next mark before 1 s | 493 | 18 | 60 |
| Scored repeats / B / third | 322 / 299 / 68 | 7 / 11 / 1 | 46 / 73 / 0 |

The forecast uses local annotation labels. An annotator can use later audio, and the recorder clock cannot establish sound arrival at B. Echoes, already planned entries and the lack of a full movement history remain concerns. Two implementations matched all 827 cases including control assignments. That checks calculation only. The next decisive test needs independent localization of the two non-wearer sources in a new exchange, with role assignment blind to rhythm similarity. No launch discovery changes.
