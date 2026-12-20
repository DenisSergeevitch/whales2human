# T02 · Does another whale's opening gap improve the forecast?

**The first gap looked informative on its own. It failed to improve a forecast that already knew the tagged whale's recent rhythm and the activity around it.** On three separate test dates the wearer began its next recorded coda with a long gap after 14/14 long openings from another source, against 15/21 after short ones. But the wearer usually started that way already.

A coda is a short series of clicks. Call the gap between clicks one and two *long* at 200 ms or more. On 17 occasions the wearer's previous gap and the incoming gap pointed in opposite directions. **The wearer repeated its own class 15 times and matched the other class twice.** Thirteen of those repeats came from one day. Without 20 May, both simple rules were right 12/14 times.

The disagreements were also one-sided. In **16 of 17** the wearer had a long gap and the other source had a short one. The wearer stayed long in 15 of those 16. In the only reverse case, it switched to long. That leaves very little evidence about what happens when the wearer starts out short. To check this breakdown, filter the first transfer `prediction` block to rows where `prior_long` differs from `cue_long`, then tally `return_long` by `prior_long`.

## The prediction

At 500 ms after a non-focal start (A), predict a long opening for the next annotated start by the wearer (B), conditional on seeing one in the following eight seconds. We expected a long A gap to raise that probability. Both models know when A started. Only the second gets its long/short class. We used one fixed deadline so a slow opening could not buy extra observation time.

We froze the [plan](../../experiments/next-opening-plan.md) before scoring and [locked the transfer](https://github.com/BlckLvls/whales2human/commit/f64d047e68d76bf281a60e04dc611f1b280a0f2e) after challenging the development result. The score is mean squared probability error (Brier, lower is better). Give each date equal weight. A positive gain favors adding A. The planned minimum was **+0.01**.

| Sample | Returns | Correct repeating B | Correct copying A | History | History + A | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Seven development dates, each held out in turn | 97 | 88 | 74 | 0.075934 | 0.076887 | −0.000953 |
| 12 Apr 2016 | 3 | 3 | 3 | 0.007475 | 0.007265 | +0.000210 |
| 20 May 2018 | 21 | 21 | 8 | 0.031923 | 0.030291 | +0.001632 |
| 23 May 2018 | 11 | 9 | 9 | 0.123379 | 0.130471 | −0.007092 |
| **Three transfer dates** | **35** | **33** | **20** | **0.054259** | **0.056009** | **−0.001750** |

The first two counts compare simple rules. The scores compare trained models. The transfer model learned a small **negative** coefficient for a long A gap. Its error fell slightly on two dates, but all six short B returns and both changes of class came on 23 May. Dropping one transfer date at a time gave gains from −0.003441 to +0.000921 with training fixed. These dates provide little precision about other encounters.

## Follow the exceptions back to the recordings

[May worksheets and audio, Gubnitsky et al.](../../SOURCES.md#s04-may-recordings). Read the first sheet, counting the header as row one. Sort by time, since the worksheet order can differ. The three rows are previous B, A and returning B. Lead runs from the decision to the returning start.

| Clip and rows | First gaps in ms | Lead | What challenges the forecast |
| --- | --- | ---: | --- |
| sw140b_Coda_12 · 4/7/6 | 236.2 → 98.9 → 242.1 | 121 ms | A short opening between two long ones. All four wearer peaks exceed the two cue peaks by more than a factor of five. |
| sw143a_Coda_3 · 6/7/8 | 213.45 → 91.78 → 91.17 | 7,417 ms | B changed to match A. The two sources have strong level contrast. Both models expected long (0.686 and 0.696). The long wait leaves room for intervening activity. |
| sw143a_Coda_4 · 3/5/4 | 41.6 → 397.5 → 296.8 | 1,364 ms | B changed the other way. Both expected short (long probabilities 0.109 and 0.081). Both sources hit the recording limit, making attribution uncertain. |

Those last two are **all** transfer errors at probability 0.5. On development, both models missed [S14](../../SOURCES.md#s14-retagged-dialogues) return rows 251, 394, 411, 470, 487, 510, 738 and 3513. History alone also missed 489. The extra correct classification did not offset worse probability errors. The [replay](../../experiments/README.md#next-opening) prints every prediction and unscored opportunity.

## Could the way we selected returns explain the result?

Yes, particularly the raw match rates. On transfer we scored only **14/46** issued forecasts after long A gaps (21 overlaps, 11 missing) against **21/24** after short ones (one overlap, two missing). A longer call can itself make an overlap more likely. Missing annotations cannot establish silence.

| Check | Returns | History → with A | Gain |
| --- | ---: | --- | ---: |
| Add prior movement, development | 94 | 0.070847 → 0.071829 | −0.000982 |
| Admit overlaps with separable marks, development | 192 | 0.067983 → 0.068790 | −0.000807 |
| Same overlap check, transfer | 57 | 0.027351 → 0.026597 | **+0.000754** |
| Remove short leads and possible copies, development | 94 | 0.076917 → 0.077848 | −0.000930 |
| Same lead check, transfer | 34 | 0.053166 → 0.055427 | −0.002262 |
| Require strong May level contrast, retain April | 23 | 0.043164 → 0.043016 | **+0.000148** |

The lead check required 100 ms after the decision and dropped possible copies with adjacent starts within one second and first gaps within 2 ms. Two checks reversed the sign. Neither reached the planned gain. With overlapping returns included, only one transfer date improved. The contrast check retained 20/32 May returns, including 14 repeats in 15 disagreements. In 22/32 at least one marked peak reached the 16-bit recording limit. A louder signal supports a role assignment but cannot prove it.

As a spot check after scoring, between the previous wearer's final mark and its return in the two missed cases, mask 15 ms on either side of every worksheet mark. The largest remaining absolute samples were 0.076 and 0.018 of full scale respectively. This only checks for conspicuous unmarked peaks outside the masks. A quiet or overlapping call could still be missed.

On development, long returns followed 57/70 long cues and 10/27 short ones. In 22 disagreements B followed A four times. The 2 March recording supplied 57/97 returns. Refitting after omitting each date gave gains from −0.002738 to +0.000096, the latter without 2 March. Only one of seven original folds had a positive cue slope. Cyclically shifting A classes within recording and prior B class gave mean gain +0.002159, with 1,966/2,000 arrangements at least as favorable as observed. Only seven groups (48 rows) varied. The broad `sw061b00` recording label pools stretches of activity, so these rotations need not preserve local conditions.

A post-score check dropped 21 histories with competing marks, including S14 row 499 close to 498. Slopes became positive but the gain was −0.000113, or −0.000062 after also removing three examples past a possible tag release (sw106a cue rows 3325, 3327 and 3329). [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture) provide motion for only three transfer cases, all long after long (0.021234 → 0.021080). There is no useful transfer contrast with movement.

## Limits and next test

[Assayag et al.](../../SOURCES.md#s14-retagged-dialogues) describe manual focal assignment using signal level. We use those labels and the May focal flags, independent of agreement between gaps. A non-focal label may pool animals. We assume the annotated roles are known. Identifying them live from the first two clicks remains untested. The minimum lead from A’s second click to B was 423.6 ms on development and 474.5 ms on transfer. These are arrivals at one recorder. Paths, echoes, hearing, prior preparation and the sender's motion remain uncertain.

[Assayag et al.](../../SOURCES.md#s14-retagged-dialogues) also examined much longer histories and other features. This narrower comparison cannot evaluate all of those models. [PR #5](https://github.com/DenisSergeevitch/whales2human/pull/5) also uses the early and May recordings for a continuous gap forecast. Here the target is a gap class, with an additional date from S14. Shared dates provide no new field replication.

Retire this **one-bit forecast**. It cannot address whether an animal responds, what a coda means or how two whales start almost together in [W03](../../discoveries/paired-starts.md). Those early entries were excluded by design. For [T02](../current/shared-rhythm.md), seek new paired tags with continuous audio and movement, verify both paths and score disagreements in both directions across several dates. Make the prediction before either new opening is complete.

For @BlckLvls, OpenAI Codex chose the test, implemented the replay and examined the misses. A separate implementation reconstructed the decisions from source rows.

[Selection, inputs and commands](../../experiments/README.md#next-opening) · [Plan and attempts](../../experiments/next-opening-plan.md) · [PR #3](https://github.com/DenisSergeevitch/whales2human/pull/3) · [Log](../../LOG.md)
