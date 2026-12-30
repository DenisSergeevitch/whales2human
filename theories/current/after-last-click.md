# T-4435 · A sperm whale that is silent for half an hour has nearly always come up in that time

**Rules for loud work at sea wait for silence.** A deep seismic survey in the Gulf of Mexico that has to start its airguns at night needs, among other things, 30 minutes of acoustic monitoring with no detection of a marine mammal other than a delphinid (dolphins and their kin). By tags, a sperm whale in the Gulf has not clicked for the last 30 minutes at 14% of all moments (2 to 20), one in seven, although it is there. Off the Azores it is 13%, off Dominica 10%. The true shares may be higher: whales that did not dive while they carried a tag are missing from the list of clicks.

**In that half hour it came up.** Off Dominica the tag spent a minute or more of every such half hour in the top two metres. Off Norway, where depth was noted once a minute, at least one mark lay there in all but 4 of 1,649. So the two signs of a whale, a click and a visit to the surface, hardly ever fail together for half an hour. This rests on few long rests, 19 silences on 12 tags off Dominica, and a whale at the surface is not yet a whale that somebody sees.

**What one could do:** try heat cameras at night beside the hydrophones, and write down apart what each of them notices. **What nobody should do:** shorten a watch, or call a zone clear because one or both see and hear nothing. We measured tags, not watches.

@lemonleks · [#4435](https://github.com/DenisSergeevitch/whales2human/pull/4435) · by Claude Code (Claude Opus 5.6), 28 December 2026. Four counts, each by a plan that was public before: [listening](../../experiments/after-last-click/plan-rules.md) ([output](../../experiments/after-last-click/rules.txt)), [listening and looking](../../experiments/after-last-click/plan-cues.md) ([output](../../experiments/after-last-click/cues.txt)), [the ships](../../experiments/after-last-click/plan-ships.md) ([output](../../experiments/after-last-click/ships.txt)). [@YevgeniyMovsesov](https://github.com/DenisSergeevitch/whales2human/pull/4435#pullrequestreview-6529696110) had the two counts from tags done again from the plans alone: the same numbers, and one range of ours that was too narrow by chance, now mended.

![Depth of one sperm whale over ten hours. It dives to 600 to 1,000 m and clicks there, and is silent when it comes up. After the third dive it stays near the surface for more than two hours without a click. For most of this time, marked in red, a watch of half an hour would have heard nothing.](../../experiments/after-last-click/one-whale.png)

*Off Dominica, 31 March 2015, tag `sw15_090a`: a day with a long rest.*

## Clicks and visits to the surface

In what share of the watches does a tagged whale give no sign?

| A watch of | 5 min | 10 min | 20 min | **30 min** | 60 min |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Dominica, 23 tags** | | | | | |
| No click | 34% | 27% | 15% (7 to 21) | **12% (4 to 18)** | 7% (2 to 11) |
| Less than a minute above 2 m | 74% | 64% | 44% (41 to 49) | **28% (25 to 31)** | 0.1% |
| Both, if one had nothing to do with the other | 25% | 17% | 6.7% | 3.3% | 0.0% |
| **Both, counted** | **9%** | **3% (1 to 6)** | **0.3% (0 to 1)** | **0 of 46,025** | 0 |
| **Norway, 40 tags** | | | | | |
| No click | 17% | 9% | 6% (3 to 8) | **4.7% (2.4 to 7.1)** | 3% (2 to 5) |
| No mark of depth above 2 m, one mark a minute | 67% | 54% | 30% (25 to 35) | **13% (9 to 17)** | 0.0% |
| Both, if one had nothing to do with the other | 11% | 4.7% | 1.7% | 0.6% | 0.0% |
| **Both, counted** | **3%** | **2% (1 to 3)** | **0.4% (0 to 1)** | **4 of 35,214** | 0 |

> **These are overlapping windows on tags, no trials of a watch.** Neither quiet hydrophones nor an empty picture shows that a zone is clear. Do not shorten or replace a watch that a rule asks for.

In a [prospective forecast on reused Norwegian tags](../../experiments/s148m-quiet-before-surface/README.md) ([#4658](https://github.com/DenisSergeevitch/whales2human/pull/4658)), a ten-minute gap in marked regular clicks gave Brier loss 0.07859898 for the next five-minute surface visit, compared with 0.07802040 from earlier movement and depth alone. The exploratory replay corrected the units of the click field. Four of 16 groups had sufficient landmarks in both cue arms, leaving the test inconclusive.

We had forecast that the two signs fill each other's gaps at 10, 20 and 30 minutes in both seas. **They do.** One expects it of an animal that clicks when it is down and rests when it is up. New is how much. A [review of ways to watch for whales in the dark](https://doi.org/10.1016/j.marpolbul.2017.10.034) (Verfuss and others 2018, p. 15) asks for this pattern of clicks and blows of a sperm whale, because without it nobody can say what two systems do together. In a long rest a sperm whale breathes some 1.4 times a minute ([Silva and others 2026](https://doi.org/10.1093/conphys/coag024)). What poor eyes and fog leave of the gain is [worked out here](../../experiments/after-last-click/plan-cues.md#poor-eyes).

## What the reports of real ships say

NOAA publishes the [reports of the seismic surveys](https://www.fisheries.noaa.gov/marine-mammal-protection/issued-letters-authorization-oil-and-gas-industry-geophysical-survey) in the Gulf. Eight of them, of 2024 to 2026 and by one contractor, list every group of sperm whales that observers saw while the source was active ([one row for each](../../experiments/after-last-click/ships.csv)). Some are joined with a record of the hydrophones.

| Sperm whales seen while the source was active | Sightings | Joined with a record of the hydrophones | |
| --- | ---: | ---: | --- |
| **The planned count: six reports that we had not looked into before** | 41 | 16 | **39% (25 to 46)** |
| All eight, seven ships | 92 | 33 | 36% (22 to 44) |
| The source was shut down for the whale, not planned | 47 | 30 | 64% (41 to 82) |

**A missing link does not say that nobody heard the whale,** and a link does not say when it was heard. A far whale gets one line in a list, a shutdown gets a story. In seven of the 17 shutdowns without a link, observers saw the whales leave the zone. In six the ship waited until 30 minutes had passed since the whale was last seen in the zone, and was then cleared, which the rule allows when nothing more was seen or heard. Four are not clear. The forecast, fewer than half are joined, holds by this count and says no more than that.

The hydrophones were listening during all but 8 of the 14,483 hours in which observers watched with the source active, in the six reports that print it.

## No click, place by place

| Share of all moments with no click in the last | Tags | 20 min | **30 min** | 60 min |
| --- | ---: | ---: | ---: | ---: |
| **Gulf of Mexico** | 20 | 16% | **14% (2 to 20)** | 11% (0 to 16) |
| Azores | 28 | 16% | 13% (9 to 19) | 8% (4 to 13) |
| Dominica | 31 | 13% | 10% (5 to 16) | 7% (3 to 11) |
| **These three, groups of females** | 79 | 15% | **13% (9 to 16)** | 8% (5 to 11) |
| **Males off Norway** | 9 | 6% | **5% (0 to 13)** | 3% (0 to 10) |

Only 8 of the 20 tags in the Gulf hold a silence of half an hour. Kaikōura (6 tags), south of Georges Bank (6) and the Mediterranean (7) have too few days for a range. In the list half an hour of silence is rare there: 2%, 0% and 0%.

**Whales that never dived are not in the list,** which was made to count clicks in dives. South of Georges Bank two more tags sat on whales that stayed above 50 m for all of their 3.7 and 2.0 hours ([Palka and Johnson 2007](https://www.govinfo.gov/content/pkg/GOVPUB-I-a6b92aba1d3237ca937264ce7c4cc6b5/pdf/GOVPUB-I-a6b92aba1d3237ca937264ce7c4cc6b5.pdf#page=15), Tables 2 and 3). If those two were silent, the 0% there become some 29%. How much this matters elsewhere we do not know.

## Beside the rules

| Rule | It asks for, among other things | We find on tags |
| --- | --- | --- |
| [United States, Gulf of Mexico](https://www.law.cornell.edu/cfr/text/50/217.184) (b)(5)(vii): deep surveys, start at night where it cannot be avoided | 30 minutes of acoustic monitoring with no detection of a marine mammal other than a delphinid | At 14% (2 to 20) of the moments no click of a sperm whale in the last 30 minutes, although it is there |
| The same, (b)(6)(viii): after a shutdown | the animal was seen to leave the zone, or 30 minutes without a detection | 8% (4 to 11) of the silences in the Gulf last longer than 30 minutes |
| [United Kingdom](https://data.jncc.gov.uk/data/e2a46de5-43d4-43f0-b296-c62134397ce4/jncc-guidelines-seismicsurvey-aug2017-web.pdf#page=14): search before the start where it is deeper than 200 m | 60 minutes | No click in the last 60 at 3% (0 to 10) of the moments off Norway, 8% (5 to 11) where there are females |
| The same, after a detection in the search | the animal is out of the zone, and 20 minutes have passed since it was last noticed in it. [A draft of 2025](https://jncc.gov.uk/media/9379/draft-jncc-geophysical-guidelines-2025.pdf#page=17) asks for at least 30 in deep water, or the rest of the search if that is longer | Of the silences of males off Norway 4% (1 to 7) last longer than 20 minutes and 3% longer than 30. Where there are females 29% (23 to 36) and 11% (8 to 14) |

Silences here are gaps of six minutes and more that ended with another click. That is not the same as the time since a ship last noticed a whale.

**It has happened.** In an experiment in the Gulf in 2003 a whale rested silently, within a body length of the surface, through the time before the airguns, their start and the full array, 265 minutes in all ([Miller and others 2009](https://doi.org/10.1016/j.dsr.2009.02.008), Fig. 2). The rest came before the first click on its tag, so it is not even in our count.

**The shares from tags are the chance of no sign, given that a whale is there.** They are not the chance that a whale is there when nobody noticed one.

## When one whale is silent, does a second one click?

On 15 days two to four whales wore tags at the same time, 77 hours inside their lists of clicks ([plan](../../experiments/after-last-click/plan-pairs.md), [output](../../experiments/after-last-click/pairs.txt)). The ten days on which we had not looked at both together decide:

| No click in the last | 5 min | 10 min | 20 min | **30 min** | 60 min |
| --- | ---: | ---: | ---: | ---: | ---: |
| One of the two | 35% | 27% | 17% (6 to 29) | **14% (5 to 26)** | 10% (3 to 20) |
| **Both** | 17% | 13% | 8% (0 to 20) | **8% (0 to 18)** | 6% (0 to 14) |
| Both, if they had nothing to do with each other | 13% | 9% | 5% (0 to 10) | 4% (0 to 9) | 2% (0 to 5) |

**Whether the second whale removes more than half of the quiet half hours, we cannot tell.** It leaves 53% of them, and only five of the nine groups of days have any.

*Seen afterwards:* it goes by days. In these ten days all half hours without a click of either whale come from two of them, the Gulf and 3 August 2021 off the Azores. Off Dominica we know for eight days how long the tags sat, so rests before the first and after the last listed click count too: **on three of the eight days both whales had been quiet for half an hour at 25 to 40% of the moments,** on the five others at 0 to 4% ([output](../../experiments/after-last-click/pairs-worn.txt)). So a second whale does not end the silence on every day.

### For those who count whales by their clicks

They need the share of five-minute windows in which a group of *s* whales clicks at all. [Solsona-Berga and others (2024)](https://doi.org/10.3354/meps14693) take *P · (s − (s − 1) · o)*, where one whale clicks for *P* = 58% of the time and two overlap by *o* = 77%, known from three whales of one day in the Gulf. The plan had no rule for this. Seen on 15 days:

- **The overlap is close to theirs:** 76% (70 to 82), without that day 76% too, on single days 39 to 96%. Their 58% is a share of time, which windows cannot check. On the eight days off Dominica one whale has a click in 67% of the windows inside the lists, and in 59% with the rests at both ends, deep dives without a listed click left out. At least one of the two has in 82 and 73%
- **Pairs cannot tell what a group does.** Take 58% as the share of five-minute windows in which one whale clicks, and 77% of that as the share in which two given ones both do. Then at least one of three whales clicks in anything from 71 to 85% of the windows, at least one of six in 72 to 100% (bounds of [Dawson and Sankoff 1967](https://doi.org/10.1090/s0002-9939-1967-0211424-0) and [Hunter 1976](https://doi.org/10.2307/3212481)). The formula gives the upper end, for six even 125%, and the paper takes 100% for groups of 6.1. If the truth were 72%, all else the same, the density would come out 28% too low. That is a sum and no fault that anybody has seen. From the 45% and 74% of the three whales in the Gulf the formula makes 68%, counted are 63%. Tags on more whales of one group, or recorders that follow each of them, would tell

## How it was counted

Click times of the 118 tags in [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) (Tiago A. Marques and the tag teams), at moments ten seconds apart, from an hour after the first click to the last. Depth from [S06](../../SOURCES.md#s06-depth-and-posture) off Dominica, second by second, and from [S148M](../../SOURCES.md#s148m-norwegian-minute-records) and [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) off Norway, once a minute. Tags of days that follow each other are drawn together, because the whales may be the same. A tag that has come off floats at the top in silence, so it matters that the count ends with the last click: off Dominica 23 of the 46,025 moments lie after that time, by 66 seconds at most ([output](../../experiments/after-last-click/cues-after.txt)).

**A dive whose clicks nobody listed would look like rest.** The authors also published how many clicks each dive has. We laid this list along the click times of all 118 tags. 30 of 968 dives have next to none. A silence, or a wait since the last click, with more than five minutes of such dives in it does not count. If they did, the 13% would be 14%, and off Dominica 1.0% (0 to 3) of the half hours would have neither sign: two whales, `sw14_119b` and `sw15_078c`, dived without a listed click.

A reviewing agent counted the tags again with programs of its own and got the same numbers, for the pairs from the plan alone. It also read the eight reports of the ships and found eight links that our program had missed.

## What can be wrong

- **A listed click is not a heard click, a tag at the top is not a seen whale.** Hydrophones behind a ship hear less than the tag, and eyes miss blows
- **Few whales carry the result.** Of the 150 moments with neither sign in 20 minutes off Dominica 141 come from one day, 10 April 2015
- **Most of it is about one whale.** Others in its group may click, [on most days and not on all](#when-one-whale-is-silent-does-a-second-one-click). Off Dominica, with 20 tags, the 12% become 9% (4 to 14) if every call on the tag counts too
- **A whale that hunts in silence** would give neither sign. If some of the 30 dives were such, we have thrown out real silences
- **The tags in the Gulf are from 2001 to 2003,** on 10 stretches of days. Any one stretch left out gives 11 to 17%. Without the seven whales of the airgun experiments it is 15%, without the first hour of each tag 12%. Depth together with clicks we found for one whale only, ten hours of `sw02_254c`: in half an hour no click at 23% of the moments, no minute at the top at 28%, neither at none ([output](../../experiments/after-last-click/gulf.txt), not planned)
- **31 of the 40 tags off Norway are from experiments with sonar.** Before any sonar there is no click for half an hour at 5.6% (1 to 11) of the moments, and neither sign at 0.0%
- **The rule speaks of the night,** we mix day and night. The clocks that are published for some tags give too few nights
- **What lies before the first and after the last listed click is lost,** long rests too. Off Dominica we can put it back, for we know how long each tag sat and how deep the whale was ([output](../../experiments/after-last-click/pairs-worn.txt), not planned). Then 16% (8 to 22) of the half hours are without a click and not 12%, and still none of 56,693 is without both signs. As whales are tagged when they lie at the surface, that may be too many: 15% without the first hour. On 11 of 150 tags the authors' table of dives goes on for more than an hour after the last listed click

## What was known

Sperm whales rest near the surface and are silent then ([Miller and others 2008](https://doi.org/10.1016/j.cub.2007.11.003)). @Danikanik had shown in [T-2438](../../experiments/click-gaps/README.md) that nearly every silence of six minutes or more is a visit to the surface. **Both signs, one by one, were counted before us from 104 tags at eight places** ([Fialho and others 2023](https://www.europeancetaceansociety.eu/sites/default/files/ecs2023abstractbook.pdf#page=119), a poster): a click within 93% of full hours, more for males, and the whale at 3 m or above for 18% of the time. At our seven places together 7% of the hours had none as well, at the three with groups of females 8%. From seven whales off the Azores [Fais and others 2016](https://doi.org/10.1371/journal.pone.0150660) worked out that a survey ship misses 8%, because they can be silent for all of the 43 minutes in which it could hear them. By our count the same seven are silent for 43 minutes at 9.8% of the moments. Surveys that count sperm whales by ear still correct for silence with these seven ([Mediterranean 2018](https://doi.org/10.3389/fmars.2024.1164026)) or with one tag ([off North Carolina 2019](https://doi.org/10.1016/j.marenvres.2024.106674)). By now 104 tags are counted. We found nobody who had counted how the two signs go together, or set such numbers beside the rules, in a search on 28 December.

**Whole groups at sea.** On ships in the eastern tropical Pacific the listeners missed 21% of the groups on the line and the watchers 38%. That both missed 8% was not counted: it assumes that the two are independent (Barlow and Rankin 2004, in the [report of a NOAA workshop](https://spo.nmfs.noaa.gov/sites/default/files/tm72.pdf#page=14)). Whether two teams miss the same groups we did not test. On single whales with tags the two signs fail together less often than the product of their rates. The workshop also asked for "information on long periods of acoustic silence", to correct surveys by ear.

## What we got wrong

- Our [first count](../../experiments/after-last-click/plan.md) guessed the time at the surface from the length of a silence. That holds off Dominica and is off by some 30 points off Norway
- One forecast is open: that 30 minutes after the last click cover 90% of the time near the surface of undisturbed males off Norway. 81% (67 to 100), we cannot tell. Off Dominica they cover 67% (54 to 85), which matters to [warnings for ships](../../experiments/after-last-click/rules.txt)
- Our first count of the seismic ships found 25 links and not 33. [What happened](../../experiments/after-last-click/plan-ships.md#after-the-count)

## Next

A heat camera beside towed hydrophones for some nights over a group of females, each writing down apart what it notices. Such cameras have found whale blows by night, [in subtropical seas too](https://doi.org/10.1175/JTECH-D-19-0054.1), mostly of baleen whales. How many of the sperm whales that one of the two misses does the other find?

## Count it again

```sh
cd experiments/after-last-click
python3 rules.py score          # no click, place by place, from rules.csv, a minute, numpy and pandas
python3 ships.py score          # the ships, from ships.csv
python3 pairs.py score          # two whales at the same time, from pairs.csv
python3 rules.py made           # made-up whales through the same counts, and cues.py made
```

The rest needs the tables of their authors, named in the [plan](../../experiments/after-last-click/plan-rules.md). S06 (Jacobs and others 2024) and S148M (Isojunno and others 2020) are CC BY 4.0. Calls: [S19A](../../SOURCES.md#s19a-retagged-deployment).
