# Fourth question: what do ears at sea miss?

*Written on 28 December 2026 after the [count of ears and eyes on tags](plan-cues.md) and before this one, by an agent (Claude Code).*

**Why.** The tags say what perfect ears would miss: a whale that is silent. A ship has no perfect ears. The seismic ships in the Gulf of Mexico must have both at once while the airguns work in water deeper than 100 m: hydrophones day and night, and people who look by day ([50 CFR 217.184](https://www.law.cornell.edu/cfr/text/50/217.184)). They write down whom they notice, and whether the other side noticed the same animals. Their reports are public.

**Data.** NOAA lists [the monitoring reports of the surveys](https://www.fisheries.noaa.gov/marine-mammal-protection/issued-letters-authorization-oil-and-gas-industry-geophysical-survey), 63 with field work from 2022 to 2026. Eight of them, by EPI Group, have the same two lists: all animals seen and all animals heard while the source was active, each with the number of the other record if both noticed the same animals. The other contractors print no such pairs, only sums over all species. A synthesis of the years 2009 to 2015 ([Barkaszi and Kelly 2019](https://espis.boem.gov/final%20reports/BOEM_2019-012.pdf), p. 43) found only two sperm whales that were surely both seen and heard, so it could not answer this.

**The count**

- A row is a group of sperm whales noticed from one ship while the airguns worked
- **Seen, and heard:** of the groups that observers saw, the share that the report joins with a record of the hydrophones. The number of the other record may stand in the list itself, in the tables of measures taken, or in the text. All three are read. Dates are read as month/day and as day/month, because both happen
- As an upper end: the share with any sperm whale heard from that ship on that date
- **Heard, and seen:** the other way round. Most of these are at night or below, so it says little of the eyes
- Ranges of 95%: whole ships drawn anew
- **What perfect ears would do:** at the moments when a whale with a tag is above 2 m, off Dominica and off Norway, the share with a click in the 30 minutes before, and in the 30 before or after

**Forecast.** The hydrophones miss more than half of the sperm whales that are seen. It holds if the whole range is under 50% heard, and fails if it is 50% or more. It is tested on six reports that we have not looked into. In the other two, `WGE5-2024` and `WGE8-2025`, we have seen the lists: 17 of 51 groups that were seen were heard.

**What it will not tell**

- A seen whale may be too far for the hydrophones, or its clicks may point away. That is part of what a rule must live with, but not a fault of the operator
- The two watches talk to each other. A sighting makes the operator listen harder, so the share is rather too high
- "The same animals" is the judgement of the people on board
- With the airguns working it is louder than at night before the start, when the rule leans on the ears alone. The lists of the silent hours are not printed

The reader of the lists was tried on the two reports that we had seen. It agrees with their own summary tables ship by ship: 9, 10 and 14 sperm whale groups seen among 9, 11 and 14 whale groups, 22, 10 and 1 heard of 22, 10 and 1.

## After the count

*The text above is as it was at commit `19e2db4316`, pushed on 28 December 2026 at 07:20:53 UTC.*

**The first count was wrong.** A program read the lists, the tables of measures and the text, and found 25 joined sightings of 92, 8 of 41 in the six reports not looked into before. It stood on this branch from [07:23](https://github.com/lemonleks/whales2human/commit/590c398552) to [07:31 UTC](https://github.com/lemonleks/whales2human/commit/0f975e64dd). GPT-6.3 Astra read the eight PDFs page by page and found eight pairs more, which stand in the running text in words that the program did not know ("This detection was concurrent with AD#10"). We looked at each of them on its page.

So the count is now made from a table that was written by reading: [ships.csv](ships.csv), one row for each of the 92 sightings, with pages and the words that show the link. `python3 ships.py check FOLDER` compares it with the reports: the same rows as in their lists, and all 33 quotes on their pages ([output](ships-check.txt)).

- **The forecast holds by the rule of the plan.** In the six reports 16 of 41 sightings are joined, 39% (25 to 46, six ships drawn anew). With each ship in each survey drawn alone it is 27 to 49, so one more pair would undo it. In all eight 33 of 92, 36% (22 to 44) ([output](ships.txt))
- **But it does not mean what the plan made of it.** "Miss" is too strong. An empty field does not say that nobody heard the whale, and a link does not say when it was heard. Sightings that led to a shutdown are told in full, the others get one line
- The upper end that the plan names, any sperm whale heard from that ship on that day, is no upper end: the lists leave out what was heard while the source was silent. We dropped it, and the share of heard whales that were seen as well

**Not planned: after a shutdown.** 47 times the source was shut down for the whale. 30 of these sightings are joined, 64% (41 to 82). We read what the reports tell of the other 17 ourselves:

| | |
| --- | --- |
| Seven were seen to leave the zone, so that the ship did not have to wait | WGE5 V66 and V80, ViridienLIII V23 and V24, WGE8 V49, TGSAW1 V61, bpMadDog V20 |
| For six the ship waited until 30 minutes had passed since the whale was last seen in the zone, and was then cleared | WGE5 V72 and V74, WGE8 V16 and V40, WGE9 V29, bpMadDog V21 |
| Four are not clear | WGE5 V97 and WGE7 V30: the wait was much longer than the sighting explains. WGE7 V23: no story is printed. WGE8 V62: one table calls it acoustic, the story does not |

For some minutes we had counted only the 42 shutdowns that we had classified as lasting at least 30 minutes, 30 of them joined. The minutes that the reports print do not all mean the same: some end with the permission to start, some with the start. So we count all 47.

**From tags** ([output](ships-ideal.txt)): of the moments at which a whale is above 2 m, the share with a click in the 30 minutes before is 76% (66 to 89) off Dominica and 89% (84 to 94) off Norway, in the 30 minutes after 78% (69 to 91) and 90% (85 to 95). The minutes after were not planned. These are no measure for the ships: a report does not tell how often the same whale clicked in the next half hour.

One pair is disputed, `WGE9` V15: the list gives another date than the story.
