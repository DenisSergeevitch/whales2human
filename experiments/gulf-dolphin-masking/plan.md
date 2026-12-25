# Does the Gulf of Mexico list lose sperm whales too while dolphins click?

Plan of 25 December 2026, @NikitaZhidkov with Claude Code (Claude Opus 5.6). Pushed before the score.

## Question

A recorder on the sea floor hears clicks. A program sorts them and writes a list: in these five minutes a sperm whale, in those none. [T-2760](https://github.com/DenisSergeevitch/whales2human/pull/2760) found that in a list from the Atlantic **31% (28 to 33%)** of the sperm whale entries are missing while dolphins click, and that they are back minutes later. It ends with "the number belongs to this table, other tables need their own check".

The other big list comes from the Gulf of Mexico, and more pages here read it ([below](#who-reads-this-list)). **Is the same share lost there?** If yes, part of what those pages call silence may be dolphins. If no, they are cleared of this fault.

**Closest results.** T-2760 is the parent. Its rule and program are used unchanged on other recorders, other years, another sea and lists made in another way. In print, [Frasier (2021)](https://doi.org/10.1371/journal.pcbi.1009613) and [Frasier and others (2024)](https://doi.org/10.1038/s43247-024-01920-8) describe the fault. We know of no published size for sperm whales in the Gulf.

## The two lists, and how each can lose a whale

| | Sperm whales | Dolphins |
| --- | --- | --- |
| Source | Hildebrand 2019, [GRIIDC R4.x267.180:0012](https://doi.org/10.7266/n7-qbmn-tq98), [S397G](../../SOURCES.md#s397g-gulf-click-classes) | Hildebrand, Frasier and Wiggins 2021, [GRIIDC R6.x805.000:0016](https://doi.org/10.7266/n7-r2jy-s126) |
| Terms, read on both pages on 25 December | CC0 | CC0 |
| What it holds | clicks per 5 minutes, zeros written out, seconds kept | clicks per 5 minutes of *Stenella* (small dolphins), Risso's dolphins, pilot whales (at MC only) |
| How made | one click at a time, by loudness, pitch and shape, then by eye | clicks grouped, each group named by a trained network, then by eye |

Both list the same recordings at three deep recorders, Mississippi Canyon (MC), Green Canyon (GC) and Dry Tortugas (DT), May 2010 to May 2017, in universal time. Checksums: [inputs.sha256](inputs.sha256).

A scout's note says: these are two separate analyses, so a name taken by one kind cannot take the piece from the other. **Read closely, that is only half true.**

- **The sperm whale list has its own ways to go deaf.** Its makers print them ([supplement of Solsona-Berga and others 2020](https://doi.org/10.1371/journal.pcbi.1007598)). Clicks less than 30 ms apart are merged. Clicks that look like dolphins are thrown out. And "if more than 85 % of the clicks were discarded in the audio file", the whole section is thrown out as a "false positive source (e.g. ship noise, seismic surveys, delphinid, and beaked whale)". Clicks more than 5 seconds from the next are thrown out. A person removes what is left of others.
- **The dolphin list can lose dolphins when sperm whales click.** A program of this family gives each group of clicks one name, and sperm whale is one of its names. Then dolphin pieces have fewer whales, and the quiet gaps between them more, with no fault in the sperm whale list.

## What each answer would mean

| What happens | Loss in dolphin pieces | With more dolphin clicks | Quiet pieces inside a visit |
| --- | --- | --- | --- |
| Only the naming program of the Atlantic is at fault | none | | as usual |
| The sperm whale program of the Gulf goes deaf, by the rules above | yes | much larger. With under 200 dolphin clicks small | as usual |
| Dolphin sound covers whale sound | yes | larger | as usual |
| The dolphin list loses its name to the whale | yes | about even | **more** whales than usual |
| Whales pause while dolphins click, piece by piece | yes | no need for it | as usual |
| Whales fall silent for the whole visit, or dolphins come in their breaks | yes | even | **fewer**, as in dolphin pieces |

- **The same loss** would speak against "the Atlantic's naming program alone". It would not name the cause.
- **A smaller loss** fits a part from each.
- **No loss** would leave the Atlantic program as the likeliest cause there, and speak against covering sound and pausing whales as a general rule. It would not exclude them for Atlantic dolphins.

**What the test cannot part:** a deaf program from covering sound, and both from whales that pause more often the more dolphins click.

**My forecast:** a loss that grows with dolphin clicks. If the 85% rule worked on the counts as listed, 41% of the entries would go, 24% with few dolphin clicks and 91% with many. If only one dolphin click in five reaches that program (it asks for louder clicks), 21%, 7% and 69% ([trials](results/trials.txt)).

## Where the Gulf tables force a choice

All made before any sperm whale entry during or after a visit was read.

| Matter | Atlantic | Here |
| --- | --- | --- |
| Time grid | full five minutes | Sperm whales the same. Dolphin entries begin up to 5 seconds off: nearest full five minutes. No two fall together |
| Recorded | the table has a number | The sperm whale list has the piece, with at least 299 of 300 seconds kept (as in [T-2752](https://github.com/DenisSergeevitch/whales2human/pull/2752)), and the piece lies wholly inside the stated recording of every dolphin list of that recorder. 2 to 3% of the listed pieces are cut short, and 2 to 6% of recorded time is not listed (ships). Both are about as common with dolphins as without |
| Dolphins | common dolphin, two Risso's types, pilot whale | *Stenella*, Risso's dolphin and, at MC, pilot whale, clicks added up |
| Lists that are missing | none | Green Canyon has no Risso's file for recordings 2 and 4. These two are left out |
| "Whale heard" | count above 0. The smallest count is 17 to 50 | Count above 0. The smallest count is 1. The same with 50 or more is printed beside it |
| Recorders | 11 | 3 |
| Weeks | from 1 May 2016 | from 1 May 2010 |

## Rules taken over unchanged

[masking.py](masking.py) is T-2760's program, byte for byte (commit `ef0d5d245`). In words:

- **Visit.** Pieces with dolphin clicks, no more than 12 pieces (1 h) from one to the next, at most 36 pieces from first to last. Every piece from 12 before to 12 after is recorded.
- **Just before and after.** Pieces 2 to 7 before the first and after the last dolphin piece.
- **Usual days.** Same recorder and clock time on the nearest 10 days, up to 30 days away, the whole window recorded and without dolphins. At least 3, or the visit is left out.
- **Loss.** 1 − (dolphin pieces with whales / the number expected from just before and after), divided by the same ratio on the usual days. Visits without whales stay in.
- **Dolphin clicks in a piece:** under 200, 200 to 999, 1,000 or more.
- **Step test, first quiet piece, the hour after against the hour before:** as there.
- **Range.** 95%, whole calendar weeks drawn again 2,000 times, all recorders together.
- T-2760's own two answers ("machine-like", "small", "company", "undecided", and "same after" or "fewer after") are printed as they come.

## The answer

In this order, by the loss over all dolphin pieces:

| Answer | Condition |
| --- | --- |
| company | loss −.10 or lower, range below 0: more whales while dolphins click |
| **does not repeat** | the range ends below .10 |
| **repeats, but smaller** | loss .10 or more, range above 0, at least .05 without any one recorder, and the range ends below .284, the lower end in the Atlantic |
| **repeats** | the same, and the range begins at .154 or higher: at least half the Atlantic loss. If it begins above .333, the upper end there, the page says "larger" |
| cannot tell | otherwise |

**Sign of the loss,** read only if there is one, in this order:

| Sign | Condition | Points to |
| --- | --- | --- |
| whole visit | quiet pieces inside visits lose at least half as much, range above 0 | whales silent through the visit, or dolphins that come in their breaks |
| names | quiet pieces inside visits have at least 5% *more* whales, range below 0 | the dolphin list loses its name. Then the number to use is the loss over all pieces of the visits |
| dose | loss with 1,000 or more dolphin clicks at least .05 above that with under 200, range above 0 | a deaf program or covering sound. Whales that pause more under more dolphins look the same |
| flat | none of these | nothing speaks for the program |

**Printed beside it, no vote:** each recorder, **all without MC** (MC holds most sperm whales), each dolphin kind, all pieces of the visits, whale counts of 50 or more.

## Counts before the score

[results/table.txt](results/table.txt), [results/count.txt](results/count.txt)

| | All | MC | GC | DT |
| --- | ---: | ---: | ---: | ---: |
| Days with all lists | 4,449 | 1,646 | 1,285 | 1,518 |
| **Scored visits** | **5,842** in 301 weeks | 2,549 | 1,137 | 2,156 |
| with a sperm whale in the hour before | 1,968 (34%) | 1,408 | 288 | 272 |
| Dolphin pieces in them | 45,561 | 21,304 | 7,506 | 16,751 |
| Share of all pieces with sperm whales, whole list | | 38% | 13% | 5% |

There are 9,056 visits. Left out: 2,641 not fully recorded, 536 over 3 hours, 37 with fewer than 3 usual days. Dolphin pieces with under 200 clicks: 33,029, 200 to 999: 8,912, 1,000 or more: 3,620. The step test has only 597 pairs (4,180 in the Atlantic), so it will be weak and does not decide here.

## Already seen

Structure, times of dolphins, the share of pieces with sperm whales over the whole list, the hour before visits, and sperm whales on days without dolphins (for the made-up visits). A scout saw the same. T-2752, T-2706 and [T-2798](https://github.com/DenisSergeevitch/whales2human/pull/2798) scored hours *after* visits of these dolphins from this list and saw no change after small dolphins or Risso's dolphins. So the second answer of T-2760 (after against before) is **not new** here. [T-2802](https://github.com/DenisSergeevitch/whales2human/pull/2802) names a check with dolphins in raw sound of other recorders. I saw that sentence with its numbers covered. **Nobody here has printed sperm whales during dolphin clicks from this list, as far as a search shows.**

## Would the test see it, and can it be fooled?

[results/trials.txt](results/trials.txt), 200 made-up sets a row, seed 11. Real visits are moved to days without dolphins within 60 days, at the same clock time. The sperm whale entries there stay as they are. Then a loss is planted.

| Planted | Answer | True loss | Loss found | Under 200 clicks / 1,000 or more | Quiet pieces inside | Sign |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| nothing happens | **does not repeat 200** | .00 | .00 | .00 / .00 | .00 | |
| nothing, whole weeks of visits move together | **does not repeat 200** | .00 | .00 | .00 / −.01 | .00 | |
| nothing, both like the same days | does not repeat 200 | .00 | −.01 | −.01 / −.01 | .00 | |
| nothing, dolphins come as whales fade | does not repeat 200 | .00 | −.01 | .00 / −.02 | .01 | |
| **nothing, dolphins come in the whales' breaks** | **smaller 200** | .00 | **.18** | .18 / .15 | .20 | whole visit 200 |
| whales take the dolphin name in 16% of pieces | does not repeat 199, cannot tell 1 | .00 | .05 | .05 / .04 | −.08 | |
| **whales take the dolphin name in 40%** | **smaller 200** | .00 | **.14** | .14 / .13 | −.15 | names 200 |
| losses of the Atlantic, by dolphin clicks | repeats 200 | .29 | .29 | .27 / .41 | .00 | dose 200 |
| every dolphin piece alike, 31% | repeats 200 | .31 | .31 | .31 / .31 | .00 | flat 199, dose 1 |
| alike, 20% | smaller 200 | .20 | .20 | .20 / .20 | .00 | flat 196, dose 3, names 1 |
| alike, 15% | smaller 200 | .15 | .15 | .15 / .14 | .00 | flat 198, names 2 |
| alike, 10% | smaller 97, cannot tell 96, does not repeat 7 | .10 | .10 | .10 / .10 | .00 | flat 195 |
| alike, 5% | does not repeat 200 | .05 | .05 | .05 / .05 | .00 | |
| 85% rule, all listed dolphin clicks count | repeats 200 | .42 | .41 | .24 / .91 | .00 | dose 200 |
| 85% rule, one dolphin click in five counts | smaller 200 | .21 | .21 | .07 / .69 | .00 | dose 199, names 1 |
| whales silent during 31% of the visits | repeats 200 | .31 | .31 | .31 / .30 | .31 | whole visit 200 |
| whales leave in 30% of visits | does not repeat 200 | .13 | −.02 | −.02 / −.03 | .00 | |

- **No false alarm in 800 sets** in which nothing links whales and dolphins, or both only like the same days or fade in turn. In the second row the visits of a week move together, so bunches stay bunches ([T-2798](https://github.com/DenisSergeevitch/whales2human/pull/2798) showed why this matters).
- **Two worlds without any fault in the whale list always give "smaller":** dolphins that come in the whales' breaks, and a dolphin list that loses its name to whales. That is why the sign is part of the answer. It names both in all sets.
- **The range is about ±.02.** The Atlantic loss would be found every time. A loss of .10 is the limit and comes out either way. "Does not repeat" does not exclude a loss of .05 and hides whales that leave and stay away.
- With T-2760's own four answers, equal losses in all pieces come out as "undecided" here, since the step test has too few pairs. Hence the new answers above.

## Who reads this list

Found by a fixed search on 25 December: `S397G`, `s397g`, `R4.x267` or `R6.x805` in theories, discoveries, experiments and tools on the main branch and on the contributor's research branches, and the search of GitHub for pull requests with `S397G` or `R4.x267.180`. Other people's open branches were not searched in full.

| Page | What it takes from the list | In the second step? |
| --- | --- | --- |
| [T-2752](https://github.com/DenisSergeevitch/whales2human/pull/2752), open | sperm whales after pilot whales | yes |
| [T-2706](https://github.com/DenisSergeevitch/whales2human/pull/2706), open | after ships, MC 2015 and 2016 | yes |
| [T-2164](../../theories/failed/gulf-males.md) | females before and after a large whale | yes |
| [T-2732](../../theories/failed/gulf-calendar.md) | weekends, storms, lightning | yes, the weekend and storm vote |
| [T-397](../../theories/failed/gulf-presence.md), [T-1665](../gulf-visits/README.md) | size labels of pieces that hold clicks | no: they do not count silence |
| [T-2798](https://github.com/DenisSergeevitch/whales2human/pull/2798), open | the programs of T-2752 and T-2706 | no: follows from these two |
| [T-2802](https://github.com/DenisSergeevitch/whales2human/pull/2802), open | first seen here, tested in raw sound of other recorders, with its own check for dolphins | no |
| [T-2808](https://github.com/DenisSergeevitch/whales2human/pull/2808), open | names its clock | no |

## Second step

**Only if the answer is "repeats" or "repeats, but smaller".** `gulf.py blank` writes the sperm whale archive again. Every piece with listed dolphins, the three before and the one after (T-2760's advice) get no recording time and no clicks. The four pages marked "yes" are run by their own commands on it.

- T-2164 asks for 95% of each day recorded. Without the dolphin pieces too few days pass, so it is run with 75%, on the full and on the cut archive alike.
- **Control.** Cutting data moves numbers by itself. So the same dolphin pattern is moved by 35, 70, 105, 140 and 175 days, cut out, and the pages are run again.
- **A verdict moves** if the page's own answer changes on the cut archive and in at most one of the five controls.
- Dated notes go only on this contributor's own merged pages. Others are named here in neutral words.

If the answer is "does not repeat", the pages are cleared of this fault and nothing is run.

## What it cannot show

- The cause, without the sound.
- Losses within a piece that keeps its entry.
- Dolphins that neither list names, and visits over 3 hours.
- Whether a whale that clicks steadily near by is ever lost. The number is an average over near and far whales.

## The table in this folder

*(Taken out after the review, see the [notes](#notes-after-the-score-25-december-2026).)* `gulf-5min.csv.xz` (679 kB) holds, for each recorder, day and kind, the 288 click counts, empty where not recorded. It was made from the two CC0 archives by `gulf.py table`. So counts, trials and score can be repeated from this folder alone, without the 50 MB of downloads. Size labels, seconds kept and all other kinds are not in it.

## Commands

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -I gulf.py count gulf-5min.csv.xz
python3 -I gulf.py trials gulf-5min.csv.xz 200 11
python3 -I gulf.py score gulf-5min.csv.xz
python3 -I gulf.py table R4.x267.180.0012.zip R6.x805.000.0016.zip gulf-5min.csv.xz     # only to make the table again
```

## Notes after the score, 25 December 2026

- Rules and program were not changed. The score was run once with the program of commit `2516def44`. Result: [T-2833](../../theories/failed/gulf-dolphin-masking.md).
- "Clicks grouped, each group named by a trained network" is taken from other papers of the same group. The readme of the dolphin list says only "a combination of automated methods and manual review".
- The answer is "does not repeat", so the second step was not run.
- **The table is no longer in this folder.** The section [above](#the-table-in-this-folder) says that `gulf-5min.csv.xz` is here. It was, up to commit `0204a537b`. This project keeps data sets out of the repository, so it was taken out after the review. The `table` command makes it again from the two open archives, with the checksum in [inputs.sha256](inputs.sha256). Nothing in the score depends on this.
- After the review the page also gives the losses by recorder *and* dolphin clicks. That split was not planned. See [recheck.py](recheck.py) and [its output](results/recheck.txt).
