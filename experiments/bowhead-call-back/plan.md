# Plan: when one bowhead calls, do others 5 to 15 km away call back?

Written on 25 December 2026, before the timing of calls at sites 3, 4 and 5 was looked at. Owner: @NikitaZhidkov, with Claude (Opus 5.6) through Claude Code. New track. The choice of sites was made public earlier, in [first-note.md](first-note.md) (`00bb21cf4`).

## Question

On the autumn migration past Alaska, **does a bowhead 5 to 15 km from a caller call more, or less, in the 10 to 30 seconds after the call has reached it than calls near each other in time and place give anyway?**

A bowhead calls about once an hour ([published middle value](https://doi.org/10.1121/10.0005043) 1.3 calls a whale an hour, middle half of the estimates 0.5 to 5.4). So two calls half a minute apart are often two whales. We never know that for sperm whales at a distance. And there are twelve times as many placed calls here as in the largest table we used for such a question.

**Closest results.** [T-2687](https://github.com/DenisSergeevitch/whales2human/pull/2687) (minke whales, undecided), [T-2751](https://github.com/DenisSergeevitch/whales2human/pull/2751) (Bryde's whales: 4 calls where 61 were due, but perhaps lost by the finder), [T-2761](https://github.com/DenisSergeevitch/whales2human/pull/2761) (right whales, recorders without places). The study of placed right whale calls that runs beside this one uses the same distances, window and "usual", so the species can be laid side by side. No recording is shared with any page here.

**In print.** These calls were compared with air guns ([2015](https://doi.org/10.1371/journal.pone.0125720)), drilling sounds ([2017](https://doi.org/10.1371/journal.pone.0188459)) and noise ([2020](https://doi.org/10.1121/10.0000935)). A [2007 paper](https://pubs.aina.ucalgary.ca/arctic/Arctic60-3-255.pdf) on earlier years says calls "were clumped in space and time" and that some whales repeat one call for minutes. We found no test whether one whale's call changes another's.

## Data

Thode, Kim, Blackwell and Macrander (2024), *Passive acoustic localizations of bowhead whales off the Beaufort Sea, Fall Season, 2007-2014*, https://doi.org/10.24431/rw1k8gc. One table a site: time, easting, northing. [Checksums](inputs.sha256). **No licence is stated**, and the owners ask nothing of users: we link, cite and publish counts only. Places of the recorders: S1 Tables of the 2015 paper (2008 to 2011; for site 4 its recorders A to G) and of the 2017 paper (site 4 from 2012). Nobody here has listened to the sound.

The program behind the tables ([Thode et al. 2012](https://doi.org/10.1121/1.3699247)) finds sounds at each of seven recorders 7 km apart, joins those that look alike within 7 s, and crosses their bearings. By its authors it misses 30 to 40% of the calls people mark, and 20 to 40% of its calls are not in the people's lists.

## Two things the table does that decide the design

**1. Its time is not the time of the call.** The description says "time at which call is generated". Calls that two neighbouring sites placed both show otherwise: the difference of the two times follows the difference in travel (slope 0.86 for sites 3 and 4, 1.02 for 4 and 5; 0 was expected). So the table shows the time **at the recorders**. We take off the travel from the placed call to the middle of the seven recorders. Two sites then agree to 3 to 7 s, which holds the errors of both ([clock.txt](clock.txt)). This uses calls shared by two sites only.

**2. Calls closer than 6 s cannot be trusted.** At site 2, calls 15 to 40 km apart are a quarter too rare when they come 1 to 5 s apart: the finder loses them. From 10 s on nothing is lost (0.98 to 1.04 of the usual). And within 9 km the excess of close calls falls by half at **6 s by the recorders' clock**, at every distance at once, with no step when the sound reaches the whale. That fits one call joined up twice within the 7 s of the program. **So the first 10 s after arrival cannot answer the question, whatever they show.**

## Rivals

| Explanation | 5 to 15 km, 10 to 30 s after arrival | What tells it apart |
| --- | --- | --- |
| **The other whale calls back** | more than the shape below gives | |
| **It holds back** | less than the shape gives | |
| One whale placed twice, or a bout shared by a group | more, but fading steadily from 0 s on, in the shape seen at 0 to 5 km | the size of the excess *before the sound arrives* fixes how much is due later |
| The finder loses calls that overlap | fewer, only under 10 s | calls 15 to 40 km apart lose as many |
| Busy hours, waves of whales, noise, ice | more, at all delays alike | "usual" comes from the same couples of places 2 to 5 minutes apart |
| Air guns every 10 to 20 s taken for calls | more at that beat | days with a steady beat are left out |

## Measure

1. **Calls used:** within 20 km of the middle of the seven recorders. Sites 3 and 4 lie 42 km apart, so no place belongs to two sites.
2. **Time at the whale** = table time − distance to that middle / 1.44 km/s.
3. **Couple:** two calls of one site and one UTC day, 5 to under 15 km apart, at least 1 s apart in the table. The earlier one is heard. **Arrival** = its time + distance / 1.44 km/s.
4. **Usual:** couples 120 to under 300 s apart, per second.
5. **What the finder keeps:** couples 15 to 40 km apart, by seconds between the two table times, over their rate at 120 to 300 s. Steps of 1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 60, 90, 120 s.
6. **Due** = usual × what the finder keeps, for the same distances (steps of 1 km) and travel to the recorders.
7. **Same shape (P).** The excess of couples under 5 km apart, by the same steps, times one share. The share is set so that P meets the couples counted *while the sound is still on its way*. That is what a call placed twice or a shared bout gives.
8. **X = seen / due − P** for 10 to under 30 s after arrival. X = 0.10 means a tenth of the usual number more, on top of that shape.
9. **Weights.** A day at a site counts fully up to 200 couples due in 20 s. Busier days are scaled down to 200, so no day brings over 1%.
10. **Beat.** For each hour with 20 calls or more: the strongest rhythm of 5 to 42 s, over the middle strength in that band. Above 12 the hour has a beat. A day with two such hours at a site is left out.
11. **Unit:** the date over all sites. Whole weeks are drawn 2,000 times for the 95% range.

## Rule

- **Call back:** X at least 0.08, its range above 0.05, at least 0.05 at two of the three sites, and at least 0.05 without any one year and without any one site.
- **Hold back:** the mirror of this (−0.08, −0.05), and in addition seen / due below 1: fewer calls than usual, not only fewer than the shape.
- **No change:** the whole range of X lies between −0.05 and 0.05. In words: no change of 15% or more. Smaller ones stay possible.
- **Undecided:** anything else.

**Why these limits.** With so many calls a change of 2% would be "significant". But made-up seas without any link give X between −0.12 and 0.05, because the shape is only nearly right. A smaller limit would test our model of the sea and not the whales. So size decides here, not a p value.

**Second row, which does not decide.** "Quick answer": seen / due in the 4 s after arrival at the whale less that in the 4 s before. A step of 0.15 or more with its range above 0.10 would call for a look at the sound. No step does not rule out quick answers, because our clock is off by some seconds.

## Counts, blind to the answer

| | Site 3 | Site 4 | Site 5 | Site 2 (chosen on) |
| --- | ---: | ---: | ---: | ---: |
| Placed calls | 610,223 | 1,095,816 | 636,774 | 424,118 |
| ... within 20 km: **used** | 358,777 | 637,715 | 421,648 | 308,479 |
| Days with calls | 349 | 350 | 353 | 313 |
| Days left out for a beat (calls) | 1 (4,123) | 9 (30,693) | 7 (26,416) | 2 (6,898) |
| Couples 5 to 15 km due in 20 s | 145,133 | 438,091 | 155,137 | 160,842 |
| ... after the scaling of busy days | 28,417 | 33,835 | 33,100 | 25,483 |
| Share of the heaviest day | 0.7% | 0.6% | 0.6% | 0.8% |

Together 1,418,140 calls on 376 dates in 59 weeks of 2008 to 2014.

## What was seen before this plan

At **site 2 everything**, and the rule grew out of it: the correction for the finder, the 5 km shape, the scaling of busy days and the warning about the first 10 s. Its result under the rule is X = 0.023 (−0.004 to 0.049), "no change" ([tuning.txt](tuning.txt)). Taken over unchanged from earlier studies: 5 to 15 km, 10 to 30 s, 120 to 300 s. At sites 3 to 5: the counts above, places, and calls shared by two sites.

## Can the rule tell?

**Effects added to the real calls of site 2** ([output](planted-site2.txt)):

| Added at site 2 | X | Verdict |
| --- | ---: | --- |
| nothing | 0.023 | on the border: no change with 2,000 draws (upper end 0.049), undecided with 300 (0.052) |
| 10% more calls 10 to 30 s after arrival | 0.129 | call back |
| 15% more | 0.175 | call back |
| 30% more in the first 6 s only | 0.026, step at arrival 0.33 | undecided; the second row sees it |
| a fifth of the calls in the window put off | −0.182 | hold back |

**Made-up seas** ([output](made-up.txt)): three sites, 343 dates each, waves by date and hour, wandering centres of calling, whales alone and in groups, runs of repeated calls, wrong places, calls joined up twice, a finder that loses close calls. They were set so that their curves look like site 2. From each kind we made four sets of seven autumns and drew 60 seas of 49 weeks from them, so the 60 are not fully independent.

| Made-up sea | X | Verdict, 60 seas |
| --- | ---: | --- |
| **No link** | −0.032 | no change 55, undecided 5 |
| ... places twice as bad | 0.001 | no change 60 |
| ... wide short bouts | −0.015 | no change 60 |
| ... shared waves of a minute or two over the whole site | −0.018 | no change 60 |
| ... finder loses 60% up to 10 s | −0.039 | undecided 41, no change 19 |
| ... deaf spells of ten minutes, a quarter of the time | −0.022 | no change 59, undecided 1 |
| ... air guns 8 hours on a third of days, a quarter of shots taken for calls | −0.012 | no change 60 |
| ... whales that repeat a call every 20 s | −0.114 | undecided 60 |
| ... 5% of calls placed twice, far apart | −0.116 | undecided 60 |
| ... quick runs of one whale and wide short groups | 0.052 | undecided 60 |
| **Answers: 10% more calls** | 0.038 | undecided 28, **no change 32** |
| 15% more | 0.064 | undecided 60 |
| **20% more** | 0.087 | call back 54, undecided 6 |
| 30% more | 0.124 | call back 60 |
| 30% more in the first 6 s only | −0.026 | no change 59, undecided 1 |
| **A fifth of the calls put off** | −0.122 | hold back 57, undecided 3 |
| A third put off | −0.179 | hold back 60 |

- **False alarm:** no "call back" and no "hold back" in 600 seas without a link.
- **What it finds:** 20% more calls in nine seas of ten; a fifth of calls put off in 57 of 60. Wrong places thin an answer out, so 10% can pass for "no change". In the real table of site 2, 10% was found.
- **The beat test is weak.** It left out about 1% of days. Made-up shots taken for calls did not disturb the count, but the test does not promise to find such days.

**The rule was changed twice on made-up seas, before any test site was scored.** First it asked for 0.10 and called "within 0.10" no change: that passed over answers of 10% in all of 60 seas. Then "hold back" did not ask for fewer calls than usual: whales that repeat a call every 20 s, and calls placed twice, then gave a false "hold back" in 119 of 120 seas.

## Planned rows that do not decide

All windows; each site; each year; 5 to 10 and 10 to 15 km; quiet, middling and busy days, also as extra calls per 100 calls; the recorders' clock against the whales' clock in the first 10 s; calls after a call that *opens* a spell (no call within 5 km in the 5 minutes before) against the mirror in time, calls before one that *closes* a spell; the plain measure of the right whale study; the whole test with travel to the nearest recorder in place of the middle.

## What it cannot show

- **Who called.** There are places, no names. "Another whale" means a second place 5 to 15 km away.
- Answers in the first 10 s, answers to whales under 5 km away, and answers so slow that they spread over 2 to 5 minutes.
- Answers by few whales or to few kinds of call. There are no kinds of call in the table.
- That a call means something to a whale. And nothing about sperm whales directly.
