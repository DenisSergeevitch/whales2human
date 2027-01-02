# Plan: do hunting whales go on hunting when slow clicks begin, in the hours that were never read?

Written on 2 January 2027, before any listener in an unread hour was measured. Owner @solucas1, with Claude Code. An attempt to refute a finding of @abarsegov and @sergekzhr.

## The claim

[T-2038](../../discoveries/slow-click-listeners.md): in 1,047 cases at the entrance to the Gulf of Maine the other whales went on hunting when a slow click began, -1.0 points (-2.7 to +0.5). [T-5253](../slow-listeners-gulf/README.md) repeated it inside the Gulf: -0.8 (-3.4 to +1.7) in 386 cases.

## The rival: it describes busy hours only

T-2038 entered an hour only if the first 45 s of its first recording held 30 or more low clicks. That is 9,379 of 82,503 recordings. In such hours callers and listeners have usually been within hearing for long, and a beginning is old news. In the other hours a row of slow clicks is more often the first for a while. **If slow clicks matter to a hunting whale, it should show there. The rival predicts a fall of more than 4 points in the unread hours, the finding a change inside 4 points.**

**Closest result:** T-5253, same rule, other recorders, again only entered hours. [#5070](https://github.com/DenisSergeevitch/whales2human/pull/5070) (@valeriyischenko, open) read 96 skipped hours here for another question, the number of whales in the hours after. [T-5591](../listener-horizons/README.md), [T-5613](../slow-listeners-corrected/README.md), [T-5616](../slow-bout-grid/README.md) and [T-4217](../../tools/onset-bench.md) asked about windows, directions, grid starts and the choice of listeners on the hours already read.

**Shared encounters:** no recording is shared with T-2038, T-5253 or T-2986. Place, seasons and most dates are the same, so the same whales are likely. New recordings, not new encounters and no new population.

**Seen before:** every published outcome of T-2038 and of the pages above. No listener's change in an unread hour. Gates G1 and G2 had been run when this plan was committed: 37 of 37 published rows and 96 of 96 published series came back from the sound, and 100 of 100 read and 0 of 100 unread hours pass the screen.

## Data

NOAA NCEI, [AEON](https://doi.org/10.25921/3xxc-dy12), University of New Hampshire and JASCO Applied Sciences, public bucket `noaa-passive-bioacoustic`, four hydrophones, 16 kHz, three recordings of nine minutes an hour. Files and MD5 come from the bucket's own listing (`hours.py list`). The program stops if a file is missing or its MD5 differs.

| Recorder | Files | Read by T-2038 | Unread |
| --- | ---: | ---: | ---: |
| AMAR511, 2022, test | 28,739 | 3,654 | 25,085 |
| AMAR370, 2024 to 2025, test | 26,880 | 2,695 | 24,185 |
| AMAR700, 2023, trial only | 26,884 | 3,030 | 23,854 |

Checksums of the programs and tables of others that are used: [borrowed.sha256](borrowed.sha256).

## Every rule and constant

1. **Unread recording:** a file in the listing of AMAR511 or AMAR370 whose stamp is not in `2022-recordings.csv` or `2024-recordings.csv`. **Unread hour:** a clock hour (UTC) none of whose files is in those tables. Files of partly read hours are left out and counted.
2. **Order of reading.** All unread hours of both test recorders are put in one list, sorted by stamp, and shuffled once with `numpy.random.default_rng(20270102)`. The list is cut into ten equal batches. Batches are read in order. The draw is by whole hours, so all three files of an hour are read together.
3. **Clicks, directions, rows, listeners:** the programs of T-2038 unchanged (`scan.py`, `lander.py`, `slow.py clicks` and `slow.py table`, array shapes from `array.json` for AMAR511 and AMAR370). Copied from `slow.py` and the plan of T-5253: a **row** is five slow clicks or more from one direction (directions scanned every 4° from −180°, clicks within 6°), events under 0.6 s, 2.5 s free on both sides, share of energy below 4 kHz over 0.55, usual gap 4.3 to 8 s, scatter below 0.12. A **listener** is a direction with 30 usual clicks or more within 6° and 20 intervals of 0.25 to 1.6 s, found after all clicks within 15° of a row are taken out. Listeners whose centre then lies 15° or less from a row are kept in the main score and the score without them is printed (T-5253's review).
4. **Beginning:** the first slow click of a row, 60 s or more from both ends of the recording, more than 90 s after the beginning of the row before.
5. **Clicking:** share of 5-second steps with two clicks or more. **Change:** the minute after minus the minute before, from the step boundary nearest to the beginning, one value for each listener at each beginning (a *case*).
6. **Steady row:** scatter below 0.06. **Listener with a beat:** value 0.10 or more from `experiments/near-quiet/beat.py`, run unchanged on the listener's clicks of the whole recording; no value counts as no beat. Both limits are those of T-2859 and T-5253.
7. **Score S:** mean change over all cases. **Interval I:** 95%, 4,000 draws of whole calendar weeks (ISO weeks, both recorders together), seed 0, in double precision.
8. **Band B (moved rows):** 400 sets. In each, the rows of every recording with a row are moved to another unread recording of the same recorder and the same length class (under 400 s, 400 s or more), by a cyclic shift of the sorted names with a nonzero offset from `random.Random(seed)`, seeds 0 to 399; the recipient keeps its own listeners and length (the scheme of #3045 and T-4217, where it gave 5.0% false alarms). S counts as one more set. "Outside B" means S is among the lowest or highest 2.5% of the 401.
9. **Grid starts:** rules 3 to 7 repeated with a constant of 0.25°, 0.5° … 3.75° added to every bearing (16 starts with 0, as T-5616). **S16** is the median of the 16 scores, and its interval is that of the start which gives the median (the lower of the two middle ones).
10. **Parts of T-5253, unchanged:** steady rows, listeners with a beat, each with its own interval.
11. **Verdict words, defined once. Copy them word for word into program, page, PR text and records.**
    - **refuted:** I leaves out 0, **and** S lies outside B, **and** I does not lie wholly inside ±0.04, **and** S16 has the sign of S and its interval leaves out 0.
    - **not refuted:** I lies wholly inside ±0.04 at the published start **and** at 12 or more of the 16 starts, **and** the intervals of the steady rows and of the listeners with a beat each lie wholly inside ±0.08. If I also leaves out 0 and S lies outside B, the page adds "a small change is shown", as the plan of T-2038 says, and the word stays "not refuted".
    - **undecided:** everything else, and every case in which a gate below is not passed (then nothing is scored).
    The program prints the word from unrounded numbers.
12. **Reported without a vote:** both parts together; rows of seven clicks or more and scatter below 0.05; the first row of a recording chain with no row in the 30 minutes before (all files of those 30 minutes must have been read in this study or in T-2038, else left out); only dates with no published bout of T-2038; without the hours of #5070; each recorder alone; days and months drawn in place of weeks; 30 s and 120 s; the caller's own usual clicks; listeners that pass the 30-click and 20-gap gate on clicks before the beginning alone, against the same gate in the moved rows; the share of rows that survive when every slow click is moved by up to 2 s; the change of the noise level of the recording's 1 to 4 kHz band across the beginning.
13. **Abstain:** a recording with a lost block of samples or shorter than 240 s is left out and counted. The program prints the lost seconds of every batch.

## Gates, all before any change at a real beginning in a test hour is computed

Each gate is run by a program in the branch that prints "passed" or "failed" from unrounded numbers. A dry run with every input table scrambled comes first.

- **G0, others' work.** Branch lists asked from the PC thread (section 2). A note to @valeriyischenko (#5070) and @abarsegov saying what will be read, before reading. If someone has a frozen plan for these hours: stop.
- **G1, the pipeline is theirs.** 60 published recordings (30 with a bout, 30 without, seed 1, from 2022 and 2024) read again from the sound. Passed if 95% or more of the published bouts come back within 0.5 s and 95% or more of the published listener rows have the identical 5-second series.
- **G2, the unread hours are screen failures.** For 100 read and 100 unread hours (seed 2) the entry screen is computed from the first 45 s of the first file. Passed if 95% or more of each group fall on their side of 30 clicks. If not, the unread set is something else (lost files, another season cut) and the plan is rewritten before going on.
- **G3, trial on 2023, which decides nothing.** One tenth of the unread hours of AMAR700 (seed 3). Used for: timing; the rate of rows and cases; 20 cases drawn by lot and looked at as click plots (is the row a slow-click row, is the listener a hunting whale; count the answers); the evenness of the listeners' clicks against random clicks (`dolphins.py` of #2560, limit 10%); gaps that repeat exactly at one day (machines). The change at these beginnings may be looked at, and the page says so.
- **G4, size, counts only.** After each test batch only the number of cases, weeks, steady-row cases and beat cases is printed. Reading stops at the first batch with **600 cases in 30 weeks or more**, or at the tenth batch. The test is scored only with **400 cases or more in 25 weeks or more, 100 or more at steady rows and 100 or more with a beat**. Below that: undecided, counts published, no change computed. (T-2038 had 1,047 cases and a half-width of 1.6 points, T-5253 386 and 2.5; the word "not refuted" needs a half-width under about 3.)
- **G5, no effect.** 2,000 made-up studies from the real listener series of the test batches with the rows moved as in rule 8 (so no listener could have heard them), each scored with the whole rule 11. Passed if "refuted" comes in 5% or less and "not refuted" in 80% or more. The second number says whether the test could have confirmed the finding at all.
- **G6, a planted answer, two noise models.** Silence for 65 s from the step that holds the first slow click, put into the **click lists before rows and listeners are found**, so that a listener who vanishes does vanish. Shares 10, 15, 20 and 30% of the listeners. Model A: moved rows (as G5), every listener draws for itself. Model B: moved rows, all listeners of one recording react together, and the share differs between weeks (beta with the same mean, spread .15). 2,000 studies a cell. Passed if 20% gives "refuted" in 80% or more under both models. Printed beside it: the share of scored cases that really carry the planted silence and how many points arrive; how many plants meet every condition of a real case; the standard error of the made-up studies beside the real one (if the real one is larger than 95% of them, power is quoted from model B with the spread raised to match, and the gate is judged again).
- **G7, rival worlds, 2,000 each, whole rule 11; after any change of a rule all of them are run again.**
  1. *Masking:* each slow click removes 30% of the other directions' clicks in the 0.25 s after it and 13% in the next 0.25 s (T-2827). "Refuted" in 5% or less.
  2. *Hindsight listeners:* 16% of the listeners have under 30 clicks before the beginning and are on the list only through later clicks (#3045). "Refuted" in 5% or less, and the mean shift printed.
  3. *Caller leaks:* 5% of the listeners are the caller's own clicks seen 15 to 20° off and fall as the caller does (−4.4 points). "Refuted" in 5% or less.
  4. *Noise at the beginning:* in 10% of the recordings the noise rises with the row and a fifth of all faint clicks (lowest third by level) is lost after it. "Refuted" in 5% or less; if more, the real noise change of rule 12 decides whether the score may be read.
  5. *Chance rows:* half of the rows are chance and nobody reacts there, at the true rows 30% fall silent. Printed: how often each word comes. No limit; it tells how to read "not refuted".
  6. *Real but wrongly aligned partners:* rows of one test recorder laid on the listeners of the other season at the same hour of day. "Refuted" in 5% or less.
- **G8, a second program** written from this plan alone by another agent (own reading of rows, listeners and steps from the click lists), run on the test batches for counts only before the score. Passed if the case lists agree in 97% or more. An independent click finder on a 5% lot is reported, without a gate.

## The score

One run of `score` on the frozen tables, after G0 to G8. Then the no-vote rows of rule 12. Then a separate check by a separate reader before anything is written up. Derived rows (rows, listeners, 5-second series) are packed into the branch so that every printed number comes back without sound (maintainer's ask in #5600).

---

## What would make the test useless, and when we stop

- **Too few cases.** Quiet hours may hold few hunting whales beside a slow-click row. I cannot estimate the yield without reading sound: the only hint is #5070 (a hunting direction in 75 of 96 skipped hours near a call hour, an open PR, not recounted). Stop rule: G4. Also stop after the third batch if cases so far times 10/3 is under 300.
- **The "listeners" are not sperm whales or the rows are chance.** Inside the Gulf only 21% of directions had a beat and more than half of the rows may be chance. If in G3 fewer than 10 of the 20 looked-at cases are a slow-click row beside a hunting whale, stop and publish the count.
- **Not a different regime after all.** Unread hours next to read hours hold the same whales minutes later. Then "not refuted" adds little beyond more cases. The page must say how many cases lie within one hour of a read hour, and give the score for the others.
- **Same place, same seasons.** Whatever the word, it is no new population and moves no progress check. "Refuted" would mean: the README sentence does not hold for the unread hours of this place. It would not make the published numbers wrong.
- **A recorder effect that no world covers.** If world 4 fails and the real noise rises at the beginnings, the score is not read: undecided.
- **Someone else is on it** (G0): stop.
- **If G4 fails,** publishing only the design count ("the unread hours of the entrance hold N rows and M listener cases") is then the useful result.

---


## Settled before any unread hour was scored

- **Moved rows (rule 8):** giver and recipient are both recordings with at least one row. The names are sorted within a recorder and length class and shifted cyclically. A listener within 15 degrees of a row that was moved to it is kept, as its own caller's clicks were already taken out.
- **Order of work:** the trial (G3) first, then test batches in order.
- **Order of reading (2 January, 14:29 UTC, before any unread hour but the 100 of G2 was read):** @valeriyischenko has reserved 909 of these hours on AMAR700 and AMAR370 for T-2122 ([plan](https://github.com/valeriyischenko/whales2human/blob/bd737cbb291774b47e0334777d3a9007dd378175/experiments/slow-audience/hour-coverage/pilot.md#planned-follow-up)), another question. The author is told first. Meanwhile the clicks of AMAR511 are fetched. The batches, their order and what counts stay the same, and no row or case of a test batch is counted before the trial is done.
- **Moved rows, final form (replaces the first note; 14:32 UTC, before any count):** a set holds every recording with a row at any of the 16 grid starts, and its listeners are found at all 16. So one shift serves all starts, as in a real study. In the output of [judge.py](judge.py) the limits are the lowest and highest 2.5% of 401.
- **Made-up worlds, final form:** silence is put in by 5-second steps (13 steps from the one that holds the first slow click). A silenced listener leaves the list if fewer than 30 clicks or 20 usual intervals are left. *Hindsight:* if under 16% of the cases at moved rows have fewer than 30 clicks before, others are dropped by lot until 16% have. *Noise:* levels are not in the table, so every click after the beginning is lost with probability 1/15, a fifth of a third.
- **Limits for made-up studies** are those of 400 moved sets of the recorded listeners.
- **Tried on the 615 recordings of T-2038, whose outcome was public:** 1,047 cases come back, -1.0 points (-2.9 to +0.5 with weeks from Monday; T-2038 cuts weeks on Thursday), and the rule says "not refuted" ([output](published.txt)).
- **Others told (G0):** [comment of 2 January, 14:32 UTC](https://github.com/DenisSergeevitch/whales2human/pull/5070#issuecomment-8309120700) to @valeriyischenko and @abarsegov.
- **Rule 3 written out.** Another reader wrote [second.py](second.py) from this plan and could not find the rows without opening `slow.py`, so its steps belong here. Clicks from one direction 0.7 s or less apart form one event. Its loudest click gives the bearing, which must lie within 4° of the scan direction, and the share below 4 kHz. A silence of more than 20 s ends a row. Only gaps of 3.5 to 9 s count: at least four, and at least half of all gaps. Usual gap: the middle of their logarithms. Scatter: root mean square distance of each log gap from the middle of the five around it, each distance cut at 0.4. Of rows within 10° and 20 s of each other one stays: scatter up to 0.12 first, then the one with most clicks. The row's bearing is the middle of its events. Listeners are looked for on a grid of 1°, the direction with most clicks first, 13° apart or more. A direction that has too few usual intervals still blocks its neighbours. In rule 4 "the row before" may lie too near an end to count itself.
- **Limits are applied to the values as written in the tables,** three decimals for the scatter and the beat, as in T-5253. Unrounded, nine more of the 1,047 published cases are at steady rows.
- **G3 passed (14:47 UTC, [output](trial.txt)):** 46 cases in 2,386 recordings of 2023. Of 20 looked at 12 are a clear row beside a hunting whale, asked were 10. About 2 cases in 100 recordings, so a test batch should give about 95.
- **Not done (15:13 UTC, before the score):** the row "without the 96 hours of #5070" in rule 12. The list of these hours comes only from a program in that open request, which we do not run. At most 48 of the 96 can be on a recorder of this test, and the row has no vote.
- **G4 amended (2 January, 16:17 UTC, before any change at a real beginning in a test hour was computed):** all ten batches are read and the stop at 600 cases is dropped. Reason: a trial of the gates on batches 0 to 2 (308 cases, 200 made-up studies a row, rows moved) called "not refuted" in 48% without an effect and "refuted" in 54 and 51% with one listener in five silent. Scaled up by hand, 600 cases would leave the first near its limit of 80% and the world "other season" near 5%. About 1,030 cases should clear both. The floors (400 cases, 25 weeks, 100 at steady rows, 100 with a beat) and rule 11 stay. G5 to G7 are judged once, on all ten batches, with 2,000 studies a row. If one fails the word is "undecided".
- **Hindsight is no world of its own here:** at moved rows 38% of the cases have under 30 clicks before, more than the 16% asked, so nothing is added and the row repeats "none".
- **The mean of the moved rows is not zero** (+0.6 points on batches 0 to 2). The limits are drawn round it, the interval is read against 0. It is printed beside the score and not taken off.
- **Gates G4 to G8 passed (18:38 UTC, before the score):** 1,085 cases in 66 weeks of T-2038's cut, 65 from Monday, 609 at steady rows, 848 with a beat ([size](size.txt)). Made-up studies ([output](gates.txt)): without an effect "refuted" 0.1%, "not refuted" 99.9%. One listener in five silent: "refuted" 96 and 95%. **One in ten silent: "refuted" in only 20 and 31%, "not refuted" in 73 and 56%.** Second program: same cases ([output](agree.txt)).
