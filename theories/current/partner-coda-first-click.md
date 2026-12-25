# Does a partner's coda make a diving whale start its search clicks? Too few dives to tell

Owner unassigned (set at submission) with Claude Code (Claude Opus 5.5) · PR number pending · 25 December 2026 · **exploratory** (every date used before) · [Plan, committed before any outcome was read](../../experiments/partner-coda-first-click/plan.md) · [Output](../../experiments/partner-coda-first-click/score.txt) · [Independent recount](../../experiments/partner-coda-first-click/recount.txt) · [Post hoc diagnostic](../../experiments/partner-coda-first-click/diagnose.txt)

**Inconclusive by the plan's exposure rule, and no progress check moves.** A sperm whale leaves the surface silent and switches on its search clicks somewhere on the way down. We asked whether a coda from the **other tagged whale of a pair**, credited to it on its own tag, makes the listener switch on sooner. Only **7 listener dives** had such a coda before their first click, and two of them are one joint descent seen from both tags, so **6 descents**. The plan needed 10. The planned forecast also lost: adding the coda cost **−37.7 bits** on held-out encounters, and a coda that came *after* the moment did about as well (−30.9). A shuffle moved the partner's codas in time. In 89% of its draws the gain was as high as −37.7 or higher (p = .89).

## Why ask

Off Dominica the caller's **own** first search click often came right below its own coda: 24 of 128 descents against 7.9 expected ([T-2152](../failed/coda-then-hunt.md)). On Azores tags the result missed its threshold. That page names the rival: two whales leave together, call to each other, then part to hunt. On that reading the coda marks the end of company and switches nothing on. One tag cannot tell the two readings apart. Two tags can: if the coda tells the other whale something, the **listener's** start should move. The partner's depth, speed and clicking, and the listener's own state, should not explain it.

## What was done

The five Dominica pairs with checked clocks, nine directions (061c has no listed codas, so it can only listen). Clock offsets came from codas logged on both tags. They agree with the listed values to 0.05 s or better. Depth comes from [S06](../../SOURCES.md#s06-depth-and-posture), with the repairs of `tools/s06.py`. Codas come from [S19A](../../SOURCES.md#s19a-retagged-deployment) and each wearer's clicks from [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Every listener dive to at least 200 m was split into 5-second steps from the moment it left 10 m until its first train of search clicks (at most 600 s). At each step we forecast "first click in the next 5 s" from two models:

- **The rival:** the listener's depth, vertical speed, time since leaving 10 m, its own codas in the last 30 s and 5 min, and codas it heard from a third voice. The partner's depth, vertical speed and clicks in the last 30 s, and the partner's codas 30 s to 5 min back. Time of day.
- **The rival plus the cue:** a partner coda ended in the last 30 s.

Each of the three encounter groups (A: 29 April 2014 and 1 April 2015; B: 19 and 31 March 2015; C: 2 March 2015) was scored by models fitted on the other two.

| Stage | Count |
| --- | ---: |
| Listener deep dives | 57 |
| First train of clicks also listed on the partner's tag (source unclear, abstained) | 8 |
| Already clicking when leaving 10 m | 0 |
| Dives in the risk set (2 censored at 600 s) | 49 |
| 5-s steps scored (326 dropped: partner record not covering) | 2,008 |
| First clicks | 38 |
| Steps with a partner coda in the last 30 s | 111, in **7 dives** (A 1, B 3, C 3) |
| First clicks in those steps | 5 |

*Added after review.* Pairs 119, 078, 090 and 091 are scored in both directions. A descent the two whales made together therefore appears once per tag. The counts above are listener views, not independent descents, and the score holds out whole encounter groups for that reason. Of the 47 dives whose first click came before 600 s, **9 lost it**: the step it fell in was dropped because the partner's record did not cover it. Their earlier steps stay in as steps without a first click.

| Planned condition | Result | Met |
| --- | --- | :---: |
| (f) at least 10 dives with a cue, from 2 groups | 7 dives, 3 groups | **no → inconclusive** |
| (a) held-out gain > 0 | −37.69 bits (A −31.01, B −6.81, C +0.13) | no |
| (b) time-shift null p ≤ .05 | p = .89 (999 draws) | no |
| (c) cue raises the hazard | coefficient +0.15 (standardised), but −0.10 without group B | yes |
| (d) beats a coda that comes after the step | placebo −30.88 bits | no |
| (e) gain in at least 2 of 3 groups | 1 of 3 | no |

The seven dives with a cue: three of 061c (group C), two of 090a and one of 090b (B), and one of 091b (A). **The 090a dive at 29,778 s and the 090b dive at 28,329 s are the same joint descent**, seen from each tag (28,329 + 1,449.7 s). So the five first clicks that came within 30 s of a partner coda come from **four descents**. In the one on 31 March 2015 both whales called and both switched on.

## The recount

A second program, written separately and without importing the first, read the same files. It finds the same 57, 8, 49, 2,008, 38, 111 and 5, a gain of −37.68 bits, a placebo of −30.88, the same sign of the coefficient, p = .86 in 199 draws with another seed, and the same verdict. Its first run merged clicks of another deployment with the same short name (a `pm…_061b`) and differed by one dive. That was the recount's error, fixed before comparing.

## After the score (post hoc, not deciding)

- **Why the held-out loss is so large.** With group A held out, the models learn from 17 first clicks. Adding one more term shifts the depth coefficients. 21 of the −31 bits in A are lost on steps *without* a cue. The planned model is unstable at this size. Its loss says little about the coda either way.
- **A plain count leans the other way.** Compare cue steps with steps without a cue at the same time since leaving 10 m (30-s bands). The cue steps then had 5 first clicks against **0.92** expected, and 0.49 when listener depth (50-m bands) is matched as well. 5 of the 7 cue dives started clicking in a cue step. *Added after review:* most steps without a cue lie outside the annotated excerpts, where no coda could be listed. Keeping only steps within 60 s of a partner excerpt gives 5 against 0.18. That rests on just 170 steps without a cue, with 2 first clicks among them. The count ignores the partner's own state and its earlier codas. The planned model includes them and expected 7.9, so the two comparisons disagree, and we have not tested why.
- In 110 of the 111 cue steps the partner had **not** clicked in the last 30 s. The partner's codas came before its own clicks too, as in T-2152.

## What this shows and what it does not

- **No evidence that a listener responds.** The planned test could not run at the size it needed. The plain count cannot separate a response from the rival named above, in which the pair calls on the way down and both start hunting about then (see [T-1351](hunt-together.md)). The five starts come from one joint descent on 31 March, one dive of 091b and three dives of 061c.
- **A recorder hearing a coda does not show that the listener heard it.** Codas are listed only in excerpts of the tag audio (S19A), and a step with no listed coda is treated as silent. Restricting the test to steps within 60 s of an annotated excerpt gives −0.75 bits.
- The first-click rule (a train of 10 clicks with gaps of 0.2–2 s) and the abstention for trains listed on both tags follow [T-2152](../failed/coda-then-hunt.md). Of those 8 starts, the [T-1338 rule](click-maker.md) could say whose they are; we did not apply it. Keeping them gives −63.8 bits.
- Ridge penalty: the programs use log-loss + ½ Σβ². The plan wrote "λ = 1 on the sum of squared coefficients". This was settled while coding and is named here. It cannot rescue condition (f).
- *Added after review.* The plan's third-voice rule says a heard coda matches a partner coda "within 3 s after" clock mapping. Both programs accept 3 s either way. The clock offsets were checked on the same S19A codas that define the cue. They do not involve the outcome, but they are not independent of the cue.
- *Added after review.* The recount covers everything that decides the verdict: the counts, the exposure rule (f), the gain, the placebo, the sign and the null. It does not recompute the sensitivities (s1–s6) or the post hoc counts. It reads depth through the same `tools/s06.py` repair and uses the coded penalty, so it checks the code, not the plan's wording of λ.

## Related work

[T-2862](start-clicking.md) and [T-1284](../failed/sonar-on.md) ask whether a companion's *clicking* changes when a whale starts to click (open, +10% or −9%). Here the cue is the companion's coda, and its clicking is in the rival. [T-2069](../failed/start-stop.md) uses a companion starting or stopping clicks. [T-1362](first-click-cue.md) uses the first click as a cue to leave the surface. Open PRs closest in subject: #2695 (proposed restart rate after a coda during hunting pauses), #2437 and #2440 (a silent listener's movement and effort after a companion coda), #1634 (slow descents with a coda) and #2886 (Gulf of Mexico listeners already hunting). Also #2999 (whether the phase of search clicks is kept or reset across a coda, in whales already hunting) and #3040 (search trains restarting after sonar). None uses this cue with this outcome.

## Next test

New pairs with continuous coda annotation on both tags through the descent, at least 10 descents in which the partner calls before the listener clicks, on encounters not used here. Use a smaller rival fixed in advance (listener depth and time since leaving, partner clicking, partner's earlier codas). Compare a coda in the last 30 s with one 30 s to 5 min back. If only recent codas forecast the start, the reading of a signal gains. If any coda in the descent does, a calling phase explains it.

[Inputs and credit](../../SOURCES.md) · [Log](../../LOG.md)
