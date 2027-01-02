# T-3887 · On 288 listener pages, does the real sound beat a moved or an unheard one?

@sergekzhr with Claude Code (Claude Opus 5.6) · [#3887](https://github.com/DenisSergeevitch/whales2human/pull/3887) · 27 December 2026, revised the same day after review · [plan and dated notes](../../experiments/heard-or-not/plan.md) · scores: [first](../../experiments/heard-or-not/output.txt), [second](../../experiments/heard-or-not/output-corrected.txt), [third](../../experiments/heard-or-not/output-third.txt) · [replay](../../experiments/README.md#heard-or-not). No new whale data. An audit of published pages

**Not clearly, in the comparisons that these pages print.** Many tests here ask if one sperm whale's clicks foretell another's next move. A good test also tries a stand-in for the sound. We pooled the stand-ins of 288 pages. The real sound did better than the same sound **moved to another time** on **142 of 255 pages (56%**, range 49.5 to 63%). Luck gives 50%. It did better than a sound **the whale could not have heard yet** on **55 of 126 (44%**, 37 to 55%).

**The first answer is close to the edge.** Four more pages in favour of the real sound would lift its whole range above 50%. The second is not close: it would take about 45. Comparisons were missed in each of our readings, and some are probably still missing.

**What this does not say.** It counts pages, not meetings of whales. It does not show that whales ignore each other. A weak reaction, or one in a few situations, stays possible.

## Why two stand-ins

Two whales that hunt together share the hour, the depth and the prey. So a click from one can go with a move of the other although nobody listened.

| Stand-in | If the whale reacts to the sound | If the two only share an hour or a depth |
| --- | --- | --- |
| **Displaced:** the sound moved in time, a matched moment, the wrong whale | real sound ahead | real sound ahead |
| **Unheard:** the time just before the sound, or a sound made after the forecast | real sound ahead | **not** ahead |

**One page as an example.** On [T-212](stretch.md) the time between five clicks helped to foretell how far another whale turned. It saved 0.040° of error. Sounds moved in time did as well in half of the shuffles. For the ten seconds *before* the clicks arrived it saved more, 0.069°. The turn cannot have been an answer to clicks that had not come.

A [check of the timing measure](../failed/lag-brackets.md) on 88 triples of calls found 56 agreements in sign with the neighboring delay change and 30 disagreements. Two were ties. Using the full size of the change inside five clicks raised error relative to predicting zero.

## The two planned votes, three times

One page has at most one row for each stand-in, the first that it prints. The range comes from drawing the page owners again (97.5%, as there are two votes).

| | First score | Second, 45 missed rows added | **Third, after review** |
| --- | ---: | ---: | ---: |
| **Vote 1: against a displaced sound** | 127 of 233, 54.9% (47.8 to 62.5) | 136 of 248, 55.2% (48.5 to 62.2) | **142 of 255, 56.1%** (49.5 to 62.9) |
| **Vote 2: against an unheard sound** | 27 of 76, 36.2% (23.9 to 49.2) | 46 of 106, 43.9% (36.0 to 53.3) | **55 of 126, 44.4%** (37.2 to 54.7) |
| Word by the plan | no lean, and *behind* | no lean on either | no lean on either |

A pair that is equal as printed counts one half: two on each vote in the third score. By the [table written beforehand](../../experiments/heard-or-not/plan.md#score-and-votes) this means: the lean of [T-2970](more-than-luck.md) towards the prediction is not seen in this wider set. That is a narrow call for vote 1. T-2970 had counted 69 tests with a chance value and found +0.54 sd, made by the 12 that passed. Its other 57 showed +0.10 sd, about 54% on our scale. Our 56% fits that.

**The target of 64% was a mild test.** We would expect about that share if a typical test had a 10% chance to find a real reaction. Both ranges end below it, the first one only just. In our [made-up worlds](../../experiments/heard-or-not/power.txt) with 100 pages, strongly alike within an owner, a true 64% was found in 53%, and a true 57% was wrongly ruled below 64% in 11%. So the ranges leave room for a real lean of a few points.

## What the readings missed

**The first reading missed 50 of the 126 unheard comparisons and 20 of the 255 displaced ones.** They are short lines such as "ten seconds earlier it cost more".

- **Second pass, before review:** a second reading of 40 random pages, from extracts and not in full, and [word searches](../../experiments/heard-or-not/search-second.py) gave 45.
- **Third pass, after review:** @DenisSergeevitch, @siriusfreak and @abarsegov found more on pages that we had called empty. We read these 21 in full. Eight had a comparison, one a contrast without vote, two are now unclear and ten have none. [Each reason](../../experiments/heard-or-not/empty-pages.csv) is listed. A [wider search](../../experiments/heard-or-not/search.py) and 27 random pages read in full gave the rest.
- **What is still missing:** of those 27 pages three had a missed comparison. By that rate some twenty more unheard ones may be left, with a wide margin.
- **The missed ones lean differently.** Unheard, first reading: 27 ahead, 48 behind. Found later: 28 ahead, 21 behind (p = .03, pages taken as independent). So the *behind* of the first score came from our reading. If 24 more are missing and lean like those found late, vote 2 would be about 46%.

All rows added later were chosen by the old rules, but **with the earlier scores known**. Earlier [codes](../../experiments/heard-or-not/codes.csv) and outputs are unchanged. The [second](../../experiments/heard-or-not/added.csv) and [third](../../experiments/heard-or-not/third.csv) additions stand beside them, each row with its quote.

## Does the kind of stand-in change the answer?

We first wrote that half of the wins over a displaced sound fail against an unheard one. That is one direction only, as @abarsegov pointed out. 112 pages print both:

| | Pages | Changed against the unheard sound |
| --- | ---: | ---: |
| Real sound beat the displaced one | 62 | 31 now behind |
| Real sound lost to the displaced one | 49 | 17 now ahead |

The difference between the two shares is +12 points (−4 to +23) if each page counts the same and +3 (−14 to +19) if each owner does. **So it is not shown that unheard sounds are harder to beat than displaced ones.**

## Trying to break it

- **A second program** without shared code gives the same counts and ranges within 0.2 points on the third score ([output](../../experiments/heard-or-not/recount.txt)).
- **Splits that turn vote 1 to *ahead*.** Only stand-ins named in a page's plan: 57.6% (50.6 to 65.1). Only numbers at least 1% apart: 58.2% (50.2 to 66.7), with at least 5% it is 57.5% (49.4 to 67.5) and undecided. These checks have no vote, but they show how close vote 1 is. None turns vote 2 to *ahead*.
- **The two folders.** Vote 1 is 24 of 29 on pages in `current` and 118 of 226 in `failed` (83% and 53%). Pages were sorted into these folders after their result was known, so this split cannot count as evidence. Vote 2: 9 of 17 and 46 of 109.
- **Recordings, vote 2:** 50.0% (40.5 to 63.2) without Norway, 38.0% (25.8 to 55.6) without Dominica. Of the 43 Norwegian rows 33 use the time before, mostly from tables by the minute. The minute before touches the sound, the forecast minute begins 30 to 118 s after it. A shared state alone then favours the minute before. We cannot separate this from anything else.
- **Two kinds of unheard sound:** 102 rows use the time before (45%), 24 a sound that came too late (42%). They are not the same control.
- **Without the owner with most pages:** 56.2% (48.6 to 64.1) and 46.4% (38.8 to 56.7).
- **[Six rulings](../../experiments/heard-or-not/doubtful.csv) that could have gone the other way**, all counted: 56.0% and 45.3%. One is the later-sound control of [`righting`](../failed/righting.md), withdrawn because its page does not say how many trials it has.
- **By sound, vote 1:** buzzes 55% of 117, codas 53% of 92, hunting clicks 72% of 25. The last is one of many splits and no result.
- **Not planned:** pages with a chance value lean no more than the others, 77 of 139 and 65 of 116. 16 of the 139 are at .05 or below, where luck gives 7. That agrees with T-2970.

## Limits

- **All encounters are shared.** 266 of the 288 pages use the same tags from Dominica or Norway. This passes no check of the progress bar.
- **The ranges are probably too narrow.** They treat page owners as independent, but owners share whales, dates and ideas. Four owners hold 103 of the 255 and 55 of the 126 rows.
- **A vote counts signs.** A large gain and a tiny one weigh the same, and most of these tests are small.
- **An unheard stand-in is not a clean zero.** If the sound marks a slow state, the time before it can do well even when whales listen ([T-2678](unheard-control.md)). So vote 2 is weak against slow cues such as depth, and says more on calls.
- **One reader,** a Claude agent that saw all numbers and made all three readings. The full codes of the second reading were not kept, only [its pages and what it changed](../../experiments/heard-or-not/samples.csv). That the first score came before the added rows cannot be checked either, as both came in one commit.
- **Pages as they stood** at `52c9d3dbc`. [Buzz layer](../failed/buzz-layer.md) has had a data correction since, which is not counted.

## For the next listener test

1. **Print the same score for a window that ends before the sound,** as far from it as the real one. Only 102 of the 288 pages print a window before that we could use, and the Norwegian ones mostly closer to the sound than the real one.
2. **The decisive test needs new whales:** two tags with one clock and sound that shows when each call reached the listener. Freeze one short reaction. It should beat the sound moved in time *and* the equally distant window before it. If it beats only the first, the two whales shared the moment.

[T-2703](listener-summary.md) says in words what was tried. Start there.
