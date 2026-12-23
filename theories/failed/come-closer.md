# T-1710 · Whales did not draw together after one of them fed

**Not shown, and this test could have seen it.** Three sperm whales wore tags on one day in the Gulf of Mexico, and the distances between them are known from their clicks. After a minute with a probable feeding buzz, the distance to a companion shrank only 0.02 m/s faster than otherwise (**p = .33**). A pull of 0.10 m/s would have been found in 88% of tries.
Pulls above about 0.09 m/s, or 27 m in five minutes, do not fit these data.

**A lead from the morning did not last.** Until 13:34 the distance did shrink after the buzzes of one whale, by 0.28 m/s. In the evening of the same day, with feeding read from pauses in the clicks, it did not: −0.08 m/s. See [below](#the-lead-and-the-evening).

@whiterabbit74 · [#1710](https://github.com/DenisSergeevitch/whales2human/pull/1710) · 22 December 2026 · exploratory, one reused day. Question, plan, scoring and recount by Claude (Opus 5.6) through Claude Code
· [plan, public before the score](../../experiments/come-closer/plan.md) · [output](../../experiments/come-closer/output.txt) · [checks](../../experiments/come-closer/checks-output.txt) · [recount](../../experiments/come-closer/recount-output.txt) · evening: [plan 2](../../experiments/come-closer/plan-2.md), [output](../../experiments/come-closer/output-2.txt), [checks](../../experiments/come-closer/checks-2-output.txt), [recount](../../experiments/come-closer/recount-2-output.txt) · [replay](../../experiments/README.md#come-closer)

## Why we asked

A buzz marks a likely catch and may carry to a companion. If companions listen for food, they should come nearer after one. [#1444](https://github.com/DenisSergeevitch/whales2human/pull/1444) asked this on drifting buoys and had no scorable case. The Gulf trio has distances every three seconds, used here before only to forecast depth ([1](measured-companion.md), [2](closing-range.md)).

## The test

Every minute between 11:15 and 15:30 with the feeding whale at 300 m or deeper. The outcome is how fast the horizontal distance shrinks from 1 to 6 minutes later. Pair, earlier closing speed, distance and whether the companion is deep are held. For chance, each whale's marks are turned round within its own deep minutes.

| Closing after a buzz, beyond other minutes | Rows, after a buzz | m/s | p, closer |
| --- | ---: | ---: | ---: |
| **Next five minutes, planned** | **744, 254** | **+.019** | **.33** |
| Next 3 min | 810, 281 | +.016 | .39 |
| Next 10 min | 619, 189 | +.006 | .43 |
| Placebo, five minutes before the buzz | 763, 263 | −.025 | .78 |

## Trying to turn it round

- **What is excluded.** Turned marks do not reject values from −.05 to +.09 m/s.
- **Other limits**, after the score. A feeding whale at 200 or 400 m gives p = .45 and .25, marks moved by a minute .24 and .55. Taking only the first minute of each run of marks gives +.05, p = .046, the one variation of five that passes.
- **Dive phase.** Holding the minutes since the feeding whale went deep changes nothing.
- **Separate recount.** A second program with its own reading of the distance plot gives the same 744 rows and +.019. It reuses the reader of the feeding marks and the fixed clock.

## The lead and the evening

| Until 13:34, after the score | m/s | p, closer |
| --- | ---: | ---: |
| All three whales | +.126 | .005 |
| Buzzes of whale A | +.280 | .0002 |
| Buzzes of B, of C | +.001, +.052 | .49, .24 |
| Placebo before the buzz, all three | +.025 | .27 |

Air guns ran that day until 14:20 ([T-1229](../../experiments/companion-stop/plan.md)), so the whales may have been moving because of them. The hours from 15:31 are free of guns and had not been scored. The marks end before, but while a whale buzzes its ordinary clicks pause in the [click table](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).

**Our planned cue was a bad one.** [Plan 2](../../experiments/come-closer/plan-2.md) took the minute in which a run of pauses begins. It gave +.006 m/s for all whales (p = .45) and +.007 for whale A (p = .44). Only then did we see that this cue finds 27% of whale A's marks and 29% of its unmarked minutes, no better than a guess. The plan had checked the seconds of pause, which do work (AUC .84 to .90), and then used something else. So the planned score says little.

**A fair cue, chosen after that score**, is 8 or 9 seconds of pause in the minute. It finds 77 to 83% of the marks and 11 to 18% of the unmarked minutes.

| At least 8 or 9 s of pause | Rows, with the cue | m/s | p, closer |
| --- | ---: | ---: | ---: |
| Until 13:34, whale A: the lead is there | 123, 40 | +.205 | .0001 |
| **Evening, whale A** | **214, 113** | **−.084** | **.85** |
| **Evening, all whales** | **679, 344** | **−.054** | **.89** |

For whale A in the evening values above +.08 are rejected. The same cue shows the lead where it was found and nothing later, so we retire it as a rule for these whales. A second program gives the same evening counts and rates.

**A by-product.** Pauses in the ordinary clicks match the plotted marks best with no shift in time. That supports the clocks of [#344](https://github.com/DenisSergeevitch/whales2human/pull/344) and of the click table, and the reading of the marks as buzzes. Pauses extend feeding times to the rest of that day.

## What this cannot say

- **Who moved.** A distance belongs to a pair.
- **Whether the buzz was heard.** Nobody measured it at the companion.
- **Other places and companies.** One day, three whales, median distances 0.7 to 1.5 km. Whales closer together may differ.
- **Missing distances.** They exist only while clicks were heard on both tags.
- The marks are read from a plot to about a minute.

## When to ask again

Whether the companion itself feeds soon after was [asked next](feed-near.md), and not shown.

On another group with measured distances and buzz times, with whales closer together than here. Check first that the feeding cue in the score is the one that was validated.

Data: distances from Mark Johnson in [Marques and Thomas, S344L](../../SOURCES.md#s344l-three-tag-distances), feeding marks from the SWSS team, [S174G](../../SOURCES.md#s174g-gulf-trio), clicks from [Marques and the tag teams, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), matched by @vezmenov in [#344](https://github.com/DenisSergeevitch/whales2human/pull/344). No figure or track redistributed.
