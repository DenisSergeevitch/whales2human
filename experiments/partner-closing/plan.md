# Plan, ideas 8, 9 and 10. 28 December 2026, written before any score
Allowed data: the Dominica tables on disk only, no sound. No closed or reserved day is in them (`calls.closed()` lists ocean recordings). **All days were used before by others and by us: nothing here is a test on unseen days.**

## Idea 8. Do two callers grow more alike from coda to coda?
**Done before?** Partly. whales2human #1964: pairs of five-click calls in a fixed order; does the tempo difference shrink from one pair to the next, beyond what days left out forecast? Failed (-.0084, 7 of 10 days, 8 needed). #1242: click counts do not draw closer. #269, #473, T-34 and `ideas/answer`: tempo follows by a share of .21, cause open. **New here:** a slope over the whole exchange, only calls that do not overlap, any type, also shape; and three comparisons #1964 did not have (order turned round, own calls, partner moved in time). #1964 is not repeated.
**Known when writing:** the numbers above, the counts, and made-up studies. In those, each whale's own row of real calls was used, never a true pair.
**Data.** `ideas/answer/data.py`: 14 tags, one per day, calls of 3 clicks or more, whale numbers given by people. Numbers hold only within one tag; "whale 2" may be more than one animal.
**Exchange.** The calls of two whales of one tag; a new exchange after 20 s of silence. A pair of calls is scored if the caller changes, the second starts after the first has ended, and type and click count are the same. At least 4 scored pairs. Position u runs from 0 (first change of caller) to 1 (last). Counted: 633 pairs, 60 exchanges, 12 days.
**Distance.** Tempo (main): difference of the logs of call length, cut at .3. Shape (second): sum of absolute differences of the gaps, each as a share of the call's length.
**Score.** "Closing" = how much the distance falls from u = 0 to u = 1: slope inside exchanges, one per day, days weighted by pairs but at most 60 pairs each. Three numbers:
1. closing towards the partner's call just before;
2. closing beyond own: the same, minus the closing towards the whale's own last call of that type in the exchange;
3. closing beyond the moved partner: minus the closing towards the partner's calls of that type 60 to 600 s earlier or later (at least 3).
**Chance.** Turning an exchange round only changes the sign of its slope (the neighbours stay the same). So whole exchanges get random signs, 4,000 draws.
**Passes** if all three are above 0 with p < .05 and keep their sign without each day. Tempo and shape are judged apart.
**Fails** otherwise. Reported without a vote: 95% range (days left out in turn), exchanges cut at 10 or 30 s of silence, seconds in place of position.
**Strongest rival.** Shared depth or a shared drift in pace, and each whale calming down by itself. Number 1 alone cannot tell: in made-up studies without any true pair it is "significant" in 31% for tempo. That is why 2 and 3 must hold as well.
**Five questions** (`grow.py power 400`, `power.txt`: own rows moved by 3 to 8 calls, planted closing by a share c, each day its own c with spread c/2)
1. Perfect (c = 1): tempo 100%, shape 100%.
2. Nothing there: .5% and 0%. Each calms down alone by half: 1.5% and 2.5%. Shared drift 8% over 15 s: 1.3%; 6% over 60 s: 0%; shared drift that dies away: 0%.
3. Real effect: distance closed by half (c = .5): tempo 65%, shape 91%; c = .7: 91% and 98%; c = .33: 30% and 60%. **Tempo is under 80% for closing by half, so a "no" for tempo rules out only about .7; shape rules out about half.** A smaller closing would be missed: that part is exploratory.
4. Constant: no forecast; "no closing" is 0, and the comparisons are the two other distances.
5. Groups are days. 2 March 2015 has 316 of 633 pairs and weighs 18% after the limit of 60. Six days have one or two exchanges.
**Changed before scoring.** First rule asked for a range by days left out above 0 in all three: closing by half passed only 54%. A rule on the mean of 2 and 3 let "calms down alone" pass in 6 to 9%. Kept: the rule above.

## Idea 9. Codas as text on a 31 ms grid
**Done before?** Not this. #3399: Pacific gaps measured in steps of 12.5 ms change no verdict that could be tested, but make calls look equal. #962, #972: rounding makes false repeats. New: how well type, and sinking, can still be told.
**Data.** Types: `DominicaCodas.csv`, 2005 to 2016, no NOISE types, 3 to 10 clicks, types with 50 or more codas on 5 or more days. Sinking: 1,156 calls of tag wearers with a depth meter (`dive-labels/all_calls.csv`, how = tag; sinking = faster than .2 m/s), so this label owes nothing to rhythm. "The diving call against others" is also read as type 5R1 against the rest, in the table by type.
**Text.** One sign per cell: x a click, . none; the grid starts at a random point of the call; two clicks in one cell become one x. Steps 31.25 ms (ISPA), 10, 5, 2 ms; control 400 ms. Read back: gaps in whole cells.
**Classifier, fixed.** Random forest, 300 trees, at least 2 calls per leaf, classes balanced; inputs: 9 gaps, click count, length. Trained again for each grid. Days apart: 10 parts by day for types, each day left out for sinking. Mean of 3 seeds, each with its own grid starts.
**Score.** Types: share told rightly, mean over types. Sinking: AUC. Drop = exact gaps minus grid, range by days left out.
**Mark.** "Loses" if the drop is .05 or more and its range is above 0. "Keeps" if the drop is .02 or less and its range stays under .05. Else undecided. Main: 31.25 ms, both tasks. No vote: gaps rounded one by one (31.25, 10 ms).
**Rival.** Types were named by people and programs from the exact gaps, so exact gaps must win there. The sinking task has no such favour.
**Five questions** (`grid.py power`, `grid_power.txt`; only exact gaps and click count were scored)
1. Perfect (nothing lost): "keeps" in 100%, both tasks.
2. Nothing left but the click count: "loses" in both (types .416 against .991, sinking .401 against .876). The 400 ms grid repeats this check inside the score.
3. Real loss, each day its own size: types .05 found in 77%, .08 in 100%; sinking .05 in 37%, .08 in 90%. **So for sinking a loss near .05 will often end as "undecided".**
4. Constant: types 1 in 19 = .053, sinking .500. Exact gaps beat it: .991 and .876.
5. Groups are days. Types: 7,945 calls, 19 types, 97 days, largest day 13%. Sinking: 1,156 calls, 13 days, largest day 32% (2 March 2015); each day is left out in turn.

## Idea 10. "Unknown caller" as equal chances
Counted, stopped. The Dominica table has 157 calls without wearer/other, all of one tag (12 May 2016), and that is every call of that tag. The May 2018 worksheets have 243 more, all of one tag (20 May 2018), again whole sheets (8 of 8). So 400 calls, 2 tags, 2 days, and they are fields never filled in, not calls a person found doubtful. Whale numbers: none missing. We also hold no trained wearer/other or whale-number model: our programs read the labels of the tables. Nothing to test.
