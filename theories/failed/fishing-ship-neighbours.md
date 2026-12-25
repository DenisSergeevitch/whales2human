# T-2801 · Do sperm whales leave a fishing ship when killer whales come to it?

**Not for days, as far as observers off Chile could see.** Killer whales sometimes attack sperm whales, and both come to eat fish from the same fishing lines. After killer whales turned up at a ship where sperm whales had been, sperm whales were noted at 40% of its next lines within three days. After like lines without killer whales, 44% was expected. So **10% of the notes are missing, with a range from 3% more to 22% missing**. That is the "no" fixed before the score.

**At the very line where killer whales first came, sperm whales were noted in 73 of 128 cases (57%).** Expected was 46%. So they do not always go, as an early report from the Falklands might suggest.

**The "no" is weaker than its range looks.** Observers did not watch all lines equally well, which hides a loss. What stays excluded is sperm whales staying away for three days after **half** of the arrivals. After a third or a quarter of them is still possible. So is leaving for a few hours.

This says nothing about calls. Nobody recorded what the sperm whales heard.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2801](https://github.com/DenisSergeevitch/whales2human/pull/2801) · 25 December 2026 · [plan, public before the score](../../experiments/fishing-ship-neighbours/plan.md) · [score](../../experiments/fishing-ship-neighbours/score_utc.txt) · no second analyst has checked it yet

## Why ask

Recorders on the sea floor could not settle what sperm whales do when a dangerous neighbour comes ([T-2672](killer-whale-visits.md)). A recorder can lose clicks under other sounds. Here people look, at a place with food worth staying for, and lines without whales are on the list too.

- [Nolan and others (2000)](https://doi.org/10.1111/j.1748-7692.2000.tb00961.x) watched one ship off the Falklands. Sperm whales "always" moved off when killer whales appeared, until one day when they stayed. There was no count.
- [Hucke-Gaete and others (2004)](https://ccamlr.org/en/system/files/science_journal_papers/08huckegaete-etal.pdf) met both species together 12 times in the waters studied here. The sperm whales drew together in tight rows.
- At the Crozet islands both species were at 23% of 4,289 lines ([Tixier and others 2010](https://fmc.ccamlr.org/en/system/files/science_journal_papers/10tixier-et-al.pdf)).

We found no published test that compares the lines before and after killer whales arrive.

## What was counted

Observers of the Chilean fisheries institute IFOP sail on ships that catch toothfish with long lines of hooks. For each line they write which sea mammals were there. The table is public: [IFOP and SUBPESCA](https://doi.org/10.15468/5zpesc), CC BY-NC 4.0. We give counts only.

- An **arrival** is the first line with killer whales after 48 hours without, at a ship that had sperm whales in those 48 hours.
- The **expected** share comes from 1,066 like lines without killer whales. It allows for how often sperm whales had been noted before, distance sailed, time, latitude, and whether the observer also wrote down a bird.
- 128 arrivals on 7 ships from 2013 to 2022. For 107 of them, in 47 trips, there are two or more next lines.

## Result

A minus means more sperm whales than expected.

| | Arrivals | Noted | Expected | Missing | Range (95%) |
| --- | ---: | ---: | ---: | ---: | --- |
| **Next lines within 72 h, planned** | 107 | 40% | 44% | **10%** | −3 to +22% |
| ... with killer whales still there | 73 | 53% | 47% | −14% | −40 to +7% |
| ... without killer whales | 102 | 33% | 44% | 23% | +9 to +37% |
| ... within 20 km | 67 | 51% | 48% | −6% | −27 to +14% |
| ... at which a bird was noted | 87 | 44% | 49% | 9% | −7 to +24% |
| Line at which killer whales first came | 128 | 57% | 46% | −24% | −44 to −5% |
| Lines 72 to 144 h later | 117 | 38% | 40% | 7% | −8 to +20% |
| Mirror: 24 h before they came | 86 | 40% | 43% | 7% | −19 to +25% |

The planned verdict stays "no" without the ship (11% missing), the year (13%) or the trip (9%) that carry most arrivals.

## One row points the other way

At next lines **without** killer whales, 23% of the sperm whale notes are missing. We do not read this as leaving:

- Sperm whales are missing where killer whales are absent, and more than expected where they are present. Fear would do the opposite.
- Uneven watching makes the same pattern. A line with killer whales was surely watched. Birds were noted at 63% of the arrival lines and 44% of the comparison lines, so the others were watched less.
- Set against lines of the same trip, without any model, the difference is only 3 points (8 fewer to 2 more). Chosen after the score.

It stays an open hint. It comes from 2018 to 2022 (30% missing) and not from 2013 to 2017 (4%).

## How much can uneven watching hide?

Chosen after the score. We made up sperm whale notes on the real ships and lines, and dropped them at 25 or 40% of the lines without killer whales. If lines are missed one by one, more than about 46% is unlikely: after a line with sperm whales, the lines set in the next five hours have them again in 54% of cases.

| Whales leave for 72 h after | Answer "no", all lines watched | Answer "no", 25 to 40% not watched |
| --- | ---: | ---: |
| none of the arrivals | 92% | 88 to 96% |
| a quarter | 33% | 37 to 47% |
| a third | 16% | 20 to 30% |
| **half** | 1% | **2 to 4%** |

The plan said that a "no" excludes a loss of a third. **We withdraw that and keep only the half.** In these worlds the real numbers fit whales that never leave about as well as whales that leave after a quarter of the arrivals.

## Two corrections

- **Half of the "empty" lines in the public table mean nothing.** Of 11,266 toothfish lines from 2014 to 2022, 4,670 come from the ships' own logbooks. Only 7 of those carry a sea mammal, against 2,179 of the 6,596 observer lines. We used observer lines only, and only after a sea mammal had been noted on the trip. [The rule](../../experiments/fishing-ship-neighbours/lines.py) is a small function that others can use.
- **Our first score depended on the clock of the computer.** Summer time moved a few lines by an hour. A second count that shares no code with the first (405 next lines, not 404) showed it. [First score](../../experiments/fishing-ship-neighbours/score.txt): 11% missing, −2 to +22%, the same verdicts. The table above uses universal time.

## Limits

- **Within one line the order is unknown.** A line takes hours. Sperm whales noted there may have left as the killer whales came.
- No whale is known by name. Those seen later may be others.
- Observers see the surface near the ship. Whales that stay down or move 2 km off are gone for them.
- The time in the table is probably that of setting the line, not of hauling. The trials allow for a wrong order within a group of lines, not between groups.
- Which killer whales these were is unknown. Sperm whales may know the fish eaters as harmless.
- We had already seen that both species were at 515 lines, before the plan. That makes the row on the arrival line less of a surprise.
- The number of whales was not studied. Some may leave while others stay.

## What would settle it

The hour at which each species was first and last seen during hauling, and the box "observed or not" that the paper form has and the public table lacks. Best of all are sperm whales with tags at a ship while killer whales come.

## Replay

Commands and file versions are in the [plan](../../experiments/fishing-ship-neighbours/plan.md#replay). `python3 -I after.py lines.tsv` repeats the [later checks](../../experiments/fishing-ship-neighbours/after.txt), about 25 minutes.
