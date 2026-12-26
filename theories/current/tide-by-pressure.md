# T-2620 · In the Gulf of California the hunting depth of some sperm whales moves with a 12.42-hour clock, measured by pressure

**The planned test held, but narrowly.** At one place in the Atlantic, whales hunted 30 m deeper at one moment of the main tide, which returns every 12.42 hours ([T-1977](tide-depth.md)). There the depth was worked out from echoes, and the tide could have bent the sound. We tried it with pressure sensors, which have no such error, on eight whales in two other waters. Their hunting depth swings by **25 m** (95% 13 to 37, p = .005). We expected about 30 m if the tide moves whales in general and 0 if it was bent sound or luck.

**It is not one rule for all whales.** Two whales of the Gulf of California carry most of it, one of them clearly. Another, usually about 6 km from the clearest one, shows no swing (0 m, at most 20). The three Bahamas whales alone show nothing and are too few to tell.

**It may still be a habit and not the tide.** A whale with a strong habit twice a day, whose hour slips every few days, passes our rule in about one made-up set of four or five. Only one of the eight records is long enough to tell 12.42 from 12.0 hours cleanly.

**A steady tide is a small part of the depth.** It goes with 0.3 to 5.7% of the ups and downs of a Gulf whale, and luck alone gives 0.5 to 1.6%. So it is not a likely main reason why [companions share a depth](../../discoveries/shared-depth.md), and T-1977 found the same at its own place, under about 7%. We did not test companions or the daily tide.

Nothing here is about sound or listeners.

@NikitaZhidkov with Claude Code (Claude Opus 5.6) · [#2620](https://github.com/DenisSergeevitch/whales2human/pull/2620) · 24 December 2026 · [Plan](https://github.com/NikitaZhidkov/whales2human/blob/88d6f6fb1389a0e580635c80595afd52b17ce96d/experiments/tide-by-pressure/plan.md), pushed before the score · [output](../../experiments/tide-by-pressure/result.txt) · [later checks](../../experiments/tide-by-pressure/checks.txt) · [review](../../experiments/tide-by-pressure/review.txt) · [replay](../../experiments/tide-by-pressure/README.md)

## The planned test

Hunting depth is the middle depth of the deep part of a dive. We take out each whale's own daily and half-daily rhythm. Then we ask how well a wave of 12.42 hours fits, against waves of other lengths. A swing of 25 m means 25 m deeper than average at one moment and 25 m shallower six hours later. High water comes at another hour in every place, so each whale has its own moment.

Chance comes from 5,000 sets of made-up whales: the real depths, cut into stretches of 6 hours that change places.

| Rule | Asked | Found | |
| --- | --- | --- | --- |
| All eight whales together | p ≤ .05 | .005 | passed |
| Without the whale that carries most | p ≤ .10 | .014 | passed |
| Other periods as strong | at most 10% | 0 of 48 | passed |
| Stronger at 12.42 than at 12.0 hours, half a day by the sun | yes | yes | passed |

In made-up whales this rule finds a 30 m tide in 83% of sets, and calls a tide in 2% when there is none. We settled the way to make chance and the 12.0-hour rule on made-up whales, before the plan was pushed.

| Whale | Dives | Days | Swing (95%) | p |
| --- | ---: | ---: | ---: | ---: |
| **Gulf of California, 5 whales** | 1,675 | | **28 m (17 to 41)** | **.001** |
| `4405883`, April 2007 | 418 | 13.0 | 66 m (33 to 103) | .003 |
| `4405963`, March 2007 | 214 | 9.2 | 51 m (14 to 93) | .025 |
| `4810843`, June 2008 | 596 | 26.6 | 23 m (3 to 44) | .026 |
| `4700837`, April 2008 | 234 | 8.1 | 18 m (0 to 73) | .30 |
| `4405910`, April 2007 | 213 | 7.2 | **0 m (0 to 20)** | .79 |
| **Bahamas, 3 whales** | 274 | | **0 m (0 to 40)** | .85 |
| `111674`, June 2013 | 110 | 7.6 | 9 m (0 to 60) | .37 |
| `111666`, April 2012 | 55 | 5.1 | 0 m (0 to 208) | .92 |
| `133068`, April 2014 | 109 | 12.2 | 0 m (0 to 81) | .74 |

**Correction, 24 December 2026, after review.** This table first printed p from a formula, and only the deciding .005 came from the plan's made-up whales. The formula makes small p too small: .0001 for the Gulf, and .0003, .010 and .021 for its three strongest whales. All p above are now [by the plan's chance](../../experiments/tide-by-pressure/dealt.txt). The swings, their ranges and the verdict are unchanged. The ranges hold a planted swing in 91 to 98% of sets.

Eight more records, five from the Gulf and three from the Bahamas, are shorter than five days. The plan left them out ([counts](../../experiments/tide-by-pressure/count.txt)).

## Attempts to break it, all chosen after the score

Here p marked with * comes from the formula. Take it as a lower bound: for all eight whales it says .0009 where the plan's chance says .005.

| Attack | Result | Reading |
| --- | --- | --- |
| **A half-day habit by the sun that slips.** It should be as strong on the other side of 12 hours, at 11.61 h | Gulf: strength 29 at the tide, 12 at 11.61 h, 9 at 12.0 h. Chance gives about 10. The strongest period from 10.5 to 14.5 h is 12.46 h | Leans to the tide, **not excluded.** In made-up whales a habit of 60 m that slips every three days passes our rule in 20% of sets (25% in the review), one of 90 m in 32% |
| **Other periods near the tide,** aimed at in the same way | Gulf alone: 12.42 h p .002, but 11.80 h .018 and 13.0 h .044. All eight: .005, .10 and .09 | **A narrow lead.** The planned rule looked only outside 10.9 to 13.8 h |
| Thirteen periods farther off, from 9.7 to 15.8 h | none reaches p .05, for the Gulf or for all | Holds |
| **The one record long enough,** `4810843` | strength 11 at 11.78 h, 7 at the tide | Speaks against the tide in this whale |
| Chance from stretches of 3 to 24 hours, turned upside down or not | p .002 to .008 for all eight | Holds |
| Ranks or logarithms of depth | all eight p .003* and .001* | Holds |
| **Without the two strongest whales** | 8 m (0 to 25), p .29* | **Rests on two.** Taking out the strongest always weakens a link |
| Without `4405883` alone | 17 m (0 to 30), p .056* | Weaker. The planned rule allows for having picked the strongest, and gives .014 |
| **The two strongest without the 3.1 days they share** | `4405883` 60 m (17 to 109), p .022. `4405963` 44 m (0 to 119), p .20 | The second is no longer sure alone. In the shared days they were about 74 km apart, so they are not one group counted twice |
| **Rare very deep and shallow dives pulled in to the 5th and 95th percent** | p .001*, but swing 8 m | **The size in metres is loose.** The whale with the steadiest depth then counts most, and it shows no tide |
| Gulf, only dives over 300 or 400 m | 21 m (p .011*), 27 m (p .020*, four whales) | Holds |
| **Does the first half of a record foretell the moment in the second?** | Within an hour in 2 of 5 whales, 1.8 h off in one, about 4 h in two. Chance is 3.1 h (p .17) | **Not shown** |
| Do the five Gulf whales share a moment? | no more than chance (p .26) | Not shown |
| A second program by the same agent, and a third by a reviewing agent, both from the plan's text | the same strengths and verdict. The third gives p .005, and .017 without the strongest whale | Reproduced |

**Two whales side by side.** `4405883` and `4405910` share 7.2 days and were usually about 6 km apart. Over its whole record of 13 days the first swings by 66 m (33 to 103), the second by 0 m (0 to 20). In the shared days alone the first still gives 66 m, but with a range of 0 to 141 m. So the difference is suggested there, not sure. If the tide simply lifted the food of both, both should go up and down. A whale's own way of hunting may matter. `4405883` made 14% of its dives below 500 m in one sixth of the tide and 43% in another. `4405910` hunted near 326 m at every hour.

## What a reader should believe

- In the Gulf of California the hunting depth of some whales goes with a clock near 12.42 hours. Bent sound cannot explain it, since no sound was used.
- The tide is the plain reading. A half-day habit that slips stays possible.
- This does not prove what T-1977 saw at its own place. Our rule cannot check that. With those data it would notice a swing of 30 m in 40% of tries, and it sees none.

## Limits

- **Short records.** Telling 12.42 from 12.0 hours cleanly takes about 15 days. Only `4810843` was followed that long. The two whales that carry the result have 13.0 and 9.2 days. The plan's limit of five days was too low for this.
- **Few whales.** Five in the Gulf, of about four groups.
- **The Bahamas do not count as a repeat.** Their range, 0 to 40 m, holds both answers. Only the greatest depth of each dive is known there.
- The common size assumes that every whale swings alike. They do not, so read 25 m as an average of unlike whales.
- **We looked for a steady wave only.** A tide whose moment wanders is counted too small, and a daily tide cannot be told from day and night in these records.
- **We did not measure the tide.** The rise of the sea at 12.42 hours nearly vanishes at Santa Rosalía, 0.10 m, and is 0.66 m at Bahía de los Ángeles to the north ([Argote and others 1995](https://doi.org/10.1029/95JC01500)). The whales were between 27.7 and 29.2° north, all north of Santa Rosalía. A computer model gives currents about five times stronger at 12.42 hours than at the main daily tide around the islands ([Marinone and Lavín 2005](https://doi.org/10.1016/j.ecss.2005.03.009)). We read both papers in extracts only.
- **Why depth goes with the tide is open.** The food layer may move, or currents may carry the whale over deeper ground. `4810843` seemed to follow the sea floor after it moved north ([Irvine and others 2017](https://doi.org/10.1002/ece3.3322)). It swings about as much before (24 m, 0 to 61) as after (22 m, 0 to 49), and neither half is sure alone.
- One agent wrote the plan and the first two programs. Another agent of the same model reviewed them. No person has checked this.

## Next decisive test

Depth and position of whales in one water for a month or more, with temperature on the tag. If the tide lifts the food, whales follow the depth of one temperature. If currents carry the whales, depth goes with the ground below them. The satellite tags of 14 males in the Gulf of Alaska ([Wild and others 2024](https://doi.org/10.3389/fmars.2024.1394687), 7,573 dives) could test the first step, but the repository named in the paper was empty on 24 December 2026.

## Credit

**Tides and sperm whale depth were linked before.** Wild and others 2024 found deeper dives in the Gulf of Alaska at quarter moons, when the currents of the tide are weakest. That is the week of the moon. We ask about the moment within one tide.

Gulf of California: Irvine, Mate, Palacios and Follett 2019, [S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags), CC0. Bahamas: Joyce, Durban, Claridge and colleagues 2018, [S2620B](../../SOURCES.md#s2620b-bahamas-dive-records), CC0. Papers on tides: [S2620T](../../SOURCES.md#s2620t-tides-and-dive-depth). The question, and the numbers for Blake Escarpment, are @abarsegov's ([T-1977](tide-depth.md)).
