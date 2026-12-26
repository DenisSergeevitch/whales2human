# T-3277 · Pulse spacing or turn order? Undecided: the delay between two tags often cannot separate two callers

@aklto with Claude Code (Opus 5.5; corrections after review Opus 5.6) · [#3277](https://github.com/DenisSergeevitch/whales2human/pull/3277) · 2026-12-25, corrected 2026-12-26 · [Plan, committed before any score](../../experiments/tag-position-voice/plan.md) · [Replay](../../experiments/tag-position-voice/README.md)

**Undecided by the planned rule: 30 cases were needed, the planned limits gave 0 and the revised ones 20.** In those 20 the last readable caller was right 19 times and the pulse spacing 16 times. This is no evidence against the spacing, because the reference fails checks made after the score, in both directions. Of 28 pairs of linked codas that overlap in time, and so should have two callers, the delay between the tags puts 18 in the same place, 16 of them on 31 March 2015. Of 621 pairs of nearby codas credited to one wearer, it puts 139 in different places. **The HEAR progress bar stays at 3 of 4.** The first version of this page gave another reason for the shortage of cases, which was wrong ([corrections](#corrections-of-26-december-2026)).

## A re-check of a question already asked

Pulse spacing names the caller of a coda in [T-2686](../../discoveries/who-clicks.md#codas-off-hawaii), checked by direction off Hawaii. The guess "the whale whose last readable call came later calls again" was right as often, 41 of 46. Turn order is the rival that stage 1 ("who made each call") still has to rule out for codas.

- **The same question on the same table.** T-2686 also asked it of the Dominica tags, with the S19A wearer labels as the reference ([output](../../experiments/who-clicks/dominica.txt)). The spacing was right in 429 of 470 codas on 12 dates, the last readable caller in 249. On the three dates used here it was 138 against 86 of 149. Where the last readable caller is wrong, the spacing was right in 195 of 221 (12 dates). T-2686 warns that the labels may themselves rest on spacing. This study keeps the question and the dates and replaces the labels with the delay between two tags.
- **The same delays.** [T-1940](cross-view-callers.md), by the same contributor, joined codas of the same three tag pairs, with the same numbers of links (176, 75, 60). A spacing rule and the relative arrival order agreed in 73 of 77 comparisons on 1 April 2015 and in 15 of 23 on 31 March. It already said that the wearers may have been too close to separate.
- **Warnings the plan did not cite.** In [T-297](pair-range.md), codas credited to opposite wearers reached both tags with nearly the same delay. In the one comparison of 1 April that [#3004](../../experiments/recheck-reciprocal-range/README.md) could make, the six lags also fit one constant common-source path within its clock and onset bounds. [T-395](role-arrival.md) says that equal arrival differences show neither one place nor one animal, and that in 37 of 41 recordings no two calls within 10 s differed by more than 2 ms. In [#747](pair-voice.md) the spacing separates the two wearers coda by coda on 1 April, but only by bout on 31 March.
- **Close by.** [T-2633](opening-pulse-pair.md) compares spacing with the labels at paired starts. [T-2641](ipi-mirror.md) follows spacing through B–A–B sequences of codas on S19A and is undetermined for want of sequences. [#2934](https://github.com/DenisSergeevitch/whales2human/pull/2934) meets the same rival on T-2686's Hawaii array: with both earlier calls equally fresh, the spacing repeats for 50 references from nearly the same direction and for one from another.

## What was done

- **Calls.** [S19A](../../SOURCES.md#s19a-retagged-deployment) codas logged on both tags of one day, joined by equal click count and click gaps within 2 ms, unique both ways. Three tag pairs have 10 or more such links: 29 April 2014 (sw119a/b, 75), 31 March 2015 (sw090a/b, 176) and 1 April 2015 (sw091a/b, 60). sw078a–c and sw133a/b have 9 each and drop out. In total 311 links, 285 with a pulse spacing both tags read alike (within 0.15 ms).
- **The reference.** The difference in arrival time at the two tags, minus the median of the links within 10 minutes (the clock). Calls with nearly equal delays were taken as one place, calls with clearly different delays as two. No labels and no pulse spacing are used. **Neither half of that rule holds dependably here** ([below](#does-the-delay-separate-two-callers)).
- **The score.** For each readable coda: the last earlier readable call from the same place (at most 30 s before) and the last one from another place (at most 60 s before). Is its spacing nearer to the same-place call? The rival says that the place that called last calls again.

## Result

| Limits for "same" and "other" place | Cases (tag pairs) | Spacing | Last readable caller | Other place called last: spacing |
| --- | --- | --- | --- | --- |
| **Planned:** ≤ 2 ms, ≥ 6 ms | **0** | | | |
| **Revised before the score (R1):** ≤ 0.5 ms, ≥ 1.5 ms | **20** (3) | **16, 80%** (50 to 100) | **19, 95%** | **1 of 1** |
| R1 read exactly (post hoc) | 23 (3) | 17, 74% (46 to 100) | 22, 96% | 1 of 1 |

In brackets: 95% of draws resampling connected groups of cases that share calls (11 groups). Spacing minus last caller: −15 points (−50 to +6). Without 1 April 2015: 7 against 8 of 8. ([output](../../experiments/tag-position-voice/result-r1.txt), [planned limits](../../experiments/tag-position-voice/result-planned.txt))

**Why the third row.** The click times have four decimals, so 135 of 2,215 pairs of links at most 60 s apart differ by exactly 0.5 or 1.5 ms. The frozen program compares them in floating point, which puts such a pair on either side. A [second program](../../experiments/tag-position-voice/recount_posthoc.py) with exact fractions gives 23 cases ([output](../../experiments/tag-position-voice/recount_posthoc.txt)). P1 to P5 are unmet either way.

**Why R1.** The delays turned out small: 223 of 311 lie within ±1 ms (10th to 90th percentile about −1.5 to +1.55 ms, extremes −14.2 and +3.2). So the planned 6 ms rarely occurs. The plan's note says that this was seen before any spacing was compared. The commits show only that the new limits (`35157f9c9`) came before the results (`4322b0e99`). The plan said to take the verdict from R1 if the planned limits gave too few cases. Both are short of the 30 cases needed (P1), so the verdict is **undecided**.

| Pass condition | Needed | R1 | |
| --- | --- | --- | --- |
| P1 cases | ≥ 30 on ≥ 3 pairs | 20 on 3 | not met |
| P2 spacing right | ≥ 75%, lower limit > 60% | 80%, 50% | not met |
| P3 spacing beats last caller | lower limit > 0 | −0.50 | not met |
| P4 other place called last | n ≥ 10, ≥ 70%, p ≤ .05 | 1 of 1 | not met |
| P5 without the largest date | difference > 0 | −0.125 | not met |

Everything from here on was counted after the score. It decides nothing.

## Where the cases go

The 285 readable targets under R1 ([output](../../experiments/tag-position-voice/posthoc.txt), part H):

| Readable targets | 29 Apr | 31 Mar | 1 Apr | All |
| --- | ---: | ---: | ---: | ---: |
| No readable other-place call within 60 s | 42 | 98 | 22 | 162 |
| No readable own-place call within 30 s | 9 | 13 | 7 | 29 |
| Neither | 7 | 26 | 6 | 39 |
| Both, but their spacings less than 0.10 ms apart (rule 9) | 6 | 21 | 8 | **35** |
| Scored | 1 | 7 | 12 | **20** |

So 55 targets have both earlier calls, and rule 9 sets 35 of them aside. In 10 of the 35 both earlier calls carry the same single wearer label, in none opposite ones. With exact limits 65 have both, 42 are too alike and 23 are scored. The table says at which rule a target is lost. It does not say why no other-place call was there.

## Does the delay separate two callers?

**Not dependably, and it also separates codas credited to one wearer** ([output](../../experiments/tag-position-voice/posthoc.txt), parts A, C, D and I).

- **Overlapping codas.** Two codas that overlap in time should have two callers. There are 28 such pairs of links, all overlapping on both tags. By the R1 limits 18 are "same place", 7 fall between and 3 are "other place" (20, 5 and 3 with exact limits). None has equal click gaps, as an echo would, and none shares more than one click. In 15 of the 18 both spacings are readable, and in all 15 they differ by 0.10 ms or more. The check leans on 31 March: 22 of the 28 pairs, 16 of the 18. 1 April has four pairs and 29 April two.
- **Nearby codas with one wearer label each,** at most 60 s apart, by R1 class:

  | Same / between / other place | 29 Apr | 31 Mar | 1 Apr | All |
  | --- | ---: | ---: | ---: | ---: |
  | Same wearer | 94 / 18 / 2 | 131 / 85 / 50 | 105 / 49 / 87 | 330 / 152 / 139 |
  | Opposite wearers | 0 / 39 / 7 | 4 / 2 / 3 | 38 / 31 / 148 | 42 / 72 / 158 |

  Codas of one wearer fall in "other place" in 139 of 621 pairs (22%), on 1 April in 87 of 241 (36%). Opposite wearers fall in "same place" in 42 of 272 (15%). On 1 April, which gives 12 of the 20 cases and all six changes of caller below, opposite wearers are told apart better than the overlaps suggest: "other" in 148 of 217. The pairs share codas, and the labels may rest partly on spacing.
- **The scored cases.** The spacing is wrong in four. In all four the "same-place" call carries the single wearer label of the *other* whale. Where target and same-place call carry the same single label, the spacing is right in 12 of 12. S19A labels may rest partly on spacing, so this does not prove the spacing right. It does mean that 16 of 20 is not a measure of how well the spacing works.
- **Against the wearer labels, by date.** Codas credited to one wearer only, with a delay beyond 0.5 ms, reached that wearer's tag first in 64 of 75: 28 of 30 on 1 April, 7 of 8 on 29 April and 29 of 37 on 31 March. For codas credited only to B's wearer on 31 March it is 5 of 11. All other support for B comes from 1 April (15 of 16).
- **Motion.** Under the allowance of [#81](two-tag-order.md) (2 ms plus 6 ms per second between two calls) none of the 20 "other-place" calls lies clearly elsewhere.

## Who called last?

By readable calls the other place called last in 1 of 20 cases. By all linked calls it did in **6 of 20**, and the spacing is right in all six. In five of them the plan's rule 5 had set the other call aside, because the two tags read its spacing differently (four times about 1.5 ms on tag A and 3.1 on tag B). So the last *readable* caller is scored right in five cases in which the other place in fact called last.

These six are one exchange on 1 April 2015 (t = 15171 to 15198 s). The other place's coda starts 0.4 to 1.0 s before the target and ends before it begins. It is one connected group on one date, so P4 would not be met with it.

Over all links with an earlier classed call within 60 s, that call was classed as other place in 51 of 279. This is not a count of changes of caller: 17 of the 51 have opposite wearer labels, 10 the same label, and 24 cannot be told. By the labels alone, consecutive singly labelled links at most 60 s apart switch wearer in 26 of 49 on 1 April, 6 of 21 on 29 April and 3 of 67 on 31 March. So the recordings do hold changes of caller, and T-2686 scored such codas by labels.

## Other settings

- **As run after the score** ([sensitivity](../../experiments/tag-position-voice/sensitivity.txt)): 36 settings, limits 0.3/1, 0.5/1.5, 1/3 and 2/6 ms, windows 15/30, 30/60 and 60/120 s, spacing agreement 0.10, 0.15 and 0.25 ms. The other place called last, by readable calls, in 0 to 4 cases. Six settings give no case. In 24 of the other 30 the last caller is right at least as often as the spacing. The spacing leads by one case in six.
- **Left out by mistake.** The plan named the limits 1/4 and 3/10 ms, and the first version neither ran them nor said so. 3/10 gives no case. **1/4 puts the spacing ahead in all nine settings**, by one or two cases (7 against 6 of 7 with the planned windows), always on one date and at most nine cases.
- **All 54 with exact limits.** 39 have cases. The spacing leads in 12, the last caller in 21, and 6 are equal.
- **The clock median matters.** It moves by up to 3.2 ms on 31 March and 1.4 ms on 29 April between links at most 60 s apart. Without it, exact limits give 22 cases, spacing 16 and last caller 21.
- **Other guesses in the 20 cases.** Coda duration is right in 15 and the last caller of any readability in 14.

## What it shows and what not

- **It does not rule out turn order, and it does not rule it in.** Too few cases, and a reference that can put two whales in one place and one whale in two.
- **At these separations the delay is not a dependable caller reference.** Equal delay means a surface of possible positions, so two whales can share it. 0.5 ms is about 0.75 m of path. Calls of whales without a tag have no check except the overlaps.
- **How far apart the wearers were cannot be read from these delays,** because their median is removed.
- **Chance.** Spacings drawn from the other dates score 27%, because the medians differ between dates (3.39, 3.03 and 2.92 ms; the spreads are alike, 0.09 to 0.10). Drawn from the same date they score 48%. The plan expected 50% and named the other dates, which was the wrong comparison.
- **Reused recordings.** All three dates enter many earlier S19A studies, for example [T-896](../failed/heard-count.md) and [T-902](../failed/arrival-order.md). 31 March and 1 April 2015 are consecutive days and may share whales, so the three pairs are not three independent encounters.
- **One agent.** The first [recount](../../experiments/tag-position-voice/recount.py) covers links, cases, P1 and the label table. The [second](../../experiments/tag-position-voice/recount_posthoc.py), written after the review, covers P1 to P5, the verdict, the overlaps, the stages from 285 to the scored cases, the label pairs and all 54 settings. Both were written by this contributor's agent, like the scorer. They check the code, not the choices.

## Corrections of 26 December 2026

An independent review of the branch found two false statements in the first version. A second review the same day found that the corrected version checked the reference in one direction only and named a cause for the shortage of cases without a count (last two rows). We checked each point against the table. The plan, the scorer, their outputs and the verdict are unchanged.

| Withdrawn | Instead |
| --- | --- |
| "Too few calls switch place" (old title); "the other place almost never calls last" | The other place called last in 6 of 20 cases, by all linked calls. Wearer labels switch in 26 of 49 consecutive links on 1 April. |
| The one other-place-last case "overlapped the coda, so it was no real turn"; "this test has no case of real alternation" | The other coda ended about 0.1 s before the target began. Six cases are real alternation, in one exchange. |
| In the run of seven "each takes the previous coda as its own-place call" | It takes the previous *same-place* coda. In six of the seven the other place's coda lies in between. |
| The delay is "a promising proxy for the caller's place"; "calls with the same delay come from one place" | 18 of 28 overlapping pairs share a delay class. |
| "This material cannot rule out turn order" | This test cannot. T-2686 scored the same dates with labels. |
| "The wearers were mostly a metre or two apart" | Not measurable from delays without their median. |
| Chance is 27% "because the spread of spacings differs between dates" | The medians differ. The spreads do not. |
| The clock median "cancels" (plan, rule 4) | It moves by up to 3.2 ms within a comparison. |
| "The shortage here comes from this reference and these rules" | The table of stages above. It gives counts, not a cause. |
| The other place called last before "51 of 279 (18%)" links, read as changes of caller | Of the 51, 17 have opposite labels, 10 the same and 24 cannot be told. |

## Next

Before any score on a new two-tag date, run the overlap check: codas that overlap in time must fall in different delay classes, and codas known to come from one whale must stay in one. Where they do not, the delay cannot serve as the reference. A test of turn order still needs codas that follow the other whale's call with callers known without labels or spacing. T-2686 asks for the same from another array.
