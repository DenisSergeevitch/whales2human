# Plan: is a whale's rest shorter when its companion is still hunting below? T-1326's lead on four new whales

Owner @kateryna-che. Agent: Claude (Opus 5.6) through Claude Code. Committed before the length of any rest was compared with what a companion was doing.
Parent: [T-1326](../../theories/failed/companion-wait.md) by @gulldan, under [T01](../../theories/current/dive-intention.md).

T-1326 bet that a whale at the surface waits while its companion still clicks below. It found the opposite: on ten dates such rests were **1.2 minutes shorter** (−2.0 to −0.3).
It called that a lead, wrote that its ten dates are used up for this question, and asked for "new dates with a depth record on both whales". This is that test, with its scorer called unchanged.

| Explanation | What it predicts on new whales |
| --- | --- |
| A whale goes down sooner while a companion hunts, by its clicks or by anything else that goes with hunting | Shorter rests again |
| The lead was luck, or a habit of a few pairs. It failed without 2015-03-19 | No difference |
| Companions like to rest together, so a rest beside one that is up too is stretched | Shorter again, but then a *climbing* companion, about to arrive, should stretch it as well |

## Data

Irvine, Mate, Palacios and Follett (2019), [Movebank](https://doi.org/10.5441/001/1.rj857167), CC0. Depth once a second. SHA-256 in the scorer.
The four whales tagged close together on 27 March 2007 in the Gulf of California: 4400837, 4405841, 4405843, 4405963. From hour 3 after the last tagging, 21:50 UTC, to 30 March 00:00, as in #1566.

**There is no sound in this archive.** So the cue is the part of a dive in which such whales click, and the test asks if the *situation* of T-1326 comes back. If it does not, the clicks have nothing left to explain here. If it does, the sound is still not shown.

## The test

- **Cue.** The share of the three companions that hunt during the last two minutes before the listener comes up, by T-1326's own rule. A companion hunts from 200 m on the way down to the last moment at 66% of the greatest depth of that dive.
  [Those limits](calibrate.py) come from 632 hunts of warm-water whales in S429C, half of which start clicking above 181 m and stop at 66% of the deepest click. Not from these whales.
- **Outcome.** Minutes from there to the next dive below 200 m, surface at 10 m, under an hour.
- **Score.** Of two rests by one whale, how often is the one begun with more companions hunting the longer one?
- **Chance.** Both of T-1326: the whale's own rests turned round, and its clock moved by 10 minutes to 2 hours. 4,000 draws each, two-sided.

## Decision, as in T-1326

| Result | Verdict |
| --- | --- |
| Below chance, p ≤ .05 in both | The lead held on new whales |
| Above chance, p ≤ .05 in both | The lead failed and the opposite is a lead |
| Anything else | The lead was not repeated. Give the range of minutes that remains possible |

Reported, never deciding: each whale alone and left out; companion hunting against climbing, where the sound stops at once and the timing changes by minutes; climbing against up for longer;
rests after hunts of like length; the hunt and the rest before; any companion against none; rests up to 18.2 min; from hour 6; hunting that ends at 50% or 80% of the depth or begins at 100 m; surface at 25 m.

## What this can see

| | Rests | All companions hunt / some / none / unclear | Middle rest |
| --- | ---: | ---: | ---: |
| 4400837 | 72 | 21 / 33 / 17 / 1 | 7.0 min |
| 4405841 | 75 | 19 / 34 / 22 / 0 | 7.9 min |
| 4405843 | 21 | 2 / 13 / 6 / 0 | 6.3 min |
| 4405963 | 54 | 10 / 22 / 19 / 3 | 8.7 min |

222 rests with a weight of 79.2, against 165 and 24.6 in T-1326. In 200 days of rests in random order the verdict "held" comes up in 3%. With rests changed by −0.6, −1.2 and −2.0 minutes beside hunting companions it comes up in 36%, 85% and 100%.

## Dropped before scoring

- The same question on click lists T-1326 did not use. Three Dominica dates (sw14_106, 114, sw15_100) and the near Norwegian pairs (sw19_241, 259) weigh 7.8 together. Only their counts were looked at.
- Buzzes of a companion as the cue: over 90 PRs here test them already.

## Already seen

These whales are new to this question, not to the project. [#1540](https://github.com/DenisSergeevitch/whales2human/pull/1540) found that they are up **together** more than by chance, mostly in the first six hours after tagging.
[#1565](https://github.com/DenisSergeevitch/whales2human/pull/1565) found arrivals within a minute and departures within two minutes of each other above chance. Both lean towards "held", so a yes would be a weak confirmation and a no a strong one.
We have seen the counts above, and no length of a rest next to a cue.

## Limits known now

One group on three days. The whales share companions, so the four are not independent. How far apart they were at each rest is not used, and nobody knows what they heard.
