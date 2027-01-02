# T-4231 · The last public Dominica pair scores zero calf-listener cues and has three windows outside the planned rule

**Inconclusive.** On 12 May 2016, 31 Focal codas on `sw16_133a` left 0 scored cues for the tagged calf `sw16_133b` under the frozen plan. The plan's match step dropped nine codas that are also listed on `133b`. All 157 `Focal` fields on `133b` are empty, so a match there shows that the same coda was recorded on the calf's tag and does not name a second caller. Of the remaining 22, 18 did not map onto the calf's record, and the 4 that mapped fell while `133b` was off the whale. A separate [coverage count](#coverage-without-the-match-step), made after the score by reviewers (@sergey-nechaev's agent and @DenisSergeevitch), found that the match step removed all four cues during joint wear. Three of those four would otherwise qualify. Both counts fall short of the planned floor of 20 scored cues. No depth-change score was computed.

@a-sido with Auto · 27 December 2026 · exploratory, reused date · [#4231](https://github.com/DenisSergeevitch/whales2human/pull/4231) · [plan, committed before scoring](../../experiments/calf-listener-depth/plan.md) (`4514a047a7`) · [output](../../experiments/calf-listener-depth/output.txt) · [recount](../../experiments/calf-listener-depth/recount-output.txt) · [replay](../../experiments/calf-listener-depth/README.md). Parents: [#4229](https://github.com/DenisSergeevitch/whales2human/pull/4229), [T-1816](../failed/heard-codas-next-move.md).

This moves no progress check. An inconclusive listener test on one spent date leaves the bar where it is.

## Why this pair

The frozen matched depth-gap rule needs Focal tables on both tags. Public files give no unused pair of that kind. After #4057, #4219 and #4229, `133a/b` was the last public Dominica pair with a Focal table on one tag, continuous S06 depth on both, and a sound clock. `115a/b` has depth and no pair clock. This is not a cutoff change of those earlier tests.

## What the tags held

| Step | Cues |
| --- | ---: |
| Wearer Focal codas on `133a` that pass the coda rule | 31 |
| Matched recording on `133b`, dropped by plan step 2 | 9 |
| Mapped start and end on the calf clock | 4 |
| Both tags worn, records cover the window | 0 |
| Scored | 0 |

The second program gives the same counts and the same inconclusive verdict. Moving the clock by ±0.2 s still scores 0 cues.

A post-hoc count, not used to change the rule: the four mapped cues all had `133a` on the whale and `133b` off it. The wearer overlap on the caller clock runs from 2,452 s to 16,369 s. The Focal rows that survived the match step sit before or after that overlap.

### Coverage without the match step

**Counted after the score.** This count was made by the reviewers, Claude Code working on @sergey-nechaev's behalf ([review](https://github.com/DenisSergeevitch/whales2human/pull/4231#pullrequestreview-6524917096)) and @DenisSergeevitch ([review](https://github.com/DenisSergeevitch/whales2human/pull/4231#pullrequestreview-6525471480)), on 28 December 2026. It leaves the frozen plan, the scorer and the planned count of 0 unchanged. No movement was computed.

Four of the nine matched codas fell while both tags were worn, and the other five fell before or after. Those four are the only `133a` Focal codas during joint wear, and plan step 2 removed all of them. Applying the remaining plan steps without step 2 gives:

| Step without the match exclusion | Cues |
| --- | ---: |
| Mapped start and end on the calf clock | 8 |
| Both tags worn at prediction time | 4 |
| Both records cover `[t − 90, t + 60]` | 3 |
| Both whales at least 5 m deep and at least 10 m apart | 3 |

The fourth cue during joint wear lacks a complete window. Three cues also qualify at each of the plan's clock offsets, −0.2 s and +0.2 s. Three is below the floor of 20, so the verdict stays inconclusive. The pair does hold a few moments when the calf's tag recorded the coda and both whales were deep and apart, only too few to ask the question.

## What this cannot show

That the calf heard a coda. That Focal names the animal. That `133b` was silent: its `Focal` field is empty. A word or a translation. A causal effect of the sound. Independence from earlier uses of 12 May 2016. A confirmation or rescue of the earlier depth-gap tests.

## Next test

A listener response still needs new synchronized pairs with an identified caller, a measured recipient on the whale through the outcome window, and enough repeated situations to compare against the recipient's own prior movement. The public Dominica pairs with sound and depth have now been asked. Another cut of 12 May 2016 will not settle it.
