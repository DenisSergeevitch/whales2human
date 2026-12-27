# T-2603 · Calls of five and six clicks share a rhythm outside the Pacific too

**The Pacific result held in a planned test on other whales.** Sperm whales call in short groups of clicks. In the Pacific, whales that ended their five-click calls on a longer gap than others of their clan ended their six-click calls on a longer gap too ([T-1650](count-rhythm.md), link +.62). A link of 0 means the two have nothing to do with each other, 1 means they always go together. In 30 groups of whales, 23 from the Caribbean and 7 from Greece, the link is **+.53** (95% +.20 to +.75, p .003). The rule was public before the score. We expected about +.55 if the Pacific result were general and 0 if it were luck.

**What makes the link is open.** It may belong to the group, to the day, to one talkative whale, or to the way a day was marked. **Much of it, perhaps all, is which kinds of call a group uses**, and not a shared way of ending the same kind ([below](#which-kinds-or-how-the-same-kind-ends), found by @crimeacs). The link also rests on few groups. Our first version said "mainly on the same day". That was wrong for the Caribbean and is [withdrawn](#correction-24-december-2026).

This is about how calls are built. It says nothing about meaning or about listeners.

2026-12-24 · @NikitaZhidkov, prepared with Claude Code (Claude Opus 5.6) · [#2603](https://github.com/DenisSergeevitch/whales2human/pull/2603) · [Plan](../../experiments/five-six-elsewhere/plan.md), committed as [e252d79c2](https://github.com/NikitaZhidkov/whales2human/commit/e252d79c2f105818c22aad33c8bbd56e8aa535d5) and pushed before the score · [output](../../experiments/five-six-elsewhere/result.txt) · [later checks](../../experiments/five-six-elsewhere/checks.txt) · [review](../../experiments/five-six-elsewhere/review_attacks.txt) · [replay](../../experiments/five-six-elsewhere/README.md)

## What was compared

For each call we take the last gap and divide it by the mean of the earlier gaps. This does not depend on how fast the call is. We average it over the fives and over the sixes of a group, take off the mean of its clan (whale families with one dialect), and see whether the two go together. Chance comes from dealing the sixes out to other groups of the clan.

| Sea | Groups | Fives | Sixes | Source |
| --- | ---: | ---: | ---: | --- |
| Caribbean, clan EC1 | 11 | 5,649 | 610 | [S28V](../../SOURCES.md#s28v-caribbean-repertoires) |
| Caribbean, clan EC2 | 12 | 2,640 | 322 | S28V |
| Greece | 7 | 355 | 195 | [S782M](../../SOURCES.md#s782m-mediterranean-dialects) |

A group needs 10 fives and 10 sixes. One group is one point, however often it was met. No recording is shared with T-1650.

## The planned test

| Rule | Asked | Found | |
| --- | --- | --- | --- |
| 1. Link | positive, p ≤ .05 | +.530, p .0028 | passed |
| 2. Same marking period: groups compared only inside clan and period (to 2018, from 2019) | positive, p ≤ .10 | +.530, p .0074 | passed |
| 3. Without any one group | at least half stays | at least +.456 | passed |
| 4. More than extra clicks make | above +.439 | +.530 | passed |

**Verdict by the plan: HELD.** In made-up worlds with a link of the Pacific size the rule says so in 78.5% of cases, and in 1.0% when there is no link and no marking error.

**Extra clicks are the weak side of this rule.** If a click is added to a five by mistake, it becomes a six with the rhythm of the fives. Fives outnumber sixes about eight to one, so such errors could make a link of about +.2 by themselves. How often the rule is fooled depends on where the extra click falls:

| Made-up worlds without a link | 2.7% of calls with an extra click | 4.8% |
| --- | ---: | ---: |
| Any gap split, as in our program | HELD in 4 to 5% | 8% |
| An earlier gap split | 9% | 13% |
| An echo 5 to 30 ms after a click | 8% | 15% |
| A click added before the call | 9% | 22% |

2.7% is the share of calls whose click count differed between two tags off Dominica, and 4.8% is its upper limit ([T-1554](missed-click-slope.md#where-it-is-weak)). That page warns that such errors may be more common. At 2.7% the link found is above what 95% of these worlds reach, wherever the click falls. At 4.8% with a click before the call it is not (+.53 against +.55).

A more direct check does not need the rate. We left out the 119 sixes that could be a five of the same group plus one *inner* click. The link stays at +.50 (p .005). This does not cover a click added before the call.

**Two choices the plan did not spell out.** For rule 2 our program also takes the means off inside clan and period. With clan means only, as the plan's words suggest, p is .0045 instead of .0074. A group met in both periods counts where most of its fives and sixes are. The plan also did not say that an extra click may split any gap, the last one included. No reading changes the verdict.

**Three more, found by @YevgeniyMovsesov.** An [independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2603#pullrequestreview-6495217078) from the words of the plan alone gives the same 30 groups, +.530 and HELD. It also shows where the plan leaves room:

- **Gaps.** A call of *n* clicks counts if its first *n* − 1 gaps are positive and no later one is. The plan says only "the number of positive gaps". Counted that way, one more call with an empty first gap gets in.
- **Copies.** A call is compared only with earlier calls that were kept, not with calls already dropped as copies.
- **Labels.** The plan names the clans of the groups that reach the bar. Our program also reads eight groups that do not (S, 1, 2, 23, 10-11-13, 19-L, 3 and 6, at most 8 sixes each). So we count 13,993 Caribbean rows, 14,816 calls and 14,331 without copies. With the plan's labels alone it is 12,235, 13,152 and 12,825. No group changes, and so no result.

## Shown without a vote

| | Groups or dates | Link | p |
| --- | ---: | ---: | ---: |
| EC1 | 11 | +.56 | .068 |
| EC2 | 12 | +.63 | .039 |
| Greece | 7 | +.42 | .34 |
| The nine groups never used in T-1709 | 9 | +.86 | .059 |
| The same without group DD | 8 | +.58 | .42 |
| The other 21 | 21 | +.46 | .040 |
| Dates joined as in T-1650 | 39 | +.54 | .002 |
| Without 119 sixes that could be an own five plus a click | 29 | +.50 | .005 |
| Four against five clicks | 22 | +.38 | .13 |
| Six against seven | 22 | +.35 | .18 |
| Five against seven | 25 | +.39 | .054 |

All point the same way. No single sea or clan settles it. The nine new groups alone settle nothing, because their high number rests on one group. Other pairs of lengths are not shown on their own.

## Attempts to break it, all chosen after the score

**The day or the group? Open.** We split the dates of each group at random into two halves, 1,000 times, and kept groups with five calls of each length in each half. Then we compared fives with sixes of the same dates, and with sixes of the group's other dates.

| | Groups on average | Same dates | Other dates |
| --- | ---: | ---: | ---: |
| Both seas | 16.7 | +.41 | +.06 |
| **Caribbean** | 10.8 | **+.30** | **+.31** |
| Greece | 6.3 | +.50 | −.18 |

Pooled, the same dates look better. That difference comes from Greece. In the Caribbean, which gives 23 of the 30 groups, both are about +.3. With three calls as the bar it is the same picture (+.32 and +.33, Greece +.51 and −.02). The Greek sample is too small to lean on: its sixes go *against* sixes of the same family on other dates (−.78), and only 775 of the 1,000 splits could be used. In the Pacific the two were alike as well, +.40 and +.37 in 23 encounters.

**Day by day inside one group the link rests on few dates.** One date, group F-U on 18 February 2005 with 10 fives and 8 sixes, makes 54% of it.

| Dates with five calls of each length | Dates | Link | p |
| --- | ---: | ---: | ---: |
| All | 52 | +.61 | .002 |
| Without that one date | 51 | +.42 | .016 |
| Caribbean | 35 | +.59 | .039 |
| **Caribbean without that date** | 34 | **+.21** | **.39** |
| EC1 | 20 | +.62 | .030 |
| EC2 | 15 | −.34 | .47 |
| Greece | 17 | +.68 | .012 |

With three calls of each length there are 76 dates and the link is +.50. Without that date it is +.37 (p .011), and in the Caribbean alone +.38 (p .053). So a link from day to day is likely in the whole set and not shown in the Caribbean.

**The place?** T-1650 could not show a link beyond place. Here, with groups compared only inside clan and place, it is +.56 (p .011, 26 groups). That is better than in the Pacific, but this check too was chosen after the score.

**Other attacks.**

| Attack | Result | Reading |
| --- | --- | --- |
| A second program written from the plan's text | +.530, p .002; by days +.614 | Reproduced |
| A third program, by the reviewer, from the plan alone | +.530, p .003 | Reproduced. It has 8,643 fives, we have 8,644: it also drops two calls that copy an already dropped copy, and it keeps one call with an empty first gap |
| Ranks, medians | +.56, +.63 | Holds |
| Bar of 5, 15 or 20 calls | +.61, +.60, +.52 | Holds |
| Extra clicks in 5%, 10% or 20% of calls | with any gap split, reach +.53 in 2 to 3% of worlds; at 4.8% with an echo, an earlier gap split or a click before the call, in 4 to 7% | Unlikely to be all of it, not excluded |
| Without the 3 groups that carry most | +.31, p .11 | **Rests on few.** Taking out the strongest always weakens a link |
| Without the 5 that carry most | +.11, p .60 | The same |
| Only calls whose earlier gaps are nearly even | +.41, p .16, 14 groups; wider limit +.19, p .48, 21 groups | **Not shown**, as in T-1650 |
| First gap instead of last | +.46, p .002 | The whole outline is shared |
| Speed | +.67, p .0004 | Speed is shared even more, as known |

## Which kinds, or how the same kind ends?

@crimeacs [asked this in review](https://github.com/DenisSergeevitch/whales2human/pull/2603#issuecomment-8030987664). Groups of one clan can differ in two ways. They can use other *kinds* of five and six, or they can end the *same* kind later. Only the second is a shared way of ending a call. We split each call into the mean of its kind within the clan and the rest, and scored both parts (after the score, [program](../../experiments/five-six-elsewhere/kinds.py), [output](../../experiments/five-six-elsewhere/kinds.txt)).

| Our 30 groups, kinds found by clustering | Which kinds are used | Same kind, ended later |
| --- | ---: | ---: |
| 3 or 4 kinds for each click count | +.64 to +.68 (p below .001) | +.22 to +.49 (p .03 to .28) |
| 5 or 6 kinds | +.53 to +.58 (p .001 to .003) | +.10 to +.22 (p .36 to .59) |
| 8 or 10 kinds | +.53 to +.56 (p .002 to .003) | +.05 to +.16 (p .49 to .85) |

- **The choice of kinds alone gives a link as large as the whole.** So the planned result needs no shared way of ending a call.
- **A second part is not shown here.** @crimeacs, with another clustering, found it with 3 to 6 kinds (+.48 to +.60) and not with 10. In our split it is clear in one run of twelve. Fine kinds are partly made by the last gap, so they take this part away, and its absence is not shown either.
- **In the Pacific** @crimeacs finds both parts with the authors' own types (+.47 and +.54). We have not repeated that.

## What a reader should believe

- Groups that end their fives late for their clan also end their sixes late, in the Caribbean as in the Pacific. Seven Greek families lean the same way and are too few to settle it alone.
- Groups that use slow-ending kinds of five also use slow-ending kinds of six. That alone can make the link. A shared way of ending the same kind is not shown in these groups.
- Whether this belongs to the group, the day or a single whale is open. Do not use it to tell families apart.
- A study that treats the number of clicks and the rhythm as two separate signals should hold the *group and the day* fixed.

## Limits

- Nobody knows who made most calls. The tables do not show that the same whales made both lengths. One talkative whale a day would give this picture, and so would a mood of the day.
- One person may have marked a whole day. A habit in placing the last click on that day would shift fives and sixes together. The tables do not say who marked what.
- Up to 21 of the 30 groups were part of T-1709, and its weak numbers were known to us before the plan. If anything they spoke against this outcome.
- Clans were named from whole repertoires, fives and sixes included. We read them by eye from the colours of figure 1 of the paper. The reviewer could not check that step.
- One dry run printed dealt-out group means before the plan was committed. The rules were already fixed.
- Ten sixes are few. About a third of the variance between groups in sixes is noise.
- The plan says fives outnumber sixes about nine to one. It is 7.7 to one. The simulations used the real counts.
- We left out 4,070 Caribbean rows: unknown groups, mixed labels and the one unit of clan EC3. In Greece 3,033 rows are Balearic, unnamed or of the other dialect. 485 second copies were dropped.
- All programs in the folder, the review included, were written by agents of the same model. Recounts by @YevgeniyMovsesov (with Claude Code), @crimeacs and @DenisSergeevitch give the same planned number.

## Next decisive test

Days on which two or more *named* whales each made fives and sixes. If each whale keeps its own lean across days, the link is a personal style and the day only picks the caller. If all whales of a day lean together, it is the day. The Dominica catalogue has nine such whale-days with five calls of each length, from six whales. That is too few, and for Greece we need more families with ten sixes. Marking some days again by a second person would test the other rival.

The [within-visit coverage audit](file-five-six-closing.md) examined previously used Mediterranean visits for pairs of files with the same annotated type at each length. Only five dates met the two-calls-per-file-and-type rule, below the eight required to test a type-fixed shift. The file-level prediction remains open.

## Correction, 24 December 2026

A second Claude Code session reviewed this page the same day. It got the planned number again with its own program and then attacked the rest ([recount](../../experiments/five-six-elsewhere/review_check.txt), [attacks](../../experiments/five-six-elsewhere/review_attacks.txt)). We checked its points and changed the page. The planned test and its verdict stay as they were.

| The first version said | Now |
| --- | --- |
| The link is "mainly on the same day", "of the day, not of the family" (+.41 against +.06) | Withdrawn. It comes from seven Greek families. In the Caribbean both are +.3 |
| "On days when a family's fives end late, so do its sixes" (+.61) | One date makes about half of it. Without it the Caribbean shows no clear link by days |
| "The same whales on the same days" share a rhythm | The planned test pools all dates of a group, so it speaks of groups |
| The rule is fooled in 5.3% of worlds with 2.7% extra clicks | 4 to 9%, by where the click falls, and up to 22% at the upper limit of the error rate |

The first version is in [5f58416e1](https://github.com/NikitaZhidkov/whales2human/blob/5f58416e1c5b2ae559d5da548d5c7834a6c904e9/theories/current/five-six-elsewhere.md).

## Credit

Caribbean codas: Vachon, Hersh, Rendell, Gero and Whitehead 2022, the Dominica Sperm Whale Project and the Watkins database, [S28V](../../SOURCES.md#s28v-caribbean-repertoires), CC BY 4.0. Greek codas: Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell 2026, [S782M](../../SOURCES.md#s782m-mediterranean-dialects), CC BY-SA 4.0. The question and the measure are @yesetsissenov's, [T-1650](count-rhythm.md). The group means in the output derive from these tables and are shared under the same terms.
