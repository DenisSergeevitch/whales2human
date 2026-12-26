# Plan · After more calling, does a pilot whale group swim closer together?

Owner @aliseychik with Claude Code (Claude Opus 5.6). Committed before any score on the true alignment. 26 December 2026.

**Question.** Long-finned pilot whales off Norway were followed by boat while one of them wore a sound tag. Every few minutes the crew noted how far apart the group swam. The table (Visser and others, [doi:10.5061/dryad.bp5t6](https://zenodo.org/records/4944921)) gives the seconds of calls on the tag before each note. If the group has called more, is it closer together at the next look?

**Why this table.** Our listener tests almost always lack one of two things: sound that surely reached the animals, or what the others did next. Here the sound was recorded within the group, and spacing is a move of the others. It is another species and a whole group, so it is a control for our question and not a result about sperm whales, codas or one listener.

**Two explanations.** (1) Calls help a loose group to gather: more calling, then a step closer at the next look, beyond the spacing now. (2) Calling goes with what the group is doing anyway: it goes with the spacing now, or with the calling after the next look as well, and adds nothing ahead.

**Closest results.** The authors tell how calling differs between contexts, spacing among them. They describe the same moment and, as far as I know, no next look. I have not read the full paper. Here: [T-2814](../../theories/failed/heard-company.md), beaked whales, company heard on the tag and the next minute. No page uses this table, and no encounter is shared.

**What I have seen.** Column names, the first eight rows, counts of each category per tag, the number of spacing changes per tag, and the times. Calling and spacing were joined only after the sound had been turned round.

## Rules

- **Cases:** a look *t* with a look before and after it in the same tag, each at most 10 minutes away. 508 looks, 7 tags, 2009 and 2010.
- **Which way the sound lies.** The note does not say whether a row's sound comes before or after its time. The seconds of a row fit into the interval before it in 539 of 542 rows, after it in 455. So I read it as before.
- **Sound:** calls of all three kinds as a share of calls, clicks and silence in the row of look *t*. One SD, within tags, is 13% of the time.
- **Target:** spacing at look *t*+1 less spacing at look *t*, in steps from very tight (0), tight, loose and very loose to solitary (4). Below zero is closer. One SD is 0.72 steps.
- **Known before:** spacing now as a category, spacing at the look before, share of clicks, greatest depth, foraging or not, group size, minutes to the next look, and a constant for every tag.
- **Score:** least squares slope, in SD per SD. **Interval:** one tag left out at a time, Student's t with 6 degrees of freedom. In [T-2814](../heard-company/few.txt) redrawing few encounters gave intervals that were too narrow. **Chance:** the sound of each tag turned round by at least three looks, 9,999 draws, two-sided.

## Verdict

- **Calling foretells spacing** if p ≤ .05, the interval leaves out zero and no left-out tag turns the sign. It counts as a lead for *gathering* only if the slope is negative and at least twice as large as that of the calling **after** look *t*+1. Otherwise it is shared context.
- **Smaller than useful** if the interval lies within ±0.20.
- Otherwise **undecided**.

## What could this study detect?

[power.txt](power.txt), sound turned round and an effect planted: 0.15 is found in 91% of 300 trials, 0.20 in 98%. With nothing planted 3% pass, and 94% end as "smaller than 0.20". A true 0.20 is called smaller in 2%. The interval holds the planted value in 92 to 95%.

**Limits known now.** Seven tags. The tag hears its wearer best, so the calls may be the wearer's own. Spacing is judged by eye, at the surface, in coarse steps. The follows had other aims, and some may hold experiments: the table does not say.

## Corrected after the score

*26 December 2026.* The data DOI above is wrong. The right one is [10.5061/dryad.6rj64](https://doi.org/10.5061/dryad.6rj64), as the linked Zenodo record says. "Off Norway" was my assumption: the record says Northeast Atlantic. The abstract, read after the score, adds that outside foraging these whales were more silent in larger and closer groups. No rule, file or number changes.
