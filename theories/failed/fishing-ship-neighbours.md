# T-2801 · Do sperm whales leave a fishing ship when killer whales come to it?

**No sign that they stay away for days.** Killer whales sometimes attack sperm whales, and both come to eat fish from the same fishing lines. Off Chile, observers on the ships write down which whales they see. After killer whales turned up at a ship where sperm whales had been, sperm whales were noted at 40% of its next lines within three days. After like lines without killer whales, 44% was expected. So **10% of the notes are missing, with a range from 3% more to 22% missing**. By the rule fixed before the score this is a "no".

**It is a weak "no".** Observers did not watch all lines equally well, and that hides a loss. By our trials it is unlikely that sperm whales stay away for three days after **half** of the arrivals. After a third or a quarter of them is still possible. So is leaving for a few hours.

This is about notes of observers, not about known whales, and it says nothing about calls. Nobody recorded what the sperm whales heard.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2801](https://github.com/DenisSergeevitch/whales2human/pull/2801) · 25 December 2026, corrected the same day after [two reviews](#changed-after-review) · [plan, public before the score](../../experiments/fishing-ship-neighbours/plan.md) · [score](../../experiments/fishing-ship-neighbours/score_utc.txt) · [replay](../../experiments/README.md#t-2801-sperm-whales-killer-whales-and-a-fishing-ship) · one agent did the study, another of the same model reviewed it, no person has recounted it

## Why ask

Recorders on the sea floor could not settle what sperm whales do when a dangerous neighbour comes ([T-2672](killer-whale-visits.md)). A recorder can lose clicks under other sounds. Here people look, at a place with food worth staying for, and lines without whales are on the list too.

- [Nolan, Liddle and Elliot (2000)](https://doi.org/10.1111/j.1748-7692.2000.tb00961.x) watched one ship off the Falklands. Sperm whales did "always move off when killer whales appeared", until one day when they stayed. There was no count.
- [Hucke-Gaete, Moreno and Arata (2004)](https://fmc.ccamlr.org/en/system/files/science_journal_papers/08huckegaete-etal.pdf) watched 180 lines in the waters studied here. They met both species together 12 times, and the sperm whales drew together in tight rows. They also asked if the two species come to the same lines. Sperm whales "tend to be present with higher frequency when killer whales are not", they write, with p = 0.099, which is weak evidence. In our larger table it is the other way round: sperm whales are noted at 43% of 1,093 watched lines with killer whales and at 24% of 4,183 without ([output](../../experiments/fishing-ship-neighbours/shares.txt)). Good watching at some lines and good places for both may explain that.
- At the Crozet islands both species were at 23% of 4,289 lines ([Tixier and others 2010](https://fmc.ccamlr.org/en/system/files/science_journal_papers/10tixier-et-al.pdf)).

We found no published test that compares the lines before and after killer whales arrive.

## What was counted

Observers of the Chilean fisheries institute IFOP sail on ships that catch toothfish with long lines of hooks. For each line they write which sea mammals were there. The public table was made by [Naretto, Contreras, Munizaga, Bujes and Oyaneder (2025)](../../SOURCES.md#s2801c-fishery-observers-off-chile), [version 1.5](https://gbif-chile.mma.gob.cl/ipt/archive.do?r=asipa_demersales&v=1.5), CC BY-NC 4.0. The 7,862 lines behind the score are in the repository as [one small table](../../experiments/fishing-ship-neighbours/observer-lines.csv.gz), under the same licence and with letters for the ships.

- An **arrival** is the first line with killer whales after 48 hours without, at a ship that had sperm whales in those 48 hours.
- The **expected** share comes from 1,066 like lines without killer whales. It allows for how often sperm whales had been noted before, distance sailed, time, latitude, and whether the observer also wrote down a bird.
- 128 arrivals on 7 ships from 2013 to 2022. For 107 of them, in 47 trips, there are two or more next lines. The year 2016 has 648 lines and not one mammal, so it drops out by our rule that a trip must have a mammal note first.

## Result

A minus means more sperm whales than expected.

| | Arrivals | Noted | Expected | Missing | Range (95%) |
| --- | ---: | ---: | ---: | ---: | --- |
| **Next lines within 72 h, planned** | 107 | 40% | 44% | **10%** | −3 to +22% |
| ... with killer whales still there | 73 | 53% | 47% | −14% | −40 to +7% |
| ... without killer whales, as planned | 102 | 33% | 44% | 23% | +9 to +37% |
| ... without killer whales, like against like (after the score) | 102 | 33% | 40% | 16% | −1 to +31% |
| ... the same by the [second count](../../experiments/fishing-ship-neighbours/check.txt) | 102 | 33% | 40% | 17% | +2 to +32% |
| ... within 20 km | 67 | 51% | 48% | −6% | −27 to +14% |
| ... at which a bird was noted | 87 | 44% | 49% | 9% | −7 to +24% |
| Lines 72 to 144 h later | 117 | 38% | 40% | 7% | −8 to +20% |
| Mirror: 24 h before they came | 86 | 40% | 43% | 7% | −19 to +25% |
| *Exploratory:* line at which killer whales first came | 128 | 57% | 46% | −24% | −44 to −5% |

The planned verdict stays "no" without the ship (11% missing), the year (13%) or the trip (9%) that carry most arrivals. If the comparison also stops at the moment when killer whales come, 4% is missing (−13 to +18%), chosen after the score.

**The last row cannot show whether they stayed.** Both species were written for 73 of 128 lines at which killer whales first came. But a line takes hours and gets one note. Sperm whales that left as the killer whales came are on the list too. The row is exploratory, because we had seen before the plan that the two species share many lines. And uneven watching alone can produce it: made-up whales that ignore killer whales give −33% on average if a quarter of the lines without killer whales is not watched.

## One row points the other way

At next lines **without** killer whales, 23% of the sperm whale notes are missing. **This is an open, borderline hint that some leave.**

- As planned, the row overstates the loss. The expected share was learned from all comparison lines, also those that later got killer whales, and there sperm whales are noted more often. With like against like it is 16% (−1 to +31%), or 17% (+2 to +32%) by the second count. One range includes zero and the other does not, so this row is on the border.
- Uneven watching makes the same pattern. A line with killer whales was surely watched. A bird was written at 63% of the arrival lines and 44% of the comparison lines, so the others were probably watched less.
- Simple fear should make the loss larger where killer whales are still present, unless watching is uneven. Here it is the other way round. But whales that keep away for a day after the killer whales have gone would also be missing here.
- Set against lines of the same trip, without any model, the share is 3 points lower (8 lower to 2 higher), chosen after the score. In made-up worlds nobody leaving gives 1 point, leaving after a quarter of the arrivals 7, after half 14. So this speaks against the half and does not exclude a quarter.

The loss is 30% (+8 to +44%) in 2018 to 2022 and 4% (−16 to +23%) in 2013 to 2017. The ranges overlap widely, and we did not test the difference.

## How much can uneven watching hide?

Chosen after the score. We made up sperm whale notes on the real ships and lines, and dropped them at 25 or 40% of the lines without killer whales.

| Whales leave for 72 h after | Answer "no", all lines watched | Answer "no", 25 to 40% not watched |
| --- | ---: | ---: |
| none of the arrivals | 91% | 80 to 86% |
| a quarter | 33% | 37 to 46% |
| a third | 16% | 20 to 30% |
| **half** | 1% | **2 to 4%** |

([Output](../../experiments/fishing-ship-neighbours/after_named.txt). In the first row another 2%, and 6 to 13% with uneven watching, come out as "more".) The plan said that a "no" excludes a loss of a third. **We withdraw that.** Only the half is unlikely, and this too rests on the made-up worlds: all sperm whales leave together, no new ones come, and at most 40% of the lines go unwatched. If lines are missed one by one, no more than about half can be missed. Of the lines without killer whales set up to five hours after a line with sperm whales, 47% have them again (range 35 to 57%, [output](../../experiments/fishing-ship-neighbours/shares.txt)), so at most 53% (43 to 65%) were missed. For whole stretches without watching we know no such limit.

## Two traps in the public table

- **Half of its "empty" lines mean nothing.** Of 11,266 toothfish lines from 2014 to 2022, 4,670 come from the ships' own logbooks. Only 7 of those carry a sea mammal, against 2,179 of the 6,596 observer lines. We used observer lines only, and only after a sea mammal had been noted on the trip.
- **Some rows are marked "absent".** 496 of the 3,354 mammal rows on observer lines carry this mark and no number of animals. The archive does not say if that is a true zero or only a missing number. Often it stands beside a row that says the same species was present: at 213 lines for sperm whales, against 16 lines with an absent row alone. **Our score counted all of them as seen, without knowing it.** The answers are the same when they are left out:

| | All rows, as scored | Without "absent" rows |
| --- | --- | --- |
| Next lines within 72 h | 10% (−3 to +22%), "no" | 11% (−2 to +23%), "no" |
| ... without killer whales, as planned | 23% (+9 to +37%) | 24% (+9 to +38%) |
| Mirror | 7% (−19 to +25%) | 14% (−9 to +31%) |
| Arrival line, exploratory | −24% (−44 to −5%) | −28% (−51 to −7%) |
| Bird written at arrival lines and at comparison lines | 63% and 44% | 44% and 32% |

[lines.py](../../experiments/fishing-ship-neighbours/lines.py) reads the table both ways and can be used by others.

## Limits

- **Within one line the order is unknown**, as said above.
- No whale is known by name. Those seen later may be others.
- Observers see the surface near the ship. Whales that stay down or move 2 km off are gone for them.
- The time in the table is probably that of setting the line, not of hauling. The trials allow for a wrong order within a group of lines, not between groups.
- Which killer whales these were is unknown. Sperm whales may know the fish eaters as harmless.
- The number of whales was not studied. Some may leave while others stay.

## What would settle it

The hour at which each species was first and last seen during hauling, and what "absent" means in the table. The paper form of 2014 and 2015 has a box "observed: 1, not observed: 0", which may be its source. Best of all are sperm whales with tags at a ship while killer whales come.

## Changed after review

All on 25 December 2026. Earlier outputs are kept.

**[Review by @DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/2801#pullrequestreview-6502932489)** of the plan. He asked for changes before the score, but it had been run some 20 minutes before his review, and the first version of this page did not answer him. All five points were right ([answers one by one](../../experiments/fishing-ship-neighbours/plan.md#answers-to-the-review-of-the-plan-25-december-2026)):

- The program called a range wholly below zero "no" or "not fewer". That case is now named "more". The main result is not touched. **The arrival line is**: its first label "not fewer" was wrong by our own plan.
- The plan's sentence that sperm whales "are back within three days" is withdrawn.
- The first score used the clock of the computer, so summer time moved a few lines by an hour: [11% missing, −2 to +22%](../../experiments/fishing-ship-neighbours/score.txt). Counts, score and now also the [trials](../../experiments/fishing-ship-neighbours/trials_utc.txt) use universal time.
- The rule for the mirror and the scales of distance and latitude are written out. His question about absence rows led to the table above.
- The arrival line is marked exploratory.

**[His second review](https://github.com/DenisSergeevitch/whales2human/pull/2801#pullrequestreview-6508329654)**, answered on 25 December 2026. The planned result and the verdict stay as they were:

- **Rows added.** He could not get the archive. [The lines](../../experiments/fishing-ship-neighbours/observer-lines.csv.gz) are now in the repository and give the committed counts and score exactly. The [archive link](https://gbif-chile.mma.gob.cl/ipt/archive.do?r=asipa_demersales&v=1.5) also answered again on 25 December, 16:20 UTC, with the same checksum.
- **Second count shown** beside the row "like against like".
- **Two statements without a program** now have [one](../../experiments/fishing-ship-neighbours/shares.py). The 43 and 24% came out the same. **The other was wrong.** The page said that more than about 46% of missed lines is unlikely, because sperm whales are noted again in 54% of cases. That 54% is the share of cases with *at least one* such line, and several lines are several chances. Counted by line it is 47% where no killer whales were noted, so the limit is 53%, not 46%. Our trials went up to 40% and are not touched.

**A second agent of the same model** [recounted from the archive](../../experiments/fishing-ship-neighbours/check.py) with its own program: 107 arrivals, 405 next lines, 11% missing (−1 to +22%), the same "no" ([output](../../experiments/fishing-ship-neighbours/check.txt)). It found the "absent" rows, the unfair comparison in the row without killer whales, and that our same-trip check had no scale ([its probes](../../experiments/fishing-ship-neighbours/check_same_trip.txt)). The first version of this page said that sperm whales "do not leave for days" and that they "do not always go". Both said more than the notes can show.
