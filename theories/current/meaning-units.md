# T-3482 · Does the fast diving call mean the same in every Dominica family? Inconclusive: one of three passes came only from the 0.5 added to empty cells, and the verdict turns on how they are treated

**Inconclusive.** The rule written down first printed "3 of 4 families, held". We do not count that as a pass, because the answer turns on how empty cells are treated. One of the three passes, F's, comes only from the 0.5 that the scorer adds to every cell. In both strata where F is scored, fast and slower calls move alike: 0 of 1 and 0 of 16 go down in one, 32 of 32 and 4 of 4 in the other. F's odds ratio of 8.73 comes from the unequal sizes of the groups. With the fast and slower labels dealt anew at random within the strata, F gives 8.73 and passes in 2,000 of 2,000 shuffles. **Set F aside as empty, and two of four families pass (S, U), J fails, and the same rule says *inconclusive*.** Those two passes lean on the 0.5 as well. Their lower bounds contain resamples in which nothing could differ, scored by the 0.5 alone: all of the lowest 2.5% in U and about half in S. Both keep the pass if such resamples are left out and lose it if they count as "no difference".

**Other treatments of empty cells give "held" or "failed"** ([table](#the-answer-depends-on-the-empty-cells)). With nothing added anywhere the rule still prints "held", because J then passes in F's place, on two fast calls of one excursion. So these tags cannot settle it.

**The question had been asked on these tags before.** [T-1947](way-down.md) (merged 24 December 2026) used the same wearers and dates, 2014 to 2016. Its [fast-opening.txt](../../experiments/way-down/results/fast-opening.txt) covers 855 calls below 10 m with five clicks or more. For all eight whales with enough calls of both kinds it had already printed how many fast and how many slower calls were made going down: ATWOOD, FORK, JOCASTA, PINCHY, SAM, SOPH, TBB and TWEAK. New here are only the grouping by family, the strata of depth and time, and calls of fewer than five clicks among the slower ones. This is a re-check, and its thresholds were chosen with that split already public.

2026-12-26 · exploratory re-check across groups, reused tags · @aklto with Claude Code (Claude Opus 5.5; corrections by Claude Opus 5.6) · [Plan, committed before the score, with a dated note](../../experiments/meaning-unit-descent/plan.md) · [Frozen score](../../experiments/meaning-unit-descent/results/score.txt) · [Recount](../../experiments/meaning-unit-descent/results/recount.txt) · [Post hoc check of the empty cells](../../experiments/meaning-unit-descent/results/posthoc-zero-cells.txt) · [Replay](../../experiments/meaning-unit-descent/README.md) · [S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture) · Parent: [T-1947](way-down.md)

## Why ask

Stage 6 of the progress bar asks for calls whose meaning holds *across situations and groups*. Off Dominica T-1947 found that 5R1, and any call with a fast start ([W02](../../discoveries/dive.md)), is made on the way down. It pooled 15 whales and counted them whale by whale, matched on depth only. Families differ in their calls: FORK of unit U makes no 5R1 at all. If the "meaning" belongs to one label, it cannot travel to a family without that label.

## What was counted

Wearer codas (`Focal` 1) of the S19A tags, read against the depth of the same tag (no join between clocks). 1,423 rows. Left out: 102 credited to two wearers (T-1947's rule), 25 after a tag came off, 409 made shallower than 10 m, where calls are often not listed. 887 kept, 830 of them in the five scored families (N, ZZZ and one call of `sw114a` are not in the plan's lists).

- **Fast start:** five clicks or more, first to fifth in under 0.5 s, read from the clicks and not from a label.
- **Going down:** depth 10 s later minus 10 s earlier, over 20 s, above 0.5 m/s. Pitch was not read, so the drifting tag frames do not matter. The window includes 10 s after the call. [#1974](../../experiments/way-down-prefix-report.md) found that this did not matter for T-1947's 5R1 at 60 to 250 m. It was not tested here.
- **Strata:** three broad bands of depth (10–60, 60–250, 250 m and deeper) by three of time since the whale went below 10 m (under 1 min, 1–3 min, longer). The plan gives no reason for these edges. Mantel–Haenszel odds ratio with 0.5 added to each cell. Uncertainty from 2,000 resamples of whole excursions below 10 m.
- **Rule set on A:** a family passes if its *log* odds ratio is at least half of A's (1.663, an odds ratio of about 5.3) and its bootstrap 2.5% bound is above 1. "Held" needs three of F, J, S and U and none on the wrong side.

## Result

The last two columns are post hoc. A stratum is *able to differ* when it holds both kinds of call and both movements. Elsewhere fast and slower calls cannot differ, whatever their labels.

| Family | Whales with fast calls | Fast calls going down | Slower calls going down | Odds ratio, +0.5 | 95% (excursions) | Frozen rule prints | Fast and slower calls counted by the gate | Of these in strata able to differ |
| --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: |
| A (rule set here) | ATWOOD, FRUIT, SOURSOP | 82 of 83 | 71 of 217 | 27.8 | 4.7 to 111 | development | 83, 182 | 70, 178 |
| F | PINCHY, TWEAK | 35 of 36 | 4 of 67 | 8.7 | 3.0 to 13.7 | "pass", **from the 0.5 alone** | 33, 20 | **0, 0** |
| J | JOCASTA, SOPH | 41 of 41 | 35 of 75 | 3.6 | 0.5 to 39 | fail | 39, 51 | 2, 16 |
| S | SAM, TBB | 86 of 86 | 2 of 35 | 62.6 | 10.1 to 437 | pass, bound partly from the 0.5 | 78, 18 | 11, 16 |
| U | FORK | 33 of 33 | 12 of 157 | 26.0 | 1.8 to 47 | pass, bound from the 0.5 alone | 24, 53 | 5, 41 |

Literal output of the frozen program: `scored 4 of 4, passed 3, failed 1, wrong side 0 -> HELD ACROSS FAMILIES (exploratory)`. The rule has no way to tell "nothing to compare" from "pass".

### The answer depends on the empty cells

One thing changed at a time, everything else as frozen. All rows but the first are post hoc.

| How empty cells are treated | F | J | S | U | The rule then says |
| --- | --- | --- | --- | --- | --- |
| As frozen: 0.5 in every cell | pass | fail | pass | pass | held (not counted, see above) |
| **A family with no stratum able to differ abstains** | abstains | fail | pass | pass | **inconclusive, 2 of 4** |
| The 10 + 10 calls of the gate must lie in strata able to differ | abstains | abstains | pass | abstains | inconclusive |
| Nothing added to any cell | abstains | pass | pass | pass | held |
| 0.5 added, but only strata able to differ enter the ratio | abstains | pass | pass | pass | held |
| Resamples with no stratum able to differ are left out | abstains | fail | pass | pass | inconclusive |
| Resamples with no stratum able to differ count as "no difference" | fail | fail | fail | fail | failed |
| Only undefined resamples (no stratum with both kinds of call) count as "no difference" | fail | fail | fail | pass | failed |
| Nothing added, and undefined resamples count as "no difference" | abstains | fail | fail | fail | failed |
| Added in proportion to group size, neutral where all calls move alike | fail | fail | fail | fail | failed |

- **Without the 0.5 the rule still prints "held", with J in F's place.** J's ratio becomes infinite on two fast calls of one excursion. With the 0.5 kept, J passes too once only strata able to differ enter. So the 0.5 decides J's failure as well as F's pass.
- **The lower bounds of S and U.** Many of the 2,000 resamples hold no stratum able to differ. The frozen program drops those that hold no stratum with both kinds of call, without saying so, and scores the others from the 0.5 alone:

| Family | 2.5% bound | Resamples with no stratum able to differ | Of these undefined and dropped | Of the resamples at or below the bound, with no stratum able to differ | Bound if all such are left out | Bound if they count as 1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| F | 3.00 | 2,000 | 205 | 49 of 49 | none | 1.00 |
| J | 0.50 | 726 | 7 | 50 of 50 | 1.97 | 1.00 |
| S | 10.07 | 394 | 117 | 26 of 48 | 15.00 | 1.00 |
| U | 1.77 | 232 | 15 | **52 of 52** | 10.63 | 1.00 |

- **Shuffled labels.** The whole family rule is passed by F in 100% of shuffles, by S in 0.7%, by U in 0.4% and by J in none. Three families passed together in none of the 2,000, so shuffled labels did not produce the full verdict, but F's vote in it is free. Shuffling treats calls as independent, which they are not.

### The checks around it

| Check | Frozen output | What the empty cells do to it (post hoc) |
| --- | --- | --- |
| Label instead of clicks: "is it 5R1?" | Inconclusive: S passes, J fails, F and U abstain | F's 2.9 also comes from the 0.5 alone. S passes in 13.8% of shuffles. FORK of U has no 5R1, so the label cannot be asked there. |
| Going down above 0.3 m/s | F, S and U pass, J fails | The same empty strata in F. Without F, 2 of 4: inconclusive. S passes in 8.5% and U in 5.9% of shuffles. |
| Without the 10–60 m band | Failed: J and U fail, F and S abstain | U's 1.6 also comes from the 0.5 alone (19 of 19 and 12 of 12 going down). With U abstaining: inconclusive, none pass. |
| `sw114a` added to J (left out of the plan's list by oversight, found after the score; one slower call at 319 m, going up) | J's log odds ratio 1.291 for 1.283, still fails | As in the main run. |

## Depth and time are not equal inside the strata

The strata are broad. In those able to differ, fast and slower calls of the test families were made at other depths or at other times of the dive:

| Stratum | Fast calls | Slower calls |
| --- | --- | --- |
| U, 10–60 m, under 1 min | 5 in 2 excursions, 48–59 m | 41 in 6 excursions, 11–21 m |
| S, 10–60 m, under 1 min | 3 in 1 excursion, 47–58 m | 11 in 1 excursion, 10–15 m |
| S, 60–250 m, over 3 min | 5 in 2 excursions, 184–196 s | 1, at 2,377 s |
| S, 250 m and deeper, over 3 min | 3 in 1 excursion, 231–239 s | 4 in 1 excursion, 2,360–2,372 s |
| J, 250 m and deeper, over 3 min | 2 in 1 excursion, 183–188 s | 16 in 2 excursions, 2,745–3,475 s |

Of the 196 fast calls in F, J, S and U, 63 have a slower call of the same family within 10 m and 30 s. **In all 63 the slower calls move the same way as the fast one** (in A, 6 of 53 have one that does not). So in the test families no close match ties the type to the movement beyond depth and time in the dive. The other 133 fast calls have no close match, so they cannot show it either way. Counted by whole excursions, U's contrast is 2 against 6 (one-sided p .036) and S's p is .083.

## What it does not show

- **No check is passed.** Not `found` by this rule, and `held` or `transferred` were out of reach, since T-1947 used every tag.
- **Families are few whales.** U is FORK alone on three tags, and the plan listed FORK's 33 of 33 as seen, while N was left out for being one whale. Without U the rule could not be met: F and S pass as printed, and only S if F abstains. F is PINCHY and TWEAK, S is SAM and TBB. F and U share two days (19 and 31 March 2015). The bootstrap resamples excursions, so it treats one whale's dives as independent.
- **Nothing about SOPH.** SOPH's 14 fast and 15 slower calls on `sw100b` were all made going down. That shows no difference and no reversal.
- **Nothing about listeners.** That a type goes with a movement does not show that another whale reads it.
- **The recount has the same weakness.** [recount.py](../../experiments/meaning-unit-descent/recount.py) is separate code with the same estimator, 0.5, strata, gate, depth reader and dropped resamples. Its agreement confirms the arithmetic and not the method. It does not cover the label map, the whale table, N, ZZZ or the upper bounds.
- `sw091a` and `sw078c` have known gaps in their records that `tools/s06.py` leaves in place. Moving the calls after the gaps by the length of the gap, both ways, changes no call's movement and none crosses 10 m.

## Replaced on 2026-12-26 after review

The first version of this page, in the history of this branch, said the following. None of it stands.

- *"The rule passed in three of four families", "F, S and U as strongly as in family A".* F has no evidence of its own, and the rule asks for half of A's log odds ratio, not for equal strength.
- *"Depth and time held equal."* Only within broad bands, see above.
- *"The difference lives in the top band, 10 to 60 m", "below 60 m whatever the type".* Only U's does. At 60 m and deeper all of U's calls were made going down (28 of 28 fast, 12 of 12 slower). In F it was 35 of 35 fast against 4 of 10 slower, and in S 83 of 83 against 2 of 7. There are too few slower calls there to score F and S.
- *"FORK, PINCHY, SAM, TBB and JOCASTA … in the top 60 m."* Only FORK (5) and SAM (3) made fast calls going down there. PINCHY's one fast call there was not made going down.
- *"SOPH reverses the pattern"* (text of the pull request). No information either way.
- *The plan was "committed before any program has set coda type against vertical movement on these tags".* T-1947's programs had done so. Only the scorer of this branch had not yet run.

## Closest work

**Merged.** [T-1947](way-down.md) asked the same contrast on the same tags, pooled and by whale. [#1974](../../experiments/way-down-prefix-report.md) audits its time window. [T-2054](fast-call-deeper.md) is the closest test on other dates (20 and 23 May 2018, depth read from echoes): the caller was deeper within a minute after 5 of 5 fast starts and 1 of 6 slower ones, or 4 of 5 by its frozen program, inconclusive. Also [F04](../failed/dive-state.md) (all types, dates split), [T-2742](setting-dive.md) (dive stage and shared types), [T-2597](quick-call-at-surface.md) (a family at the surface), [T-3049](dive-call-islands.md) (the call on other islands, no depth), [Gulf T-2871](../failed/gulf-fast-start.md) (no difference detected) and [Pacific T-2639](pacific-fast-start.md) (undecided).

**Open.** [#3281](https://github.com/DenisSergeevitch/whales2human/pull/3281), by the same owner, asked for the same check with the same design (set on A, scored on F, J, S and U) and activity near the surface as the situation. It was not found, with too few codas for even a perfect split to pass. This is the second attempt, with another situation. [#937](https://github.com/DenisSergeevitch/whales2human/pull/937) (W05) prints nearly the same contrast on 45 event rows: 17 of 20 fast openings and 2 of 25 slower ones go with faster descent, by its text the movement of the event row itself. [#356](https://github.com/DenisSergeevitch/whales2human/pull/356) (W02): the fast onset loses its forecast of absence once continuous descent speed is known, with one fixed smoothing width of 0.2 m/s. Further off: [#3120](https://github.com/DenisSergeevitch/whales2human/pull/3120) (table of diving calls), [#2847](https://github.com/DenisSergeevitch/whales2human/pull/2847) (diving calls at sea, no depth), [#3269](https://github.com/DenisSergeevitch/whales2human/pull/3269) (own descent coda and hunt length), [#2009](https://github.com/DenisSergeevitch/whales2human/pull/2009) (1+1+3 rate below the surface).

## Next

New family tags, or another population with depth, and a rule that uses only strata holding both kinds of call and both movements, in the ratio, in the resamples and in the gate, and abstains otherwise. The gate matters: on these tags such a rule prints "held" with the gate as frozen and "inconclusive" with the gate counted the same way. It should match calls closely in depth and time and count whales. It fails if fast calls there are made going down no more often than slower ones.
