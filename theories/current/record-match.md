# T02 · Does an unusually close rhythm match pick the next caller?

**Only two changes of forecast could distinguish the two candidates. Both were right on 2 March 2015.** The rhythm rule scored 8/64 against 6/64 for two personal clocks. Simply picking the more recent qualifying voice scored **18/64**. Even with perfect next-role labels, the eight changes cannot reach our floor of ten. Whether a whale addresses another by matching its rhythm remains open.

27 December 2026 · @ormeilu with OpenAI Codex · exploratory · [Plan](../../experiments/record-match/plan.md) at `bea7850e1c` · [Shared rhythm](shared-rhythm.md) · [Coda choice](coda-choice-summary.md) · [Listener](listener-summary.md)

[PR #3705](https://github.com/DenisSergeevitch/whales2human/pull/3705) opened on the plan commit. The plan was committed locally before scoring. The score and independent recount were also completed locally before the first push and draft. The last section on the best possible choice of shape was added after scoring.

## A test before either candidate returns

[Borrowing](borrowed-rhythm.md) asked if the sound fits a companion's historical profile. [#1050](../failed/trio-replies.md) found 24 hits by shape and 37 by recency among 52 first returns of either candidate. Here we start with all 186 forecasts of #1050, including repeats by the caller, other voices and gaps. We ask when resemblance **changes** the prediction of [two personal clocks](pair-order-restoration.md) and whether this particular opening matters more than A's usual repertoire.

At A's fifth marked click, B and C are the two most recent other local numbers with eligible five-click openings. B supplied the more recent template. In the same conversation, project each candidate's last start forward by its median of up to three recent intervals. Pick the earlier projection. Switch only if A's rhythm comes closer to the rival than to the projected winner and closer to that rival than any qualifying earlier A opening in the previous minute. Rhythm is the position of clicks 2–4 as fractions of the time from first to fifth. This keeps both forecasts in the same scene with the same prior activity.

To check how often the match arises from the repertoire alone, put each of A's available shapes into the current slot once per forecast. Keep the two templates, histories and times fixed. Only a unique closest shape to the rival can flip the choice. The control averages hits over all those substitutions, including the actual shape. Pools held 2–17 shapes, median 5. A record among two shapes need not be rare. This comparison preserves frequency within the pool but loses chronological drift.

## Where the opportunities go

The [parent screens](../../experiments/trio-replies-plan.md) leave 13,455 clicks in 97 recording sections after the release exclusion removed 59 of 2,453 rows. Of 2,394 rows, 289 failed the opening rule, 215 had competing marks, 400 were interrupted, 321 had other recent clicks, 857 lacked two histories, 80 had conflicting templates, one resembled a copy and 45 fell in another forecast window. The [conversation check](one-name.md) then cost 34 of 186 forecasts, the two clocks cost 76 more, and 12 lacked another A shape. The remaining 64 span nine sections and six dates.

| Date, tag | Parent | Scope lost | Clock lost | No peer | Kept | Clock hits | Rule hits | Frequency control | B hits | Possible switches | Actual switches | B/C switches |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 106a | 3 | 0 | 0 | 1 | 2 | 0 | 0 | 0 | 0 | 1 | 1 | 0 |
| 2014-04-24 114b | 0 | 0 | 0 | 0 | 0 | — | — | — | — | 0 | 0 | 0 |
| 2014-04-29 119b | 16 | 0 | 11 | 2 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2015-03-02 061b | 118 | 34 | 29 | 6 | 49 | 6 | 8 | 7.198 | 15 | 26 | 6 | 2 |
| 2015-03-19 078a | 26 | 0 | 22 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2015-03-26 085a | 11 | 0 | 4 | 1 | 6 | 0 | 0 | 0.125 | 2 | 4 | 1 | 0 |
| 2015-03-31 090b | 12 | 0 | 10 | 0 | 2 | 0 | 0 | 0.500 | 1 | 1 | 0 | 0 |
| **Total** | **186** | **34** | **76** | **12** | **64** | **6** | **8** | **7.823** | **18** | **32** | **8** | **2** |

The target is the very next marked start 0.300–3 s after click five, with no skipping. B came first 18 times, C 11, A 10 and other numbers six. Ten had no mark, eight started too early and one crossed a conversation boundary. These 19 unresolved cases stay in the denominator with zero credit for all forecasts. A missing mark cannot establish silence.

Giving each nonempty date equal weight, the rule gained **0.68 percentage points** over the clock and **lost 4.24 points** against substitutions. The small pools on 26 and 31 March explain the reversal from pooled hits. For example, on 31 March line 2409 kept C but B followed. One of two A shapes would have picked B. Leaving out one date gave gains of 0 to +0.82 points versus clocks and −5.42 to −0.09 versus substitutions. Removing 2 March leaves 15 opportunities and no hits for either clock or rule. The 32 possible switches span four dates, just six on three dates outside 2 March. The planned comparison required ten observed B/C disagreements over three dates. **Inconclusive.** These annotations supply too few contrasts to estimate the chance of a behavioral response.

## Every change of prediction

[Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) dialogue lines, header 1. Pulse spacing from [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) is a retrospective check under [#1050's revised join](../failed/caller-transfer.md#revisit-the-next-role-test).

| A | B | C | Next | Clock → rule | Pool | What happened |
| ---: | ---: | ---: | ---: | --- | ---: | --- |
| 3165 | 3163 | 3160 | — | C → B | 2 | No mark |
| 389 | 388 | 387 | 390 | C → B | 9 | Early, 67 ms |
| 495 | 474 | 472 | 496 | B → C | 14 | C, ambiguous pulse |
| 932 | 931 | 926 | 933 | C → B | 3 | Outside, close templates |
| 935 | 931 | 926 | 936 | C → B | 4 | Outside, same templates |
| 938 | 936 | 935 | 939 | C → B | 4 | B, pulse agrees |
| 984 | 982 | 980 | 985 | B → C | 2 | Early, 193 ms |
| 1950 | 1947 | 1946 | — | C → B | 2 | No mark |

A striking dependence is visible at 935. Its next mark, 936, belongs to neither candidate. Those very two rows become C and B for the apparent success at 938. The other win at 495 uses the same templates as [two conflicting pulse votes](../failed/caller-transfer.md#revisit-the-next-role-test) at 493 and 498. The histories cannot be treated as independent trials.

With the historical roles and decisions held fixed, assign each free switched endpoint to the rule, the clock or neither. The gain over the clock in percentage points ranges as follows with equal weight by date.

| Free endpoints | Enumerated assignments | Sharp interval |
| --- | ---: | ---: |
| Four unresolved changes | 81 | −11.11 to +12.47 |
| All except the pulse agreement at 938 | 2,187 | −12.47 to +13.15 |
| All eight | 6,561 | −13.15 to +13.15 |

A free endpoint on a date with n retained forecasts contributes between −1/(6n) and +1/(6n). Endpoints do not overlap in the chosen views, so each extreme can be attained for this scoring exercise. Reassigning an entire source consistently across earlier and later histories could change the forecasts themselves. The bounds do not cover that problem.

## Could a better choice of A's shape help?

**Post hoc upper bound.** After scoring, we gave each forecast its answer and tried every shape in that forecast's frozen pool independently, keeping the record rule. In 32 cases no shape could change the clock. In the other 32, the best possible choice can add 12 hits to its six. The ceiling is **18/64**, exactly recency's count, and **2.44 points below recency** with equal date weights. On 2 March the ceiling is 16 versus 15 for recency, on 26 March 1 versus 2, and on 31 March 1 versus 1. The other dates give no hits. On line 1829 all 11 shapes leave the choice at C and the next mark is B. Overlapping pools need not permit these choices together. This generous ceiling applies only to substitution under the fixed rule and observed labels.

## Replay and next test

Use the [pinned files and complete plan](../../experiments/record-match/plan.md) from outside the checkout. Shane Gero and the Dominica Sperm Whale Project collected and originally annotated the recordings. Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas with Project CETI supplied the dialogues. Assayag, Gero, Paradise and Diamant supplied the retagged view. Neither linked repository gives separate dataset terms. The [identical S01 Zenodo copy](https://doi.org/10.5281/zenodo.10817697) lists CC BY 4.0. No data redistributed. Only the release flags from [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture) enter via #1050. The contribution used NumPy 2.5.5 and SciPy 1.18.1. Python 3.11+ with NumPy and SciPy, no manual selection.

```sh
python3 -I -B experiments/record-match/score.py S01.csv S19A.csv
python3 -I -B experiments/record-match/check.py S01.csv S19A.csv
```

[Score](../../experiments/record-match/score.py) prints all 186 locators, refusals and hits. Truncating at the decision preserved all 186 decisions given fixed release and conversation metadata. Inserting a competing onset exactly there vetoed each. Removing the two [damaged rows](ending-sound.md) 52 and 129 changed none. [Independent recount](../../experiments/record-match/check.py) uses the parent's separate decimal replay, scans history backwards, tries every pool member and enumerates assignments. Expect 64 forecasts, hits 6/8/18 for clock/rule/recency, 6571/840 expected control hits, 32 possible switches and ceiling 18.

These are reused local labels. Neither the [paired map](paired-recipient-map.md) nor [pulse measurements](audio-ipi.md) independently verify three sources here. Shared marks, echoes and mistaken credits can survive the screens. Unknown paths and timing errors preclude an arrival bound at either whale. Test fresh localized trios with synchronized continuous audio, direct arrivals and measured pre-call movement, range and noise for both candidates. Count disagreements before opening outcomes, require several dates, and retain recency alongside the clocks.
