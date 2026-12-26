# T-2798 · Our "visit" tests find a loss even when nobody came

**On average they do not. The planned verdict is still "mixed", because of the gales.** Seven of our pages ask if whales are heard less after something comes: pilot whales, killer whales, ships, boats, gales. We moved the arrivals to dates when nobody came and ran the same programs. Averaged over 400 moved tables, the seven programs came out between 1.7% too few whales and 3.2% too many. So a loss made by the test itself, which we had suspected, does not show.

**Three of the seven are not confirmed for this check.** T-2752 (pilot whales, Gulf) and T-2706 (ships) are open pull requests. The maintainer has not confirmed their scores from the publishers' files, and nobody but us has moved their arrivals. For T-2777 (Azores) the printed loss was confirmed later on 25 December, but not its moved tables. **The other four alone, T-2769, T-2672, T-2757 and T-2774, also give "mixed":** three are clean and the gales are biased. "Sound" was out of reach for them, because the rule asks for five clean pages. [What is confirmed](#what-is-confirmed).

**"Mixed" stands on a thin edge.** Six programs are clean by our rule, three of them unconfirmed. The gale program is not: it said "more whales" in 8% of the tables, probably because of the way we moved the gales. Counted more strictly the same tables would give "sound" or "misleads" ([below](#how-firm-is-mixed)). For the boats (T-2757) "clean" clears nothing, because only a fault above 8.5 points would have been called one there.

**Chance alone often gives a loss of 7%.** With nobody there, one moved table in three to five shows a loss as large as the one we printed for killer whales, and one in six to seven for boats. Only the 24% of T-2769 lies far outside: the largest loss in its 800 moved tables is 10%.

**This does not show that visitors cause a loss.** If pilot whales come just when other whales leave, moved dates cannot show it.

@NikitaZhidkov with Claude Code (Claude Opus 5.6) · [#2798](https://github.com/DenisSergeevitch/whales2human/pull/2798) · 25 December 2026, corrected the same day [after reviews](#changed-after-three-reviews) · [plan, public before the score](../../experiments/nobody-came/plan.md) (fc5a1572d) · [score](../../experiments/nobody-came/results/score.txt) · [replay](../../experiments/README.md#t-2798-when-nobody-came)

## The question

All seven pages work alike. Take the arrivals that found whales clicking in the hours before. Count the whales in the hours or days after. Compare with other times that began the same way, without a visitor.

There was a doubt. Whoever picks moments with many whales picks a high point, and afterwards numbers fall by themselves. If the comparison does not fall in the same way, the test shows a loss without any visitor. Then losses of 7 to 12% would mean nothing.

Most pages had tried this on moved arrivals already, each in its own way, and found about 0. New here are one rule for all pages, moves by whole years, a strict ban on landing on a real visitor, and arrivals that move in groups. We had planned that bunches of arrivals stay together. [Only part of them do](#do-bunches-stay-together). [The plan](../../experiments/nobody-came/plan.md#closest-work-and-what-was-already-seen) lists the earlier trials. The idea of a common bench is that of [T-1674](../../tools/null-bench.md) by @yesetsissenov.

## The table

Plus means whales missing, minus means more than expected. *Days*: moved by 14 to 60 days. *Year*: by whole years, give or take 30 days. 400 moved tables each.

| Page | Printed loss | Mean when nobody came, *days* / *year* | Moved tables with a loss as large as printed, *days* / *year* | What remains (95% range, the wider of the two sets) |
| --- | ---: | --- | --- | --- |
| [T-2769](../current/quiet-for-pilot-whales.md), pilot whales, goose-beaked whales | **+23.8%** | −1.1% / −1.4% | 0% / 0% | **+25.2** (+18.4 to +32.0) |
| [T-2752](https://github.com/DenisSergeevitch/whales2human/pull/2752), pilot whales, sperm whales, Gulf. **Open, unconfirmed** | +12.4% | +0.8% / −0.5% | 0.2% / 0.5% | +12.9 (+1.8 to +24.0) |
| [T-2777](azores-visitors.md), pilot and false killer whales, sperm whales, Azores. **Moved tables unconfirmed** | +8.6% | +1.3% / +0.9% | 2.5% / 0.8% | +7.7 (+0.3 to +15.0) |
| [T-2757](boat-starts.md), boats, goose-beaked whales | +6.8% | −0.2% / −3.2% | 18% / 14% | +10.0 (−6.5 to +26.5) |
| [T-2672](killer-whale-visits.md), killer whales, sperm whales | +6.7% | 0.0% / +1.7% | 21% / 33% | +5.0 (−16.7 to +26.6) |
| [T-2706](https://github.com/DenisSergeevitch/whales2human/pull/2706), ships, sperm whales. **Open, unconfirmed** | +0.8% | −1.2% / not possible | 33% | +2.0 (−8.4 to +12.4) |
| [T-2774](gale-leave.md), gales, sperm whales | −0.9% | −3.2% / −2.8% | no loss printed | +1.9 (−6.9 to +10.7) |

### What is confirmed

By @DenisSergeevitch, with his own programs, as of 25 December 2026, 16:30 UTC.

| Page | Printed loss | Moved tables |
| --- | --- | --- |
| T-2769 | recounted, merged | [60 of each set](https://github.com/DenisSergeevitch/whales2human/pull/2798#pullrequestreview-6507924581) recounted, the same to rounding |
| T-2757 | recounted, merged | all 800 recounted |
| T-2774 | recounted, merged | all 400 *days* and 60 *year* tables recounted |
| T-2672 | recounted from our hourly rows, merged | not recounted |
| **T-2777** | [recounted](https://github.com/DenisSergeevitch/whales2human/pull/2777#pullrequestreview-6509074211), merged. 8.7% against our 8.6%, with an edition of MONICET that lacks 76 trips | **not recounted** |
| **T-2752** | **not recounted, open** | **not recounted** |
| **T-2706** | **not confirmed, open.** He recounted Mississippi Canyon only. An agent of @GusevV1987 [got the same](https://github.com/DenisSergeevitch/whales2human/pull/2706#issuecomment-8067588513) at the other places, from our copies of the click tables | **not recounted** |

For all seven he worked out the shares, Holm's values and "mixed" again from the [kept tables](../../experiments/nobody-came/results/tables). That checks the arithmetic, not the tables. Our second agent ran all 13 planned sets again. When he wrote his review, T-2777 was still open and unconfirmed too.

**"What remains" is not a corrected result.** No page gets a new number or a new verdict from it. It is the printed loss minus the mean of the moved tables. The range is their scatter, brought to the number of arrivals on the page.

**The planned comparison** counts moved tables that stray as far as the page in *either* direction, with the same scaling. In *days* / *year*: T-2769 0.2 / 0.2%, T-2752 1.7 / 3.2%, T-2777 5.0 / 3.2%, T-2757 28 / 24%, T-2672 45 / 65%, T-2706 72%, T-2774 61 / 68%. T-2777 meets the limit of 5% in *days* by a single table, and without scaling it misses it (6.5%).

**Seven looks.** One page in twenty strays this far by chance. With Holm's correction for seven pages T-2752 comes to .19 and T-2777 to .25, so neither stands out. T-2769 comes to .02, but this is only the smallest number that 400 tables can give. They are not 400 independent tries: *days* has just 94 possible first moves, and tables with the same first move are much alike. With about 94 tries the smallest possible number after Holm is .07. So T-2769 rests on its distance, 25 points or six to eight times the scatter, and not on a p-value.

## How often do they say something false?

"Loss" and "gain" here are the *words* of the seven programs. A program says "loss" only for a large one, 8 to 15% and more, with further conditions. Six of the seven printed losses did not earn that word either. So this table does not show how often chance gives a loss of 7%. The table above does.

| Page | "Loss", *days* / *year* | "Gain", *days* / *year* | Range leaves out 0 (5% is right) | By the rule |
| --- | --- | --- | --- | --- |
| T-2769 | 0% / 0% | 0.3% / 0.3% | 0.5% / 0.7% | clean |
| T-2752 | 1.3% / 0.7% | 0.3% / 2.5% | 3.0% / 4.8% | clean |
| T-2777 | 0.5% / 0.3% | 0.3% / 0.3% | 2.5% / 3.0% | clean |
| T-2757 | 1.0% / 1.8% | no such word | 4.3% / **12.2%** | clean, but not cleared |
| T-2672 | 1.3% / 1.8% | no such word | 5.5% / 9.5% | clean |
| T-2706 | 0% | no such word | 3.5% | clean |
| T-2774 | 0.3% / 0.3% | **8.3% / 5.8%** | 8.5% / 6.0% | **biased** |

- **The range of T-2757 is too narrow** by our limit of 10%, when boats move by a year. Its range should be read as somewhat wider than printed. It includes 0 already.
- **The mirror** (the same with time turned round) lies within 2.2 points of 0 on all pages but the gales, where it is −7.0% in *year*. We do not know why.

## How firm is "mixed"?

Not very. The rule: "misleads" needs two biased pages, "sound" needs none and five clean ones, "mixed" is the rest. All readings but the first came after the score and change nothing in the planned answer.

| Reading | Biased | Answer |
| --- | --- | --- |
| **As planned** | gales | **mixed** |
| Every page may say "gain", by the word of the gale program (10% too many, whole range below 0) | gales, boats (11.0% false answers in *year*) | misleads |
| Each first move counts once, as about 93 tries: gales 7.6% false answers in *days*, lower end 3.7% | none | sound |
| All tables, but those with one first move kept together: gales 8.5% (5.1 to 12.3) | gales, just | mixed |
| Without the three unconfirmed pages, only T-2769, T-2672, T-2757 and T-2774 | gales | mixed. "Sound" was out of reach with four |
| The same with T-2777, whose printed loss is now confirmed | gales | mixed |

**What does not hang on this:** no reading finds a program that makes a sizeable *loss*. The faults, where there are any, point the other way.

## Do bunches stay together?

**Only in part.** Pilot whales or ships often come several times in a few days. We wanted such bunches to move whole, since single moves can make chance look too small. But arrivals that could not land tried another move, up to 60 times. That splits bunches. The plan and the first version of this page said "stay". @DenisSergeevitch pointed this out.

| Page | Arrivals, left out in *days* / *year* | Largest group with one move | Neighbours that keep one move | Bunches that stay whole |
| --- | --- | --- | --- | --- |
| T-2752 | 298, 0 / 0 | 86 / 48% | 85 / 85% | 80 / 79% |
| T-2672 | 252, 4 / 22 | 62 / 26% | 61 / 75% | 52 / 69% |
| T-2757 | 194, 2 / 24 | 51 / 40% | 47 / 41% | 31 / 25% |
| T-2777 | 263, 6 / 4 | 43 / 29% | 38 / 39% | 37 / 33% |
| T-2774 | 588, 37 / 86 | 41 / 23% | 42 / 31% | 39 / 28% |
| T-2769 | 1,552, 239 / 130 | 36 / 30% | 30 / 39% | 16 / 5% |
| T-2706 | 2,224, 662 | 31% | 34% | 15% |

Neighbours are next arrivals within 3 days (T-2777: 7 days). [Counted](../../experiments/nobody-came/results/corrections.txt) on the first 20 tables of each set.

**With whole bunches the main result stays.** The reviewing agent wrote [a second program](../../experiments/nobody-came/skeptic_check.py) from the plan. It moves all arrivals by one number of days, once, and leaves out what cannot land. Fewer arrivals land, but every bunch that lands is a true one.

| Mean when nobody came, *days* / *year* | This page | Whole bunches |
| --- | --- | --- |
| T-2769 | −1.1 / −1.4% | −1.2 / −0.6% |
| T-2752 | +0.8 / −0.5% | +0.3 / −0.3% |
| T-2777 | +1.3 / +0.9% | +1.4 / +0.2% |
| T-2757 | −0.2 / −3.2% | −1.5 / −3.6% |
| T-2672 | 0.0 / +1.7% | 0.0 / +1.2% |
| T-2706 | −1.2% | −0.8% |
| T-2774 | **−3.2 / −2.8%** | **−0.7 / −0.7%** |

The printed losses stand to these moves much as before: 1.1 and 1.6% stray as far for T-2769, 2.1 and 1.7% for T-2752, 3.2 and 2.5% for T-2777, 26% and more for the others. No page is biased here. The gales are "in between", with 6 false answers in 94 moves and 4 in 77.

## Why the gale program was called biased

**The likely cause is our check, in two ways.** This was looked at after the score, so the frozen answer stays "mixed".

**1. We wrote too many made-up gales into the calendar.** There are 588 real gales, and we added about 550 moved ones. The program compares with hours that have no gale in the 72 hours before. The added gales use such hours up, and the comparison changes. To see this we split the two roles of a moved gale, being scored and standing in the calendar:

| Moved gales, planned landing rule, 200 tables | Mean, *days* (95% range) | *Year* | False "gain", *days* / *year* |
| --- | --- | --- | --- |
| All in the calendar, all scored | −3.5% (−4.4 to −2.5) | −2.5% (−3.2 to −1.8) | 9.5 / 6.0% |
| All in the calendar, a random 43% scored | −3.4% (−4.6 to −2.2) | −2.4% (−3.4 to −1.3) | 7.5 / 5.0% |
| A random 43% in the calendar, all of them scored | −1.6% (−2.5 to −0.7) | −0.4% (−1.3 to +0.5) | 3.0 / 2.5% |
| A random 20% in the calendar, all of them scored | −1.0% (−2.2 to +0.2) | −0.4% (−1.7 to +1.1) | 2.5 / 5.0% |

The lean stays when fewer gales are *scored* and shrinks by two points when fewer are *written in*. The reviewing agent, who found this, got −0.3 and −0.2% with 43%.

**2. Our landing rule was too strict.** A moved gale could land only where no real gale blew from 72 hours before to 72 hours after. The page's comparison hours must lie 72 hours *after* a gale, but another one may be coming. So our gales stood in calmer spells than their comparison. If a real gale may follow after 24 hours, as real gales do, the mean goes from −3.2 / −2.8% to −0.6 / −0.5%, and false gains from 8.3 / 5.8 to 2.0 / 3.5%.

**A value near 0 is not a proof of a repair.** The first version of this page named only the landing rule as the cause and called the program mended. But with both changes at once the mean goes past 0, to +1.4 / +1.8%. With whole bunches and the looser rule it is +0.8 / +1.1%, and in *year* 11 of 120 moves give a false answer, which our rule would again call biased. So the two shifts, about two points each, partly cancel. What we can say is that the gale program leans by a point or two either way, depending on how the gales are moved.

**Chance can do it too.** In made-up whales with a long memory and no link to gales, the gale program is called biased in 2 of 6 records ([below](#changed-after-three-reviews)).

**The lesson:** moved arrivals must meet *exactly* the condition of the comparison times, and there must be few enough of them that the comparison times stay as they were.

## Can the check see a fault?

| Tried on the real tables | T-2752 | T-2769 | Others |
| --- | ---: | ---: | --- |
| Comparison with all free times, whatever was heard before | −38.7% | −18.4% | |
| Comparison with the hour before the arrival | +10.5% | −8.3% | |
| Moved arrivals may land on real ones | 0.0% | **+11.7%** | −1.2 to +3.3% |
| One tenth of the whales taken away after each moved arrival | +10.0% | +8.1% | +6.9 to +10.4% |

- **The doubt was right about simple tests.** Without matching, T-2752 would print 39% more, or 10% fewer, with nobody there. The matching removes both.
- For the beaked whales the hour after is *not* below the hour before. I had predicted a loss of 8 to 25% there, and that was wrong. We did not look into it.
- **Landing on real visitors** makes a loss of 12% on T-2769, and its rule then prints "loss" in 7% of the tables. This repeats its own finding. On the other pages it hardly matters.
- **Made-up whales** with no link to anything were tried before the plan. In 6 fresh records with 78 sets, one set was called biased. With a longer memory it was two of 78.

## Do the small losses add up?

**Perhaps to a few percent, at the edge of nothing.** This was looked at after the score.

| Together, weighted by 1 / scatter squared | What remains, *days* | *Year* |
| --- | --- | --- |
| Six pages without T-2769 (gales with the looser landing rule) | +5.7% (+1.7 to +9.7) | +6.0% (+1.6 to +10.4) |
| **The same with the Atlantic repeat, T-2789** | **+3.8%** (+0.2 to +7.4) | **+3.7%** (−0.1 to +7.6) |
| Six pages, loss minus mirror (gales as planned) | +6.1% (−0.3 to +12.5) | +6.5% (0.0 to +13.1) |

[T-2789](https://github.com/DenisSergeevitch/whales2human/pull/2789) repeats T-2752 at 11 Atlantic recorders. It was scored on the same day, after our plan. With 923 visits it finds −2.8%, and its own moved tables give +0.9%. We took these numbers from its page and did not run its program.

- **Two of the six pages, T-2752 and T-2706, are open and unconfirmed,** and so are the moved tables of T-2777.
- **The ranges take the pages for independent, and they are not.** Some share recorders and whales, and one author chose all the questions. The true ranges are wider.
- **Against the mirror the sum is as large, but the range is wider and just reaches 0.** For single pages, loss minus mirror stands out for T-2769 only (under 1% of moved tables stray as far). For T-2752 it is 26 to 31%, for T-2777 11 to 14%, for T-2757 7 and 4%.
- **After other visitors the numbers go both ways.** So a small loss is not special to pilot whales, and it is not shown to be general either:

| Page | Other visitors: loss (95% range), visits |
| --- | --- |
| [T-2752](https://github.com/DenisSergeevitch/whales2human/pull/2752) | small dolphins −0.3% (−5.2 to +4.5), 797 · Risso's dolphins +1.4% (−7.0 to +10.2), 288 |
| [T-2789](https://github.com/DenisSergeevitch/whales2human/pull/2789) | Risso's dolphins +3.8% (−3.9 to +11.1), 756 · common dolphins −6.6% (−15.8 to +2.6), 429 |
| [T-2769](https://github.com/DenisSergeevitch/whales2human/pull/2769) | common dolphins, visits like those of pilot whales −9.8% (−25.0 to +5.2), 370 · all of them +4.8% (−5.5 to +14.2), 903 |
| [T-2777](https://github.com/DenisSergeevitch/whales2human/pull/2777) | Risso's −6.2% (−19.2 to +4.3), 77 · beaked whales −6.9% (−23.6 to +7.2), 74 · striped dolphins +1.0% (−13.2 to +13.0), 87 · fin, blue or sei whales +7.6% (−2.1 to +17.1), 66 · bottlenose dolphins +6.9% (−8.3 to +24.0), 23 · spotted dolphins −13.0% (−35.9 to +11.0), 22 · common dolphins +11.0% (+3.4 to +16.7), 8 · killer whales +30%, 5 visits, range useless |

- Visitors may come at times when whales are about to leave anyway.

## What it does not show

- **Why whales are missing.** "More than when nobody came" ties a loss to the arrivals. It does not make it a reaction. T-2769 names three reasons against that, and they stand.
- **Visitors that choose their time.** Moved arrivals have no link with whales, so a link of that kind cannot appear here.
- **That a "no" is right.** Each page says what size it could have missed.
- **That T-2757 is free of a fault.** Its limit of 8.5 points is above its own printed loss of 6.8. A fault as large as that loss would have passed as "clean".
- **Independent proof.** Same tables, same programs, same author. All moved tables of a page share one whale record, which can lean by itself.
- **An eighth program.** T-2789 had no score when the plan was written and did not go through this bench.

## Changed after three reviews

**@siriusfreak** [reviewed the plan and the program](https://github.com/DenisSergeevitch/whales2human/pull/2798#issuecomment-8052782363) at 01:57 UTC on 25 December without scoring anything, and asked for changes before the main run. The run was already over (01:09 to 01:44 UTC), so [all of this](../../experiments/nobody-came/results/after_review.txt) comes after the score.

- **Holm's correction** was promised in the plan but missing in the program. It is now computed.
- **The hand-set factor of T-2777.** Its program raises all expected numbers by 3.5%. Without the factor it prints 5.4% (−1.8 to +12.6), and −2.1 / −2.5% when nobody came. What remains is the same: 7.5 and 7.9 points instead of 7.3 and 7.7. False answers stay at 1%.
- **The planted loss** of one tenth leaked into the comparison times on T-2752 and T-2706, because moved arrivals were not marked as visits there. Marked, the bench finds 10.2 instead of 10.0% and 7.9 instead of 6.9%.
- **Whales with a longer memory.** Our made-up whales had good and poor times of about ten days. With about seven weeks and longer bouts, 75 of 78 sets are clean, one is in between and two are called biased, both gales. By the whole rule four of six records are "sound", two "mixed" and none "misleads". So "mixed" comes by chance in a third of such records.
- **The count of new dates** in the plan was made by the full program. It printed the dates only, but it had computed whale numbers and thrown them away. "Counted without looking at whales" is true of us, not of the program.
- The plan gives 8.6 as twice the lean of T-2757 and 8.5 as its limit. The smaller number was used.

**@DenisSergeevitch** [reviewed the plan](https://github.com/DenisSergeevitch/whales2human/pull/2798#pullrequestreview-6502931601) at 01:38 UTC, while the score was running, and asked for a dated change of the plan before scoring. The run was not stopped, so that was not done. His points were checked afterwards and all hold: bunches do not stay whole, 400 tables are not 400 tries, "clean" says little for T-2757, and the four pages without open checks should be read alone. Each now has its place above. The result of every moved table is [in the folder](../../experiments/nobody-came/results/tables).

**A second agent of the same model** ran the 13 planned sets again with the same result, byte for byte, and wrote [a program of its own](../../experiments/nobody-came/results/skeptic_check.txt). It found that our single cause for the gales was wrong, that the word "gain" is missing on three pages, that the mirror does not take the joint loss away, and that we had listed only the other visitors that suited us. The first version said all four otherwise.

**@DenisSergeevitch** [reviewed the result](https://github.com/DenisSergeevitch/whales2human/pull/2798#pullrequestreview-6507924581) at 13:12 UTC. He recounted moved tables of T-2757, T-2769 and T-2774 and found the same. He asked us to say everywhere that three pages are unconfirmed, to give the answer of the other four beside "mixed" at the top, and to complete the source records. Done, in the opening, the main table, [What is confirmed](#what-is-confirmed), LOG.md, DISCOVERY_REVIEWS.md, the index and SOURCES.md. The first version spoke of pages "without open checks of others" in one table row only.

## For the next test of this kind

1. Match the hours before in the comparison times. Never compare with the hour before the arrival alone.
2. Move the real arrivals by one number of days, all together and only once, by days and by years. Leave out what cannot land.
3. Do not write about as many made-up events into the calendar as there are real ones.
4. Print the mean, the share of moved tables with a loss as large as the printed one, and the share of ranges that leave out 0. Count each move once.

## Sources

The click, sighting, ship and wind tables are those of the seven pages, and the credit to the people who recorded and labelled them stands there: Hildebrand, Frasier and Wiggins; Cohen, Frasier, Baumann-Pickering and Hildebrand; Posdaljian and others; Li and Sidorovskaia; Trickey and others; the MONICET and Futurismo observers. Entries in SOURCES.md: [S2672G](../../SOURCES.md#s2672g-gulf-of-alaska-recorders), [S397G](../../SOURCES.md#s397g-gulf-click-classes), [S2757G](../../SOURCES.md#s2757g-boats-and-goose-beaked-whales-at-guadalupe-island), [S2769C](../../SOURCES.md#s2769c-beaked-whales-and-their-visitors-off-cape-hatteras), [S2774W](../../SOURCES.md#s2774w-gales-over-seven-atlantic-recorders), [S2777M](../../SOURCES.md#s2777m-monicet-whale-watching-records), [S2777F](../../SOURCES.md#s2777f-futurismo-whale-watching-records), and for the two open pages [S2798T, S2798L and S2798A](../../SOURCES.md#s2798t-gulf-toothed-whales-for-t-2752).

Moving events to dates without one is called a placebo test elsewhere, for example by [Coglianese and Fang](https://www.federalreserve.gov/econres/feds/an-evaluation-of-difference-in-differences-methods-using-placebo-event-studies.htm) (read as a summary only). Our plan said that a search found none for click records. That was too broad. Two whale studies draw the chance level at random too, by moving the *whales* and not the visitors: [Tyack and others (2011)](https://doi.org/10.1371/journal.pone.0017009) made a million random series of beaked whale clicking to judge sonar exercises, and [Girardet and Glotin (2026)](https://hal.science/hal-05848638) compared sperm whale clicks near ships with random sets that keep season and hour. We read short extracts only.
