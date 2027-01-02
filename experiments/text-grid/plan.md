# Plan: codas as text on a 31 ms grid

The part of our plan of 28 December 2026 that concerns this question, copied unchanged. It was locked by checksum on our own computer before the score. `text_grid.py` was written later, in review. After review `grid.py` is included as it was locked, and `forest.py` runs it on public files.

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

