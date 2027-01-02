# Plan: does the two-second control measure shared busy moments, or the joining itself?

@rashevskiivv with Claude Code (Claude Opus 5.6) · 2 January 2027 · written before the score · **an audit of a published control, exploratory: every recording was used before, and the numbers it checks are published**

A **coda** is a short pattern of clicks. The **wearer** is the whale that carries the tag.

## The suspected error

When another whale begins a coda, the wearer begins one within a second about twice as often as its own rhythm predicts ([T-737](../../theories/current/wearer-join.md), @Takexito). The strongest rival is a shared reason: both whales call more in the same busy moments, and neither minds the other. The [summary on joining](../../theories/current/joining-summary.md) (T-1408, @lemonleks) says that this rival "carries a good part of it". The sentence rests on one control by @abarsegov ([on T-737's page](../../theories/current/wearer-join.md#third-party-checks-not-recomputed-here)). It cuts the clock into blocks of two seconds and turns everybody else's starts inside each block. That leaves 5.49 and 6.03 of 8.74 points of excess in 2014–2016 and 4.23 and 3.07 of 9.97 points in May 2018.

**Two seconds is wider than the effect.** If a whale simply joins another within a second, turning by up to two seconds moves many of these starts to another place that is still within a second. So the control must leave a part of the excess even if there are no busy moments. Nobody has measured how much. @abarsegov wrote on his [own page](https://github.com/abarsegov/whales2human/blob/13f97a9e5102095db839a7379ce22770f7001570/experiments/local-cue-results.md) that this comparison "can absorb genuine interactions". The pages that quote it do not say so.

**Question:** does the control leave more of the excess than it would leave if whales joined each other and had no busy moments?

## Closest results and what separates the explanations

- **The control itself** (@abarsegov, [#737](https://github.com/DenisSergeevitch/whales2human/pull/737)). Same encounters, all of them. It has no made-up table in which the answer is known.
- [T-4483](../../theories/current/min-clock.md) (@alitsvin) says of blocks of *one* second on another table that they keep more of the timing and so "cannot establish" activity on that scale. [Descent coordination](../descent-coordination/timing.md) says "condition too finely and a real interaction can be removed". Both name the trap. Neither measures it or applies it to the sentence above.
- [T-2357](../../theories/failed/answering-alone.md) (@NikitaZhidkov) planted whales that only answer, for another question. It notes that busy moments were not scored.
- [#5661](https://github.com/DenisSergeevitch/whales2human/pull/5661) (@mussolene, open) shows on paper that a common event and a reply can give one timing table.

**What separates them:** made-up tables in which whales join and have no busy moments. If the control leaves as much there as in the recorded table, its number is no sign of busy moments. If it leaves less there, busy moments are needed.

Shared encounters: all 14 dates of 2014–2016 and both dates of May 2018. This is no new evidence about whales. It passes no check of the progress bar.

## Checked before choosing

On 2 January 2027 we read AGENTS.md, the autoresearch skill, the titles of all 257 open pull requests, the known faults of both sources and all comments on issue #1062 up to 1 January 16:27 UTC. We searched LOG.md, SOURCES.md, the texts of the open pull requests and all pages for joining, busy moments, blocks, rotations and jitter. `prior_work_scan.py` found no plan that tests this control.

The start was a wider question: does the excess of joint starts stand? These rivals are already tested:

| Rival | Where |
| --- | --- |
| A click or a coda entered for both whales, echoes | [T-2538](../../theories/current/double-marks.md), [T-2524](../../theories/current/second-voice.md), [#5302](https://github.com/DenisSergeevitch/whales2human/pull/5302), [#5663](https://github.com/DenisSergeevitch/whales2human/pull/5663) |
| Borders between conversations, faulty rows | [T-5313](../conversation-borders/README.md) (T-737 prints the same), [T-4592](../s19a-rows/README.md) |
| Joint starts are listed more readily than others | [T-1512](../../theories/current/covered-calls.md): inside annotated exchanges the other tag lists 30 of 30 calls that overlap, 17 of 17 soon after, 143 of 143 others |
| The window of 3 to 10 s as "chance" | [T-2357](../../theories/failed/answering-alone.md): slides give 1.34 and 1.39 where [T-1090](../../theories/failed/distant-groups.md) has 1.42 |
| The joiner's own rhythm, the last round | T-737, [T-1099](../../theories/failed/last-round.md) |
| A few days | [T-2824](../../theories/current/one-date-out.md), 13 of 14 dates in T-2357 |
| Whom the coda foretells | [T-416](../../theories/current/chorus-join.md): 24 overlaps of two other whales with a known outcome, too few. [#1182](https://github.com/DenisSergeevitch/whales2human/pull/1182): three close pairs heard on both tags |

No recording of two identified callers outside these tags is public and unused. What was left is the one rival that the summary counts as partly true.

[The guide to timing questions](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question) says to stop retesting joining on these tags and allows an audit of an error. This is one.

## Data

- [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant, recordings of the Dominica Sperm Whale Project, SHA-256 `17b37605…`, and [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`, `53dd44fb…`, for dates only.
- [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky and colleagues, the 27 sheets in [inputs.sha256](../inputs.sha256).

Both loaders check the files. Nothing is copied here but counts.

## What is counted

1. **Silences and wearer starts** are those of T-737 ([plan](../wearer-join-plan.md)) and its [May holdout](../may-wearer-join-plan.md), built with the programs of [T-865](../lead_placebo.py) (@YevgeniyMovsesov) unchanged: 1,002 silences that end in 959 starts, and 258 that end in 248. In short: a silence runs from the end of a wearer coda to her next start, at most 60 s, inside one stretch of calling. Codas that another tag also holds are left out.
2. **Comparison.** For each start, take every silence of the same tag that lasts at least as long, its own included, and look at the same time since its beginning.
3. **Excess**, in points: the share of starts with at least one other start 0.2 to under 1 s earlier, minus the mean of that share over the comparison moments. An other start is a row with `Focal` 0. An age of exactly 0.2 s counts and one of exactly 1 s does not. This is @abarsegov's measure. In 2014–2016 it is 183 starts against 99.21 expected, in May 46 against 21.27.
4. **Turning in blocks of W seconds.** Blocks begin at whole multiples of W on the clock of the tag (S19A) or sheet (S04), moved by an offset. In each block all other starts move together by one random time below W and wrap round inside the block. Offsets: 0 and 1 s for W = 2, as published, 0, 1, 2, 3 s for W = 4, and 0, 2, 4, 6 s for W = 8.
5. **Share kept** = mean excess after turning, averaged over the offsets, divided by the excess before. For the recorded table 20,000 turns for each offset. For a made-up table 24 for each offset at W = 2 and 12 at W = 4 and 8.

Times are whole nanoseconds. In 2014–2016 two comparison moments then lie exactly 0.2 s after another start, and the excess is 8.737 with and without rounding. In May one comparison moment lies exactly 1 s after another start once rounded. The published program reads the binary number, which is a hair shorter, and counts it. So the excess is 9.979 here and 9.973 there.

**Gate.** The program stops unless it gives the published numbers: silences, starts, 8.74, 5.49, 6.03, 9.97, 4.23, 3.07 (after turning within 0.06), and the starts seen and expected by age in T-737 and T-865. It also repeats the published row without sw061b: 581 starts, 6.49, 4.55, 4.94. It passed.

## Made-up tables

Only the other starts are made up. Wearer starts, silences and comparison moments stay as recorded.

1. **Stretch.** All rows of a tag or sheet that has a silence, by start and then line. A new stretch begins when a row starts more than 30 s after the latest known click so far. A stretch runs from its first start to its latest known click.
2. **No link.** In each stretch all other starts move together by one random time below the length of the stretch and wrap round. That keeps their rhythm and the calling of the stretch and loses every tie to the wearer.
3. **Joining.** Go through the wearer starts of the stretch in time order (every row with `Focal` 1, 1,368 and 274). Each gets at most one placed start. With a chance set for each age bin, the other start nearest to the drawn time, among those not yet placed, moves there. One draw decides whether the wearer start gets a start and from which bin. The age is drawn evenly inside the bin. If the drawn time lies outside the stretch nothing happens.
4. **Two ways to move.** *One start:* only that start moves. *Rest of the series:* all later starts not yet placed move by the same time and wrap round in the stretch, so the other whale keeps its rhythm from there on.
5. **Missing starts.** Some bins hold fewer starts than expected. There, after step 3, each start that did not join goes to a random place of its stretch with a chance set for the bin. Its age is taken from the next wearer start at or after it, or from the last one before it for the bins after her start. If two bins apply, the larger chance counts.
6. **Moments (only for comparison).** With a set chance a wearer start gets a start from a shared moment of M seconds instead: both lie at random places of the same moment, so the other one is put at her start plus M times the difference of two even random numbers from 0 to 1. It is drawn at random from the starts of the stretch at least M seconds away from her start and not yet placed, and it moves alone in both ways to move. Step 5 applies to it too.
7. **Setting the chances.** Eight age bins: 0 to 0.2, 0.2 to 0.5, 0.5 to 1, 1 to 2 and 2 to 3 s before the wearer's start, and 0 to 0.2, 0.2 to 0.5 and 0.5 to 1 s after it. All chances begin at zero and are adjusted until the mean excess of 400 made-up tables is within 0.2 points of the recorded one in every bin. What is missing in a bin, in points, is divided by 90 for a chance to place a start and by the expected plus the present excess of the bin for a chance to send one away. After ten adjustments 0.5 points will do. If it does not get there, or if the chances to place a start add up to more than 1 on the way, that kind is impossible and left out. The recorded excess by age is published, except 1 to 3 s in May: that page counts only the latest other start, so the program counts anew (21 seen and 21.59 expected, 18 and 25.93). With moments, their chance is set first, to make the stated share of the excess at 0.2 to 1 s, by a trial at chance 0.3.

The share kept is taken for each made-up table from its own excess before and after turning. Seeds are in the program.

So the made-up whales join as often, as early and as late as the recorded ones. They have no busy moments beyond what a stretch of calling gives.

## Readings

5,000 tables with joining alone for each way to move. p = (1 + tables that keep at least the recorded share) / 5,001.

**Reading 1, decides. W = 2, each collection by itself.**

| Reading | Rule |
| --- | --- |
| **Busy moments needed** | p < 0.02 for both ways |
| **Undecided** | not the first, and p ≤ 0.03 for one way or both |
| **Undecided, the made-up whales keep more** | neither, and for one way or both at most 3% of tables keep as little as the recorded one |
| **Busy moments not needed** | otherwise |

If joining alone cannot meet the recorded table in both ways, there is no reading. Between 0.02 and 0.03 a p-value is too close to 0.025 for 5,000 draws. **If the reading for 2014–2016 is "not needed", the control is no evidence that busy moments carry a part of the joining, and the sentence goes from the summary.** It does not show that there are none.

**Reading 2, one direction only. W = 8, 2014–2016.** Blocks of eight seconds keep little of a joining within a second and more of a moment that lasts for seconds. "Busy moments needed" if p < 0.02 for both ways, "undecided" if p ≤ 0.03 for one way or both, else "not shown". "Not shown" excludes nothing, see below. May 2018 is printed without a reading.

**Side readings, decide nothing:** both readings without sw061b, the tag with most codas, W = 4, and the shares kept when moments of 4 s make half of the excess or moments of 8 s a quarter (1,000 tables each).

## What I had seen

- All published numbers above.
- **A calculation by hand that nearly gives the answer.** Turning in blocks of two seconds smooths the table of ages with a triangle two seconds wide on each side. Smoothing the table of ages from 3 s before to 1 s after the start (published, for May with the counts of point 7) leaves 67% of the excess in 2014–2016 and 38% in May 2018. The control left 66% and 37%. So I expect "not needed" in both.
- The trial below, on made-up tables. The program printed how often they pass a reading and never a share kept.
- I have **not** seen the share kept at W = 4 or 8 in the recorded tables, nor any share kept in a made-up table set to the recorded ones. To test the code, the scoring step ran once with a made-up table in place of the recorded one (May, 60 tables).
- Earlier versions of the made-up tables were tried on the same rates. Three kinds of joining did not meet the published table of ages and were dropped for the one rule above. That was before any share kept was seen.

## What the readings could see

[Output](power.txt), 400 made-up tables in a row. "Needed" means above the 98% point of the tables with joining alone.

| Share of the excess made by moments | 2014–2016, W = 2 | W = 4 | W = 8 | May 2018, W = 2 | W = 8 |
| --- | ---: | ---: | ---: | ---: | ---: |
| none, joining alone | 2% | 1 to 2% | 1 to 2% | 2% | 1 to 2% |
| a quarter, moments of 4 s | 2 to 4% | 11 to 15% | 14 to 20% | 2% | 3 to 4% |
| half, moments of 4 s | 3 to 4% | 42 to 50% | 43 to 51% | 3% | 6 to 7% |
| a quarter, moments of 8 s | 3 to 4% | 21 to 23% | **46 to 50%** | 2 to 4% | 7 to 10% |

**At two seconds the control cannot tell the two kinds of whales apart**, because both are set to the same table of ages. "Not needed" therefore says that the published number is no evidence, and not that busy moments are excluded. In these tables moments of 4 s cannot make all of the excess, and moments of 8 s not half of it: more than one start would have to be placed for each wearer start.

[Five questions](../../tools/five-questions.md): 1 no possible table passes reading 2 always · 2 joining alone passes in about 2% by construction · 3 about half at best, so a miss in reading 2 counts for nothing · 4 the baseline is the made-up table, not a constant · 5 the largest group, sw061b, has 378 of 959 starts and is left out once.

## Limits known now

- Nothing here tells a joining from a common trigger shorter than a second. Both give the same table.
- The made-up whales meet the recorded table on average and only from 3 s before to 1 s after a start. Other structure is missing, such as a shortage later than 1 s after her start. That would lower the recorded share and can hide busy moments in reading 2. It touches reading 1 little: a start more than 1 s after her can move into the window only with a small chance.
- The other whales of a tag are treated as one voice.
- Annotations, not sound. Calls may be missing, and caller labels may be wrong.

## Checks

A second program, written from this text without the first, will give the recorded shares by exact areas instead of random turns, and reading 1 with its own made-up tables.

## What will change

If "not needed": the summary (first paragraph and the sixth explanation), the control on T-737's page, and the lines that quote it in [T-2538](../../theories/current/double-marks.md) and [T-4476](../../theories/current/synchronous-whale-responses.md) get a dated note. The published numbers stay, with credit. If "needed": the sentence stays and gets its first test. If "undecided": a note says so.

## Added before the score

*2 January 2027, after the plan was public in [#5723](https://github.com/DenisSergeevitch/whales2human/pull/5723) and before the planned score was run. The text above is unchanged. No reading depends on anything here.*

**One more thing I had seen.** The calculation by hand also gives 45% for 2014–2016 and 34% for May if only the ages *before* the wearer's start are smoothed and those after it are set to zero. So for 2014–2016 the answer rests on the starts that follow hers by less than half a second. They are published (T-865: 82 against 40.12 and 117 against 66.05) and stand in the table of ages that the made-up whales meet.

**Extra checks**, [attack.py](attack.py), 1,000 tables each, W = 2. They can weaken the result and cannot change the reading.

1. **Another seed** for the chances and the tables, both ways to move.
2. **Other offsets.** The recorded share for blocks that begin at 0, 0.25, … 1.75 s, beside the made-up tables of the plan.
3. **Another start joins.** The start that is placed is drawn from all starts of the stretch not yet placed, in place of the nearest.
4. **Only the wearer joins.** Chances are set for the five bins before her start. Nothing is placed or sent away for the three bins after it. I expect the recorded tables to keep more than these in 2014–2016.
5. **Over-fitting.** The 14 dates of 2014–2016 in the order of the calendar, every second one in each half. The chances set on one half make the tables of the other, which is judged by its own recorded share. sw061b is in the second half. 31 March and 1 April 2015 fall into different halves.

The program of these checks ran once on made-up starts in place of the recorded ones, eight tables each, to test the code.

## After the review

*2 January 2027. The planned score ended at 12:24 UTC and its output was committed then (`fb0ad86565`). The review of the draft by @DenisSergeevitch reached us after that. So everything in this section was written knowing that score, and before any of the runs named here. The text above is unchanged. The score, the second program and the extra checks above had been run.*

**The score as planned.** 2014–2016 keeps 66.0% and joining alone keeps 64.0 and 65.2% (p .39 and .45). May 2018 keeps 36.4% against 37.0 and 37.1% (p .53 and .53). "Busy moments not needed" in both. In blocks of 8 s 2014–2016 keeps 22.4% against 15.9 and 17.6%, p .041 and .107, "not shown".

**1. Workers.** score.py hands its tables to the workers through a variable that only the parent fills. That works where workers are forked and not where they are spawned. The tables now go to each worker when it starts. A small run with both ways to start a worker must print the same. Then the whole planned score runs again with the same seeds. If one line differs from the first [output](output.txt), the page says which. It also saves the share of every made-up table, outside the repository, for point 3.

**2. What "needed" means.** The review is right that the word says too much. It is limited here, in both readings: **"busy moments needed" would only mean that the two joining models of this plan fail**, one start moves or the rest of the series moves. Another structure in the timing could make them fail as well, such as a shortage later than 1 s after her start, several voices that are treated as one, or a rhythm that the two whales share. "Not needed" means that these two models leave as much as the recorded table. It does not say that they are true.

**3. Number of turns.** The recorded table was turned 20,000 times for each offset. A made-up one was turned 24 times for each offset in blocks of 2 s and 12 times in blocks of 8 s. So the made-up shares carry extra noise from the turning and the recorded one does not. That widens their range and can move a p-value near the line, which is where reading 2 lies. Two checks:

- *Recorded like made up.* The recorded table is turned as few times as a made-up one, 2,000 times over with new turns. Each time both readings are taken against the saved 5,000 shares for each way to move. Reported: how often each reading comes out.
- *Made up like recorded.* The first 1,000 planned tables of each way to move are built again from their seeds, and their shares are worked out exactly, by the areas of [check.py](check.py), which is the limit of many turns. The p-value is taken against the exact recorded share.

**What changes the verdict.** For each reading and collection: if the second check gives another word by the lines of the plan (below .02 for both ways, or up to .03 for one), or if the first check gives another word in more than 5% of its 2,000 draws, the page says **"undecided"** in place of the planned reading. The planned reading stays in the table beside it.

**4. The halves.** In the fifth extra check the chances set on one half of the dates do not fit the ages of the other half well, and the shares miss in both directions (p .033 to .075 on the nearer side). This asks whether the joining models or the borrowed chances are at fault: each half with the chances set on its own ages, 1,000 tables for each way to move, blocks of 2 s. If p is .03 or less on either side for a half, the page names that half as a place where the models fail.
