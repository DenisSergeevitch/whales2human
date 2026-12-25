# Plan: do sperm whales leave a fishing ship when killer whales come to it?

Owner: @NikitaZhidkov, with Claude Code. Written on 25 December 2026, before the notes on sperm whales after a killer whale arrival were counted.

## Question

Ships off southern Chile catch toothfish on long lines with hooks. Sperm whales and killer whales come to eat from the lines. A state observer on board writes for each line which sea mammals were there. **After killer whales first turn up at a ship where sperm whales had been, are sperm whales noted at fewer of its next lines than after like lines without killer whales?**

Killer whales attack sperm whales. If sperm whales stay at the same ship, a neighbour that can be dangerous does not drive them from good food. If they go, this is the size of a reaction to another animal, which this project has not yet measured in wild sperm whales with people looking on.

This is about the presence of a neighbour, not about a sound. No call was recorded, so nothing here can show what the sperm whales noticed.

## Closest results

- **Print.** [Nolan, Liddle and Elliot 2000](https://doi.org/10.1111/j.1748-7692.2000.tb00961.x), one ship off the Falklands in November 1995: sperm whales "always" moved off when killer whales appeared, until one day when they stayed. No count, no comparison. [Hucke-Gaete, Moreno and Arata 2004](https://ccamlr.org/en/system/files/science_journal_papers/08huckegaete-etal.pdf), the same waters as here: 12 meetings, sperm whales drew together in tight rows. [Tixier and others 2010](https://fmc.ccamlr.org/en/system/files/science_journal_papers/10tixier-et-al.pdf), Crozet: both species at 23% of 4,289 lines. We found no test of the lines before and after an arrival.
- **Here.** T-2672 (recorder off Alaska, 7% of the clicking missing after killer whales, −11 to +24%, undecided) and T-2752 (pilot whales, 12%, not shown). A recorder can lose clicks under other sounds (T-2760). This plan shares no animal, place or method with them.
- T-2692 and T-2624 used an Alaskan survey ship, not observers.

## Data

IFOP (Instituto de Fomento Pesquero) and SUBPESCA, Chile: "Biodiversidad asociada a principales pesquerías de recursos demersales", https://doi.org/10.15468/5zpesc, archive version 1.5 of 22 December 2025, 94,049,953 bytes, SHA-256 `251c84804d99b98b2a6f2d1b1cc9106ddc608f987abbf788a72457725d6ce3dd`, licence CC BY-NC 4.0. We publish counts only: no rows, no ship codes.

What observers were told to note: the logbook form of 2014 and 2015 is printed in [Céspedes and others 2016](https://analesdelinstitutodelapatagonia.cl/index.php/analespatagonia/article/download/811/710/1083), figure 8. For each line it asks for every mammal species in a row of its own, with the kind of contact and the largest number seen, and whether mammals were there at setting and at hauling. So both species can be written for one line. It also has a box "observed: 1, not observed: 0", which the public table does not carry.

**The rule on empty lines** (`watched` in [lines.py](lines.py), free for other studies of this table):

1. Only the fishery `Pesq.Dem.S-A  Esp.Bacalao`, the IFOP observers. The other toothfish set, `Sernap DemSur Austral Bacalao`, is the ship's own logbook. Of its 4,670 lines from 2014 to 2022 only 7 carry a mammal. An empty line there means nothing. An earlier count for this question mixed the two.
2. A trip is a run of lines of one ship without a gap of over 7 days.
3. A line without whales counts as "none seen" only if a sea mammal of any species was written at an **earlier** line of the same trip.
4. Birds do not count as a sign. Four trips have 340 lines, 189 with birds, and no mammal at all.

7,862 lines in 134 trips, 5,276 of them watched. Sperm whales at 1,521 lines, killer whales at 1,129.

**The time of a line is probably the time it was set, not hauled.** Nothing in the archive says so. But lines follow each other by 1 to 3 hours, 16 km apart, too fast for hauling. Lines set in one go may be hauled in another order. The trials below reverse half of these runs.

## Who qualifies

- **Index line:** a watched line with two or more lines of the same ship in the 48 h before it, sperm whales at one or more of those, killer whales at none.
- **Arrival:** an index line with killer whales. **Comparison:** an index line without. It may get killer whales later, since leaving those out would use the future.
- **Next lines:** the lines of that trip in the 72 h after the index line, the index line itself not included. Two or more are needed.

| | Arrivals | Comparison |
| --- | ---: | ---: |
| Index lines | 128 | 1,067 |
| With two or more next lines | **107** in 47 trips, 7 ships | 968 in 58 trips |
| Next lines | 404 | 4,345 |
| ... without killer whales | 281 | 3,700 |
| ... within 20 km of the index line | 106 | 1,558 |

The claim is about arrivals at ships with sperm whales. That is 128 of 268 arrivals with a watched past (48%).

## Score

For every next line, the chance of sperm whales is learned from the comparison lines only (logistic regression, ridge 1, each index line weighs 1). It uses: sperm whales at the last line before the index line; their share over the 48 h; their share on the trip so far (four lines at 0.28 added); number of lines in the 48 h (log); days since the index line; distance from it (log); latitude south and north of 54° S; and whether the observer wrote a bird at that line. The bird is there because 63% of arrival lines have one and 44% of comparison lines: lines with killer whales are better watched.

**Missing share** = 1 − (seen / expected), each arrival counts once. The 95% range comes from drawing whole trips 2,000 times, with the regression fitted anew.

| Part | What it separates |
| --- | --- |
| All next lines (main) | Fewer sperm whales or not |
| Next lines **without** killer whales | An observer who writes only the more exciting species misses sperm whales only while killer whales are there |
| Next lines within 20 km | The ship moves off and leaves the sperm whales behind. Distance is also in the regression |
| Next lines with a bird note | Badly watched lines |
| Arrival line itself | What happens while they are there |
| Lines 72 to 144 h after | Do they come back |
| **Mirror:** the 24 h before the arrival, judged from the 48 h before those | A drop that begins before the killer whales come is no answer to them |

## Verdict

- **YES**, they leave: the 95% range of the main missing share is above 0, **and** the 95% one-sided limit for lines without killer whales is above 0, **and** the mirror's 95% range is not above 0.
- **FEWER, CAUSE OPEN:** the main range is above 0 and one of the others fails.
- **NO:** the main range includes 0 and ends below 0.35. This excludes a loss of a third or more, not a small one.
- **UNDECIDED:** anything else.

For the arrival line alone: FEWER if its range is above 0, NOT FEWER if it includes 0 and ends below 0.35, else UNDECIDED. Read together:

- Main NO and arrival line FEWER: sperm whales are noted less while killer whales are there and are back within three days. Leaving and not being written cannot be told apart.
- Main NO and arrival line NOT FEWER: no sign that they leave at all.

Also reported: the result without the ship, the year and the trip that carry most arrivals.

## What could this study detect?

Trials on made-up sperm whale notes ([trials.txt](trials.txt), 200 each). Ships, lines, places, birds and killer whale notes are the real ones. Every trip keeps its own level, taken from lines more than 48 h from any killer whale. Whales linger in time and place about as much as on those lines.

| Made-up world | YES | FEWER, CAUSE OPEN | NO | UNDECIDED | Arrival line FEWER |
| --- | ---: | ---: | ---: | ---: | ---: |
| No link, three kinds of lingering | 0 to 4% | 1 to 2% | 96 to 98% | 0% | 2 to 3% |
| Artefact: sperm whales not written at half of the killer whale lines | 0% | 15% | 79% | 6% | 98% |
| Artefact: never written there | 0% | 56% | 30% | 14% | 100% |
| Artefact: gaps in the notes, 30% of runs of about 7 lines | 0% | 0% | 100% | 0% | 0% |
| Artefact: 40% of notes lost at lines without birds and killer whales | 2% | 0% | 97% | 1% | 0% |
| **At half of the arrivals they leave for 72 h** | **84%** | 14% | 0% | 2% | 99% |
| At a third | 60% | 17% | 10% | 14% | 82% |
| At a quarter | 41% | 13% | 34% | 12% | 62% |
| At half they leave until the killer whales go | 4% | 25% | 56% | 14% | 100% |
| At all they leave until the killer whales go | 12% | 74% | 2% | 12% | 100% |
| At half they leave for 24 h | 5% | 14% | 73% | 8% | 99% |
| At all they leave for 24 h | 12% | 44% | 30% | 13% | 100% |

So the test almost never misses a halving over three days (98% fewer, no false NO). It finds a loss of a third in 77% and calls it NO in 10%. **It cannot tell a short absence from an observer who writes only one species.** Both reach YES rarely, and we will not read FEWER, CAUSE OPEN as leaving. Two artefacts work the other way: gaps and badly watched lines hide 3 to 8 points of a loss over the next lines and 11 to 19 at the arrival line.

## What was already seen

- An earlier count of this table, made while looking for a question, showed whales by line in all toothfish sets: sperm whales only at 1,072, killer whales only at 704, both at 515. **So we knew that sperm whales stand at about four in ten killer whale lines.** That bears on the arrival line, less on the main score.
- How often sperm whales are noted again at later lines, only on lines more than 48 h from any killer whale. It set the made-up worlds.
- How many arrivals, lines and birds there are.
- **Not seen:** sperm whales at, after or before an arrival, against the comparison.

## Limits fixed in advance

No whale is known by name, so "sperm whales again" may be others. Observers see the surface near the ship: whales that stay down or 2 km off are gone for them. Times are of setting. Ships with observers are few, 7 with arrivals. Killer whales are of unknown kind, and those that take fish may be known to sperm whales as harmless. No cause is tested: fewer sperm whales could also mean that the killer whales had emptied the line.

## Replay

```sh
python3 -I lines.py dwca-asipa_demersales-v1.5.zip lines.tsv   # local table, SHA-256 dc81487503338b3efbec09d2acccad1644ab317d2051979ab2094affe93bcb43
python3 -I stay.py count lines.tsv
python3 -I stay.py trial lines.tsv 200                         # about 20 minutes
python3 -I stay.py score lines.tsv
```

Python 3 with numpy.

## Notes after the score, 25 December 2026

- The program read local time, so summer time shifted some lines by an hour. `lines.py`, `stay.py` and `counts_utc.txt` now use universal time. `score.txt` and `counts.txt` are the first output, `score_utc.txt` the corrected one. The verdicts are the same: 107 arrivals, 405 next lines instead of 404, 10% missing (−3 to +22%) instead of 11% (−2 to +22%). `trials.txt` was made with local time.
- The sentence "This excludes a loss of a third or more" under NO is withdrawn. Lines without killer whales are watched less well. With 25 to 40% of them unwatched, whales that leave after a third of the arrivals get a NO in 20 to 30% of trials, and after half in 2 to 4% (`after.txt`, chosen after the score).

## Answers to the review of the plan, 25 December 2026

[@DenisSergeevitch reviewed the plan](https://github.com/DenisSergeevitch/whales2human/pull/2801#pullrequestreview-6502932489) at 01:38 UTC and asked for these points in a dated note before the score. **The score had already been run, at about 01:16 UTC by the time of its file.** The result was pushed at 02:00 UTC without an answer to the review. So these notes come after the score. The text above is left as it was.

1. **A range wholly below 0.** The plan's NO needs a range that includes 0, and so does NOT FEWER. The program printed both also for a range wholly below 0. This case is now called **MORE** (more sperm whales than expected). For the main score it did not occur (−0.03 to +0.22). **For the arrival line it did** (−0.44 to −0.05): the printed NOT FEWER was wrong by the plan, whose words give UNDECIDED, and with the new name it is MORE. An upper end just under 0.35 does not exclude a loss of a third (0.33). The sentence that a NO does so is withdrawn, as noted above.
2. **"Are back within three days"** is withdrawn. Main NO with arrival line FEWER would not show a return. That case did not occur. And YES would have meant fewer notes of sperm whales, not that they left.
3. **Clock.** Counts, score and trials now use universal time: `counts_utc.txt`, `score_utc.txt` and `trials_utc.txt`. `counts.txt`, `score.txt` and `trials.txt` are the first ones, in local time. `score_utc.txt` and `after.txt` were printed before MORE had a name. `score_named.txt` and `after_named.txt` are the same runs with it. In universal time no figure of the trial table above moves by more than 2 points, apart from MORE, which takes 2% of the worlds without a link and 10% of those with gaps in the notes out of NO. Leaving for 72 h after a half, a third and a quarter of the arrivals gives YES in 82, 60 and 40% and NO in 0, 9 and 34%.
4. **Rules that were missing in the text.**
   - *Mirror.* An arrival or comparison line counts if the ship had no killer whales in the 72 h before it, one or more lines 24 to 72 h before it with sperm whales at one or more of them, and one or more lines in the last 24 h. Those last lines are judged. The line before the gap (the last one more than 24 h before) takes the place of the index line: distance and days are measured from it, and the past is the lines 24 to 72 h before.
   - *Scales in the regression.* Distance: log(1 + km / 20). Latitude: degrees south of 54° S, and degrees north of 54° S divided by 4. Number of lines in the 48 h: natural log. The share on the trip: log(p / (1 − p)).
   - *The 48 h before.* The lines in this window need not be "watched" themselves. Only the index line must be.
   - *Absence rows.* No row has the number 0. But 496 of the 3,354 mammal rows and 5,213 of the 16,023 bird rows on observer lines are marked `occurrenceStatus = absent`, with no number, and `lines.py` read an empty number as one animal. The archive does not explain the mark. `score_present.txt` leaves these rows out. The statement above that the public table has nothing like the box "observed: 1, not observed: 0" may be wrong for that reason.
5. **Already seen.** The arrival line is exploratory, because we knew that sperm whales stand at about four in ten killer whale lines.

The archive: [version 1.5, direct link](https://gbif-chile.mma.gob.cl/ipt/archive.do?r=asipa_demersales&v=1.5). The link to Hucke-Gaete and others above no longer opens, [this one does](https://fmc.ccamlr.org/en/system/files/science_journal_papers/08huckegaete-etal.pdf). That paper also tested if the two species come to the same hauls (chi-square 2.72, p = 0.099, sperm whales more often where killer whales were not). The plan should have said so.

## Rows added, 25 December 2026

"We publish counts only: no rows, no ship codes", as said under "Data", no longer holds. @DenisSergeevitch asked for the decisive rows, because he could not reach the archive. [observer-lines.csv.gz](observer-lines.csv.gz) has all 7,862 observer lines, because the rule on empty lines looks at whole trips. It carries the credit and the licence, CC BY-NC 4.0. Ships have letters instead of codes. Rules, program and score are unchanged.
