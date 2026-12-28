# Plan: does a sperm whale keep its own hunting pace from day to day?

@vectorvp with Claude Code (Opus 5.6) · 25 December 2026. Public before the score.

**Question.** Is a named whale's click pace on one day more like its own pace on another day than like the pace of other whales? A listener could know a caller by its pace only if the pace belongs to the whale and not to the day. This is no test of listening.

**Expected:** yes. Pace should follow body size at least a little.

## Seen before this plan

- [T-2768](https://github.com/DenisSergeevitch/whales2human/pull/2768) used the same boat table: whales of one day were not shown to be alike in pace.
- From this data: lengths of the boat recordings, spread of pace between whale-days, and how alike dives of **one** tag are. Two dives of one whale-day are alike by 0.27 (0.07 to 0.41) in the first 90 s of clicking, by 0.50 (0.28 to 0.64) as whole dives. So a single boat recording can say little.
- The rehearsal, with names dealt at random. **No score with the true names has been formed.** We found no earlier page here that asks this.

## Data

- **Boat.** First-click recordings of 2015 and 2016 ([S120](../../SOURCES.md#s120-dominica-pulse-intervals)). The whale is named from tail photographs ([S1645B](../../SOURCES.md#s1645b-dominica-sighting-records)) by the unchanged program of [T-2547](../../theories/failed/photo-names.md), @NikitaZhidkov.
- **Tags.** Click times of the Dominica tags ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)) whose wearer has a name in [S19A](../../SOURCES.md#s19a-retagged-deployment).
- 63 whale-days: 42 boat, 21 tag. 189 dives, 22 whales, 27 dates. 106 pairs of one whale on two dates, of 12 whales: 51 boat with boat, 46 boat with tag, 9 tag with tag.

## Rule

1. **Pace.** Of the gaps of 0.3 to 1.5 s, those that stand beside a gap within 12% of their own length. The middle of their logs. At least 15 gaps. Clicks within 20 ms of the one before are left out.
2. A boat recording gives one pace. A tag gives one for each dive, a run of 500 clicks or more without 300 s of silence. **A whale-day is the mean of its recordings or dives.**
3. Paces are made standard inside each group: boat by sheet and year, all tags together.
4. **Score.** The mean product of the paces of two whale-days of **one whale on two dates**, less the same for **two whales on two dates**. Pairs weigh by how steady they are: the root of the product of their reliabilities, from spreads fixed before this plan (between whale-days 0.122 boat and 0.066 tag, between dives 0.202 and 0.066).
5. **Chance.** Names dealt at random among the whale-days of each group, 9,999 times. One-sided p, seed 1.
6. **Own share.** Of what is steady through a day, how much is the whale's on every day? 0 is all the day, 1 all the whale. Shares of 0 to 1 in steps of 0.05 are planted with the spreads of step 4, 8,000 studies each, seed 2, made standard again as in step 3. The range holds every share under which the real score is not in the outer 2.5% on either side.

**Verdict.** YES: p ≤ .05. NO, pace is not mostly the whale's own: a share of 0.75 gives a score this low in 2.5% of studies or fewer. Else OPEN.

## Power ([output](power.txt))

| Own share | YES | NO |
| ---: | ---: | ---: |
| 0 | 4% | 48% |
| 0.25 | 22% | 21% |
| 0.50 | 46% | 5% |
| 0.75 | 67% | 2% |
| 1 | 80% | 1% |

**A share of a half would be missed in about half of all tries.** An OPEN is likely and would say little.

## Side lines, no vote

Boat with boat, boat with tag, tag with tag. Dates more than 7 days apart, because a whale's own days may lie close together. Dates in two years. Ranks. Each whale left out. Names of tags dealt only inside a family, because a family could share a pace.

## Limits known now

- A photograph names the whale that dived beside the boat, not surely the whale that was heard.
- Wearers in S19A were partly named by the sound of their clicks, not by pace.
- Body size alone can make a pace a whale's own. This test does not part the two.
- Few whales carry it: 12 have two dates.

A second program will be written from these words alone. No rows of S120, S19A or S429C will be published.
