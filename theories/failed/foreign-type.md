# Does a tagged whale take up a coda type it has not been using, right after another whale makes it?

@aklto with Claude Code (Claude Opus 5.5) · branch `listener-foreign-type` · 26 December 2026 · **exploratory** (every date is spent or development) · [Plan](../../experiments/listener-foreign-type/plan.md) (committed before any score) · [Program](../../experiments/listener-foreign-type/score.py) · [Output](../../experiments/listener-foreign-type/results.txt) · [Post hoc output](../../experiments/listener-foreign-type/posthoc.txt)

**Not found, and only large effects are excluded.** The Listener stage's **found** check does not pass. After another whale's coda of a type the tag wearer had not used in its last five codas (a *foreign* type), the wearer's next coda had that type **once in 75** informative cases. The other foreign types recorded in the same minute predict **2.18** (exact one-sided p = 0.94). Across all 162 foreign cues, the wearer took up the cue type 4 times (2.5%).

**Read this with the review checks below.** After review we counted what the 75 are made of. In 69 of them the wearer's next type was neither the cue's nor any decoy's, so the comparison rests on **6** targets. Over all 162 foreign cues the wearer moved to a type outside its last five only **24** times, and **4** of those 24 were the cue's type. Three of the four had no decoy type and so were outside the scored set. The low take-up mostly reflects how rarely the wearer leaves its recent types at all. We have no chance level for 4 of 24.

## The question and the comparison

Earlier tests asked whether the type another whale just made improves a forecast of the wearer's next type. They pooled every cue, and most cues share a type with the wearer's own habit (see the [coda-choice guide](../current/coda-choice-summary.md)). The [planted-answer study](../current/planted-answer.md) showed that pooled tests miss rare copying. The guide asks for cases "where the two histories disagree, including uncommon counts". This test scores only those cases.

- **Cue:** the credited non-wearer coda (`Focal == 0`) that immediately precedes a wearer coda (`Focal == 1`) in the same excerpt (`REC`), ends before it starts and ends at most 10 s before it starts. Its type must be outside the wearer's last five types. At least two earlier wearer codas in that excerpt are required.
- **Outcome:** the wearer's next coda has the cue's type (`guy_coda_type`).
- **Comparison:** the other foreign types that non-wearers made in the preceding 60 s, before the cue. If the latest coda is not special, each type in this set is equally likely to be the one heard last. The expected count is Σ 1/|S| over targets whose type is in the set S. The null distribution is exact (Poisson-binomial). This keeps the wearer's history, the group's repertoire and the minute's mix the same for the cue and the decoys.
- **Rival it cannot remove:** the latest cue is always nearest in time. A mix that changes within seconds would favour the cue. That bias works **for** the hypothesis, and it still failed.

## Data and credit

[S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag et al. table of Dominica Sperm Whale Project / Project CETI tag recordings 2014–2016, SHA-256 `17b37605…` checked by the program. One table, so no clock offsets. The wearer credit `Focal` comes from the annotators. It is usually reliable because the wearer is loud on its own tag, but it is disputed on 29 April 2014 ([T-1443](wearer-heard-type.md)) and `sw061b` label 2 may hold two voices ([T-2524](../current/second-voice.md)). Non-wearer codas pool every other whale. A recorder hearing a coda does not show that the wearer heard it.

**Rows on two tags.** On two-tag days one call can appear on both tags ([open #3074](https://github.com/DenisSergeevitch/whales2human/pull/3074): 454 of 3,933 rows). Each target is a wearer coda on its own tag, so a call is never a target twice. A cue on one tag can be the other wearer's coda. Uncertainty is therefore computed over **connected groups**: tags joined by a shared date or a shared wearer `IDN`, which gives 7 groups. S4 keeps one tag per date.

## Counts

| Stage | Count |
| --- | ---: |
| Wearer codas | 1,423 |
| No earlier coda in excerpt | 101 |
| Previous coda not a credited non-wearer coda | 541 |
| Cue overlaps the target | 316 |
| Cue ended more than 10 s before | 6 |
| Fewer than 2 earlier wearer codas | 67 |
| Cue type among the wearer's last five (not scored) | 230 |
| **Foreign cues scored** | **162** |
| No other foreign type in the minute (no comparison; 3 adopted) | 87 |
| **Informative targets** | **75** (11 dates) |

## Result

| Set | N | Adopted M | Expected E | p |
| --- | ---: | ---: | ---: | ---: |
| **Primary** | 75 | 1 | 2.176 | 0.943 |
| S1 echo screen (none flagged) | 75 | 1 | 2.176 | 0.943 |
| S2 decoy window 20 s | 47 | 1 | 1.500 | 0.875 |
| S3 without 29 April 2014 | 74 | 1 | 2.176 | 0.943 |
| S4 one tag per date | 59 | 0 | 1.676 | 1.000 |
| S5 own last coda < 10 s before | 66 | 1 | 2.033 | 0.933 |
| S5 own last coda ≥ 10 s before | 9 | 0 | 0.143 | 1.000 |
| Development dates | 59 | 0 | 1.676 | 1.000 |
| Later dates | 16 | 1 | 0.500 | 0.500 |
| P1 placebo: a later non-wearer coda takes the wearer's new type | 53 | 3 | 2.976 | 0.632 |

Group bootstrap of (M − E)/N: −0.016 (95% −0.034 to +0.029). Without `sw061b` (39 targets, the largest group by size) M − E is +0.36. Without the group with the largest M − E, which holds the single adoption, it is −1.68. The exact p treats targets as independent. 39 of 75 targets sit on one tag, so that p is too narrow. It does not decide the verdict, because M < E. Pass conditions: 1 true (≥ 20 targets on ≥ 3 dates), 2, 3 and 4 false. The program prints `FOUND: NOT PASSED`.

**The single adoption** is on 10 April 2015 (`sw100b`, t = 10,056.67 s). A non-wearer `1+1+3` came when `1+1+3` was not among the wearer's last five types, and the wearer's next coda was `1+1+3`. The full list of 75 cases is in the [output](../../experiments/listener-foreign-type/results.txt). 39 of them are on one tag, `sw061b`, on 2 March 2015.

## Independent recount

[check.py](../../experiments/listener-foreign-type/check.py) was written by a separate agent from the plan text alone, without seeing `score.py` or any output. Its [output](../../experiments/listener-foreign-type/check.txt) matches every stage count, N = 75 on 11 dates, M = 1, E = 2.176, p = 0.9429, the per-date table, the placebo (53, 3, 2.976, p = 0.6323) and the verdict. It omits the bootstrap and S2–S5, and does not check the SHA-256. It reads the same table, so it checks the arithmetic, not the data.

## Rules settled while coding

Both were settled before the first run but were not committed as a dated note before it, so they are named here.

- The plan defines the placebo P1 for "t", the scored target. The program uses exactly the 162 foreign-cue targets of the primary, not every wearer coda.
- The table holds at most 40 click intervals. For codas of more than 41 clicks the echo screen compares the first 40. No target was flagged by the screen, so this changes nothing.

## What this cannot show (post hoc, added after the score)

These checks were added after the primary result and are written by the program to [posthoc.txt](../../experiments/listener-foreign-type/posthoc.txt):

- **How rare is take-up?** 4 of 162 foreign cues, one-sided 95% upper bound **5.6%**. This is a raw rate. It does not subtract chance.
- **What could the test detect?** Five adoptions were needed for p < 0.05. When a copy rate is planted among the 75 targets, the test finds a 5% rate in 51 of 1,000 simulated data sets (no better than chance), 10% in 502, 20% in 988 and 30% in all 1,000. The simulation treats targets as independent, so it overstates power a little. So this test excludes take-up of 20% or more of foreign cues. It says nothing about rates near 5%.
- **The latest-cue comparison.** A wearer that copies any recent foreign type, not only the latest, would not show up here. The raw rate above bounds that case too: 4 of 162.

## Checks after review (post hoc after review)

Added after a reviewer agent read the branch. The program writes them to [review.txt](../../experiments/listener-foreign-type/review.txt). The earlier outputs are unchanged.

- **What carries E.** 6 of the 75 informative targets have a type inside the candidate set: four on `sw061b` (2 March 2015), one on `sw078a` and one on `sw100b`. All of E = 2.176 comes from them, and they hold the single adoption. The other 69 add 0 to both M and E. The planted-rate power above plants copies among all 75. That is a fair model of copying, but it does not change the fact that the observed comparison rests on 6 cases.
- **How often the wearer switches at all.** Of the 162 foreign-cue targets, the wearer's next type was outside its last five 24 times. 4 of those 24 were the cue's type: `sw090a` 31 March 2015 (`5R2`), `sw100b` 10 April 2015 twice (`5R1`, `1+1+3`) and `sw119a` 29 April 2014 (`1+1+3`). Only the 10 April `1+1+3` case had a decoy and was scored. The 29 April 2014 tags carry disputed double credits.
- **The placebo under the other reading of the plan.** Using every wearer coda with at least two earlier wearer codas, not only the 162 primary targets: 182 informative, M = 7, E = 6.226, p = 0.436.
- **Recount independence.** The recount agent was told to read only the plan, and not the program, its outputs or this page. The page was committed 85 s before `check.py`, so commit order cannot prove that instruction was kept. P1 is the only number that depends on the reading the page names.
- **Shared calls across tags.** The echo screen compares a target only with its own cue. A cue or decoy that is the other wearer's coda seen on this tag is not screened. Open #3074 reports that the same-count, 2 ms rule misses about one duplicate pair in four.

## Reading

When another whale's coda was of a type the wearer had not been using, the wearer's next coda had another type in 158 of 162 cases. In 138 of them, though, the wearer simply stayed with one of its own last five types. Only 24 times did it move to a new type, and 4 of those were the cue's. So the data show a strong habit of repeating recent own types, as in [T-896](heard-count.md) and [T-1443](wearer-heard-type.md). They do not show whether the rare switches follow the cue: the frozen comparison could use only 6 of them. This is not evidence about whether the wearer heard the cue, and it is not a timing result.

## Closest work and dates already used

- Merged: [T-1443](wearer-heard-type.md) (S19A wearer types, all cues pooled, −0.0286 bits); [T-252](cross-transition.md); [T-1533](content-test.md) (S19A and S04); [T-1280](repeat-dose.md); [T-896](heard-count.md); [T-269](../current/tempo-following.md) (tempo; the shared moment explains it); [T-2806](../current/planted-answer.md). All used the same S19A dates (2014-04-16 to 2016-05-13). Nothing here is a new encounter.
- Open: #317 (copying the type just heard, S01 roles, retired), #4 (F05), #3192 (T-1443 follow-up on the wearer's earlier sequence), #3155 (T-1280 call order), #3280 (ornament echo, S01, inconclusive), #422 (repeat vs copy of count), #1956 (return-to-type under S19A label disagreement; a wearer returning to its own type, no heard cue), #3194 (ordered coda resemblance and the next marked wearer; who calls, not which type), #3074 (rows two tags share). The same owner's #3260 and #3272 use the S19A tag pairs for movement and for a natural experiment, not for type. None restricts to foreign types or uses a same-minute decoy set. *(#1956, #3194, #3260 and #3272 added after review.)*

## Next test

Condition on the switch. Among wearer codas whose type is new to the wearer, ask whether the new type is the latest foreign cue's type more often than the types of the other foreign codas of the minute, with a chance level for 4 of 24. Use new encounters with each whale credited on its own tag, since every S19A date is now spent for this question as well.
