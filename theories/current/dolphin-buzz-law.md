# T-2628 · "Longer is faster" in Risso's dolphins: calls or hunting?

**Undecided by both of our planned tests. These data do not show that Risso's dolphins shorten their calls, and do not show the opposite.** A 2025 study says that whales, like people, build longer sequences from shorter parts. Among toothed whales it found this most strongly in Risso's dolphins, in fast click series that it took as burst pulses, which are calls. The study that made the recordings had sorted these series into calls and **buzzes, made while catching prey**. The later study did not use that sorting.

What we counted after the score speaks against reading the result as calls:

- **Between 17% and 26% of the gaps between clicks, at the very most, can come from the calls on the 2016 list.** The number depends on how long a call lasts. It needs no matching of clocks. The list leaves out one kind of sound, a whistle together with clicks.
- **Buzzes that all run down one course give such a pattern without any saving.** A buzz speeds up as it goes on, so a longer one has more of the fast part. With a course taken from the real clicks and lengths dealt out at random, the published recipe gives −0.33 on average and says "law" in 50 of 50 tables. The real slope is −0.44. So one course gives about three quarters of it, not all.
- **The pattern stays without the listed calls.** We took out as many pieces as there are listed calls, always those that support the pattern most. The slope goes from −0.44 to −0.38. Taking out as much time as the calls can fill, it is −0.27 at the weakest.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2628](https://github.com/DenisSergeevitch/whales2human/pull/2628) · 24 December 2026 · [plan, public before the score](../../experiments/dolphin-buzz-law/plan.md) · [output](../../experiments/dolphin-buzz-law/output.txt)

## The finding we tested

In human speech longer words tend to have shorter sounds. This is Menzerath's law. [Youngblood (2025)](https://doi.org/10.1126/sciadv.ads6014) looked for it in 16 whale species, found it in 11 and released data and program, which made this check possible. The number is a slope: 0 means that length does not matter, and below 0 that longer sequences have shorter gaps.

For Risso's dolphins the study took a table of clicks by [Arranz et al. (2016)](https://doi.org/10.1242/jeb.144295), cut it wherever two clicks are 16 ms or more apart, and counted each piece as a burst pulse. Our program gives the published value to the last digit: **−0.420** (−0.448 to −0.392), from 117,641 gaps in 1,433 pieces.

**One dolphin is in there twice.** Tag 14 repeats tag 13 for 55,414 rows, a slip in the 2016 table [noticed here before](late-click.md). Without the copy the slope is −0.437, so this does not matter for the result. All numbers below leave the copy out, which gives 11 dolphins.

**A piece is often only a part of a sound.** The listed buzzes of the 11 dolphins last 807 s and the listed calls 63 s, but all pieces together only 313 s. A piece has 82 gaps on average, a buzz in the 2016 study 359 clicks. So "a longer piece" can also mean "a longer stretch without a missed click".

## Planned test 1: which sounds are in the pieces? Undecided

The click table has no clock. We laid the listed sounds over it by their times and durations, without telling the program which were buzzes.

| Share of the gaps | In listed buzzes | In listed calls | In neither |
| --- | ---: | ---: | ---: |
| **Planned matching** | **48%** | **2%** | 50% |
| The same with wrong times | 14% | | |
| Looser matching, after the score | 84% | 1% | 15% |
| The same with wrong times | 42% | 1% | 56% |

We had asked for 70% in buzzes, so the verdict is undecided. The planned matching wants the duration to agree within 0.2 s, which fails where clicks are missing from the table. We think this is why half stays without a label, but have not shown it. The looser matching finds many more, and is also fooled more often.

The 2% is probably too high. The list also says how long ago the last ordinary click was, and the plan did not use that column. For 112 of the 145 calls it was 10 s or more. The reviewer's program placed 34 of these, 21 of them on spots with five or more ordinary gaps in the 10 s before, where they do not belong.

**The ceiling, after the score.** We gave each dolphin's listed calls its fastest pieces, as many as fit into the time that the calls last.

| How long a listed call lasts | Gaps that can be listed calls, at most |
| --- | ---: |
| As in the list, 0.43 s on average | 17% |
| The same and 0.1 s more for rounding | 19% |
| 0.83 s each, the average printed in the 2016 paper | 26% |

This holds for **listed** calls only. The 2016 paper says that sounds made of a whistle and clicks at once were heard but not analysed. Their clicks may be in the table, and nobody has counted them.

**How far could the listed calls move the slope?** @solucas1 pointed out that the ceiling does not say this: it counts gaps, but the model gives every piece its own level, so a short piece weighs more than its share of gaps. @solucas1 dropped from each dolphin as many pieces as it has listed calls, always those that support the slope most. We rebuilt this with our own program and get the same numbers (first two rows). One listed call can lie in several pieces, so we also dropped as many pieces as fit into the time of the calls. All of this was chosen after the score ([output](../../experiments/dolphin-buzz-law/drop.txt)).

| Dropped in each dolphin | Pieces left | Slope (95%) |
| --- | ---: | ---: |
| Nothing | 1,105 | −0.437 (−0.470 to −0.404) |
| **As many pieces as listed calls** | 980 | **−0.380** (−0.414 to −0.345) |
| Pieces for the time of the calls, as listed | 844 | −0.301 (−0.340 to −0.263) |
| The same, 0.83 s for each call | 778 | −0.268 (−0.308 to −0.229) |

125 pieces go in the second row and not 145, because tags 5 and 12 list more calls than they have pieces. Tags 5, 6 and 12 drop out whole. Another way to pick the pieces gives −0.387 to −0.388 in that row, and nearly the same values below it. The choice is harsh, since real calls would hardly all be the pieces that fit the pattern best. It is not a proven worst case. **So the listed calls alone do not make the slope.** This does not tell whether calls follow the law.

## Planned test 2: is a longer piece faster at the same place? Undecided

If a dolphin saved time on long pieces, their **first ten** gaps should be shorter too. If all pieces follow one course, the first ten are the same and only the later part differs. Seven dolphins have enough pieces, 320 in all.

| Dolphin (tag) | Pieces | Slope, whole piece | Slope, first ten gaps |
| --- | ---: | ---: | ---: |
| 2 | 50 | −.23 | −.04 |
| 7 | 15 | −.51 | −.26 |
| 10 | 96 | −.20 | +.02 |
| 11 | 35 | −.26 | −.05 |
| 12 | 22 | −.16 | +.16 |
| 13 | 85 | −.37 | −.11 |
| 15 | 17 | −.42 | −.12 |
| **Mean (95%)** | | **−.31** (−.42 to −.19) | **−.06** (−.18 to +.07) |

Longer pieces are faster in all seven dolphins. At the same place this is not shown. The rule asked for a lower end above −.15 to say that one course is enough, and it is −.18. So a small part may be there from the start.

**After the score:** the two slopes differ by .25 (.21 to .29), and by a similar amount in five other versions. So **most of the pattern comes from the later part of the piece.** @solucas1 added two more places on the same 320 pieces, and we get the same: −.10 (−.22 to +.02) for gaps 11 to 20 and −.31 (−.42 to −.21) for the last ten. The slope grows along the piece, as one shared course would make it. What should one course give?

| | Difference |
| --- | ---: |
| Real pieces | .25 (.21 to .29) |
| One course taken from 65 long real pieces | .18 |
| One course as in our made-up dolphins, which is steeper than the real one | .32 |
| The same made-up course with a link of −.2 on top | .31 |
| Link of −.2, no course | 0 |

The .18 is a rough value without an error range. It is less than we see. So one shared course leaves a part of the later speeding up without an explanation too. The last rows show that this measure cannot tell a course alone from a course with a small extra link.

The 2025 study also has a model with the place in the sequence. It cannot settle this. There the place is a share of the whole, from 0 to 1, which has the same average in every piece and so cannot change the slope for length (it stays −0.420).

## A third explanation: missed clicks

Where a click is missed, two gaps become one long gap. If some buzzes lose more clicks than others, they get shorter **and** seem slower. The same worry was tested for [sperm whale codas](missed-click-slope.md). The reviewer made up buzzes with no course and no link:

| Clicks missed | Slope by the published recipe | "Law" in |
| --- | ---: | ---: |
| None | 0.00 | 1 of 50 |
| 5% on average, uneven | −0.15 | 50 of 50 |
| 10% on average, uneven | −0.20 | 50 of 50 |

The real pieces show a trace of it. Gaps at least 1.6 times as long as those around them are 8.8% in pieces of 20 to 49 gaps and 1.6% in pieces of 200 or more. **But this is not the main cause.** With such gaps set to the level around them, test 2 changes little: −.29 (−.42 to −.16) for the whole piece and −.07 (−.20 to +.07) for the first ten.

## Dolphin by dolphin

After the score we ran the published recipe on each dolphin with 1,000 or more gaps.

| Dolphin (tag) | Listed buzzes | Listed calls | Slope (95%) |
| --- | ---: | ---: | ---: |
| 2 | 91 | 14 | −0.29 (−0.41 to −0.18) |
| 7 | 23 | 2 | −0.62 (−0.81 to −0.43) |
| 10 | 261 | 0 | −0.50 (−0.55 to −0.45) |
| 11 | 61 | 11 | −0.72 (−0.84 to −0.61) |
| 12 | 34 | 88 | −0.47 (−0.61 to −0.34) |
| 13 | 133 | 18 | −0.38 (−0.44 to −0.33) |
| 15 | 17 | 1 | −0.11 (−0.26 to +0.04) |

Dolphin 10 has no listed call and shows the pattern, so listed calls are not needed for it. **But the slope does not follow the share of calls.** Dolphin 12 has the most calls and nearly the same slope. Dolphin 15 has almost only buzzes and shows nothing clear. Each slope here is measured in units of that dolphin's own spread, so the sizes should not be compared closely with each other or with −0.44. The table of test 2 has one unit for all.

## Could the tests have worked?

Measured before the score, 200 made-up samples of seven dolphins. Their course is steeper than the real one:

| Made-up dolphins | Published recipe says "law" | Test 2 says "faster from the start" |
| --- | ---: | ---: |
| No link, one course | **100%** | 0.5% |
| Link that gives the published size, no course | 100% | 97.5% |
| The same link on top of a course | 100% | 86% |
| Half that link on top of a course | 100% | 40% |

Test 1 found the truth in all 120 made-up samples. The real table was harder than those.

## What stays of the study

- **The other 15 species are untouched.** Sperm whales are in it with codas, a different sound. We did not test the labels of any other species.
- Without Risso's dolphins the count would be 10 of the other 15 species, and 4 of the other 8 toothed whales.
- Risso's dolphins give 19% of all the parts and gaps in the study (117,641 of 610,219). They also show the strongest speeding up along a sequence among its toothed whales, −0.196 in Table 2 of its [supplement](https://masonyoungblood.github.io/whale_efficiency/supplement/supplement.html), which [we rebuilt](../../experiments/dolphin-buzz-law/position.txt). Its general result, that whales shorten later parts, may lean on them. We did not refit it, because part of the data is closed.
- The author himself discusses a bodily origin of the law. Our result does not go against that.

We have not asked the authors of either study.

## What follows for sperm whales

Sperm whales also make buzzes while hunting. Fast clicks taken from a tag must first be sorted into codas and buzzes. And "longer is faster" alone cannot serve as a mark of talking, since a dolphin with 261 listed buzzes and no listed call shows it. **It does not follow** that the pattern in codas is false. That was tested apart, by clan and by island: [longer codas](longer-faster.md) and [the Caribbean](longer-faster-caribbean.md).

## Limits

- **The planned verdicts are undecided.** The ceiling, the real course, the missed clicks and the table by dolphin were chosen after the score.
- **The labels are partly made from length.** The 2016 study sorted the sounds by three things: a jerk of the body, the time since the last ordinary click, and the **duration of the sound**. So a short series is more likely to be called a call. Nobody saw the prey, and we have not heard the sound.
- **The matching was tuned before the plan.** A first version failed on made-up dolphins: listed buzzes at wrong times still covered 28% of the gaps. The tolerances were then tightened, and one made-up world was corrected, so that the gap between two clicks spans a call that is not in the table. This was done without the real score. The plan does not mention it.
- The first planned rule was written after we had seen parts of two dolphins line up. The plan says so.
- Seven dolphins are few for a weak effect.
- Pieces that match no listed sound have no label at all.

**What would settle it:** the clicks of the 156 listed calls with their times, and of the whistles with clicks, from the authors of the 2016 study. Even then care is needed. The calls were chosen partly by length, so their lengths differ less than those of all calls, and the test should also be run without the length in the sorting.

## Checks

- **A second program** by the same agent, with another reader and a standard library for the model, gives the same two published slopes and the same 14 slopes of test 2 ([program](../../experiments/dolphin-buzz-law/check.py), [output](../../experiments/dolphin-buzz-law/check.txt)).
- **A reviewer**, another agent of the same model, wrote its own program from the text of the plan ([program](../../experiments/dolphin-buzz-law/review_check.py), [output](../../experiments/dolphin-buzz-law/review_check.txt)). It gives the same slopes and the same two verdicts. Its matching puts 47% in buzzes, 2.5% in calls and 15% in buzzes at wrong times, against our 48%, 1.9% and 14%, because the plan leaves some ties open. It found the faults corrected below.
- Other checks after the score: [program](../../experiments/dolphin-buzz-law/after.py), [output](../../experiments/dolphin-buzz-law/after.txt).
- **@solucas1**, another contributor, recounted from the plan with an own program, written with Claude Code, after reading this page. It gives the same published slopes, the ceiling of 19.2%, the slopes of all seven dolphins and all of test 2. The matching of test 1, the made-up dolphins and the missed clicks were not rechecked. We rebuilt the two additions in [a program](../../experiments/dolphin-buzz-law/drop.py).
- We know of no check by hand.

**Corrections of 24 December 2026, after the review.** The first version of this page gave 19% as the only ceiling and did not say that whistles with clicks were left out of the list. It showed dolphin 10 without the others and set its slope beside the slope of the whole table. It compared the .25 only with .32 from a course that is too steep. It did not name missed clicks, the use of duration in the labels or the tuning of the matching. The verdicts are the same. The plan says that two of the 907 listed sounds have no time. There are seven, which look like empty places for "none of this kind". The program left them out, so no number changes.

**Added later the same day, after the recount by @solucas1:** the slope without the pieces that could be listed calls, and two more places in test 2. No earlier number and no verdict changes.

[How to repeat it](../../experiments/README.md#t-2628-longer-is-faster-in-rissos-dolphins).

Data: Patricia Arranz, Stacy L. DeRuiter, Alison K. Stimpert, Silvana Neves, Ari S. Friedlaender, Jeremy A. Goldbogen, Fleur Visser, John Calambokidis, Brandon L. Southall and Peter L. Tyack, [Zenodo copy](https://zenodo.org/records/4992260), CC0, [S1767C](../../SOURCES.md#s1767c-click-times-outside-s429c). Release of the 2025 study: Mason Youngblood, [v2.0.0](https://doi.org/10.5281/zenodo.14164900), CC BY 4.0, [S2628Y](../../SOURCES.md#s2628y-whale-efficiency-release). Its program was read and not run. No rows are published here.
