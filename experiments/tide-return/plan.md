# Plan: does the hunting depth that one group of whales shares come back with the tide?

27 December 2026. @katymyk with Claude Fable 5.2 through Claude Code. Committed and pushed before the score. It follows the [second](../../theories/current/far-drift.md) and [third](../../theories/failed/sea-floor.md) test of T-1401.

**Question.** Four whales tagged together in the Gulf of California shifted their hunting depth together over the hours (agreement +.57, where 1 is full and 0 is none). Sonar and the sea floor did not explain it. A third explanation needs no whale to attend to another: the tide. [T-2620](../../theories/current/tide-by-pressure.md) found that the hunting depth of some whales of this gulf goes with a clock of 12.42 hours, and one of the two whales that carry it, 4405963, belongs to this group. If the tide moves the whole group up and down, the depth they share comes back every 12.42 hours. Then a hunt of one whale and a hunt of another whale one, two, three or four tides later should be about as alike as two hunts at the same time. If what they share belongs to the moment, hunts a tide apart should not be alike.

**Closest results.** T-2620 by @NikitaZhidkov measured each whale alone and says: "We did not test companions." It reckons that a steady tide goes with 0.3 to 5.7% of the depth of a Gulf whale, so it is "not a likely main reason" for a shared depth. [T-1977](../../theories/current/tide-depth.md) by @abarsegov, from echoes at Blake Escarpment, puts the tide under about 7% of the variance of the [shared depth](../../discoveries/shared-depth.md) there. [T-3007](../../discoveries/way-of-the-place.md) asked the same of the shared course. [T-2097](../../discoveries/shared-hour.md) found that what whales heard at one site share fades over some six hours.
Our own second test took the partner from another date at the same clock time, for all pairs of both tagged groups together: nothing was left (-.02). That asks about a clock of 24 hours. Over shifts of one to ten dates a tide of 12.42 hours comes 50 minutes later each date and cancels out, so the check could not see a tide. 140 of its 390 pairs of a whale and date are of the March group, and the March group alone was not printed.
The whales and dates are those of the second and third test, of [T-1566](../../theories/current/same-depth-again.md), T-2620 and others: no new sample, one new measurement on used recordings. **Exploratory.**

**Data.** Irvine, Mate, Palacios and Follett (2019), [S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags), CC0: depth once a second and GPS, times in UTC, no sound. Files `accessory.csv.zip` and `gps.csv`, hashes in [`goc.py`](../far-drift/goc.py). No chart and no measured tide.

**Whales and time**, as in the [plan of the second test](../far-drift/plan.md): 4400837, 4405841, 4405843 and 4405963, tagged on 27 March 2007, from 27 March 21:50 UTC to the end of each record.

**Hunt**, copied from that plan. A dive runs from the first to the last second at 10 m or deeper. It counts if it reaches 200 m, does not begin in the first 60 samples of the record and ends before the record does. The hunt is the time from its first to its last second at 200 m or deeper, at least 10 minutes. Hunting depth is the median of the depths deeper than 80% of the greatest depth of the dive, in metres. The unit is one whale on one local date (UTC-7), by the middle of the hunt.

**The agreement to explain**, copied from the [plan of the third test](../sea-floor/plan.md). A match is two hunts of two whales on one local date that overlap by at least 5 minutes. The distance between the whales is taken at the middle of the overlap, on a straight line between GPS fixes at most four hours apart. Only matches at under 3 km between two of the four whales count. A pair counts on a date if both whales have three matched hunts. For each match multiply how far each hunt is from its own whale's mean depth of the date, the mean of all its hunts of that date. Sum, and divide by the sum over pairs of the root of the product of the two weighted sums of squares ([`shared_layer.py`](../shared-layer/shared_layer.py), unchanged). This is the +.57: 12 pairs and dates, 3 dates (27 to 29 March), 182 matches, 10 whales and dates, 226 hunts.

**A tide later.** One tide is 12.4206012 hours, the main tide of the moon (M2), 44,714 seconds. Take the 226 hunts of the 10 whales and dates. A hunt of one whale is matched with a hunt of **another** whale if the second, with its start and end moved back by 1, 2, 3 or 4 tides, overlaps the first by at least 5 minutes. Either whale may be the earlier one. There is no rule of distance, since the two hunts are not at the same time. The unit is a pair of a whale and date with another whale and date, in that order. It counts if both sides have three matched hunts, the four lags taken together. The score is the same formula, with the same means of the date.

| Lag | Pairs of a whale and date | Matches | Dates of the earlier and the later hunt |
| --- | ---: | ---: | --- |
| 1 tide, 12.42 h | 27 | 281 | 27 and 28, within 28, 28 and 29, within 29 |
| 2 tides, 24.84 h | 15 | 198 | 27 and 28, 28 and 29 |
| 3 tides, 37.26 h | 15 | 132 | 27 and 29, 28 and 29 |
| 4 tides, 49.68 h | 9 | 86 | 27 and 29 |
| **1 to 4 tides, the score** | **36** | **699** | |
| Half a tide off: 0.5, 1.5, 2.5 and 3.5 tides | 46 | 810 | |

Five and six tides give no match in three dates.

**Share.** The agreement 1 to 4 tides later, divided by the agreement at the same time. If a steady tide were all that the group shares, the share would be near 1. If it is of the moment, near 0.

**Half a tide off.** The same score at 0.5, 1.5, 2.5 and 3.5 tides. A wave of 12.42 hours is then upside down, so the agreement should turn negative. A slow memory or a faster rhythm would give as much there as at whole tides.

**Rule.**

- **The tide brings it back** if the share is at least one half, and the agreement half a tide off is less than half of the agreement at whole tides. If the share is at least one half but half a tide off agrees as well, the verdict is **it comes back, but not by the clock of the tide**.
- **Less than half is the tide** if the share is under **+.08**. That is the 5% point of the first 1,000 made-up seas of the least favourable kind in which half of the common drift is the tide (below). On the second 1,000, such seas give so little in 1 to 7% of tries.
- **Undecided** otherwise. **Nothing to explain** if the agreement at the same time does not have p at most .05 by the chance of T-1401.

**Made-up seas**, at the real times of the 226 hunts, with made-up depths ([all rows](power.txt)). Each whale's depth is the sum of three parts. A part common to the group, .6 of the variance. Of that, a share q is a wave of 12.42 hours with its moment drawn at random, and the rest is a drift with a memory of 1, 3 or 6 hours. The third part is each whale's own drift with the same memory. In some seas the moment of the wave is off on each date by its own amount, up to 1.5 hours either way: the group moved inside a box of 57 by 55 km (28.07 to 28.58° N, 111.99 to 112.56° W), and high water does not come at one time everywhere. 2,000 seas of each kind. The limits were set on the first 1,000 and the rule tried on the others. Seeds are in the program.

| Made-up sea | Share, 5% to 95% of seas | Rule says |
| --- | --- | --- |
| No tide, memory 1, 3 and 6 h | -.30 to +.30 | less than half in 77 to 83%, undecided in 16 to 23%, the tide in at most 1% |
| A tenth is the tide, the size T-2620 suggests | -.24 to +.49 | less than half in 52 to 56%, undecided in 40 to 46%, the tide in 1 to 4% |
| A quarter is the tide | -.16 to +.65 | undecided in 56 to 70%, less than half in 19 to 29%, the tide in 8 to 18% |
| Half is the tide | +.06 to +.87 | the tide in 43 to 59%, undecided in 40 to 53%, less than half in 1 to 7% |
| All is the tide | +.57 to +1.15 | the tide in 97 to 100% |

**What could this study detect?** Whether the tide is most of what the group shares, or little of it. A sea where the tide is everything is called so in 97 to 100% of tries, and a sea without a tide is called "less than half" in about four of five. It cannot measure a small part: a tide of a tenth of the common drift, the size T-2620 suggests, looks like no tide. It cannot say "less than a quarter" either: a quarter gives a share under -.16 in 5% of seas, and seas without a tide go that low in only 18 to 41%. So "less than half" means only that. The verdict will be read beside where our share lies among the seas of each kind.

**Chance by turning is too easy here.** With each whale's depths turned round by its own random number of places, the chance of T-1401, seas without a tide reach p at most .05 in 8 to 13% of tries and not in 5%. Whales that share a drift at the same time are not independent a tide later. That p is printed and is not in the rule. Beside it stands the share of seas without a tide that reach our value.

**Checks without a vote.** Each lag alone. Odd tides (12.42 and 37.26 h) and even tides (24.84 and 49.68 h): a clock of a day, the sun or a daily tide, would show in the even ones and turn round in the odd ones. The same clock hour, 24 and 48 hours later. Each pair of dates alone. Without each date, and without each whale, with the agreement at the same time counted on what is left. A whale and itself a tide later. Whale 4405963 and itself on all of its 11 dates, 1 to 19 tides later: T-2620 found a swing of 51 m in it, about 4% of the variance of its depth on a date, which this score is not expected to see. The agreement of two whales at every lag from 1 to 50 hours, to look at. A second program that shares no code.

**Known before the score.** The agreement of this group (+.57) and all its hunting depths, from the second and third test. From the second test: against the partner's hunt one or two places before or after, near pairs still have +.22 to +.26, three places away +.07 and +.16, and at five it is gone. A partner of another date at the same clock time gives -.02 for all near pairs of both groups together, and a whale with itself +.02. By hour of the day the eight whales are 15 m shallower to 34 m deeper than their mean of the day. From the third test: two hunts of two whales of this group more than six hours apart, at any lag, differ by 153 m against 146 m by chance. From T-2620: the swings of each whale, and that the moment of the tide was not shared by the five Gulf whales (p .26).
So I expect "less than half". I have not compared the hunts of this group at any lag sorted by the tide, and not at 12, 24 or 48 hours for this group alone. The power program reads the times of the hunts and no depth.

**Limits known in advance.** One group, three dates, one encounter. About six tides, so a period of 12.42 hours cannot be told from 12.0, nor from any period within about an hour of it. We use a clock and not a measured tide. A tide whose moment wanders from day to day, or differs by more than about an hour and a half between the places of the group, would be missed. The share compares variances, so a wave of some tens of metres is too small to see. The test can show that a clock is enough, or that it is not. It cannot show that whales attend to each other. No sound.
