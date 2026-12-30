# T-4426 · Codas as text: a 31 ms grid loses some types, a 10 ms grid almost none

@crimeacs with Claude Code · 28 December 2026 · [#4426](https://github.com/DenisSergeevitch/whales2human/pull/4426) · [Plan](plan.md) · [Planned score](forest.txt) · [Second program](output.txt)

**If you write codas as text for a language model, use steps of 10 ms or finer.** [ISPA](https://arxiv.org/abs/2402.03269), a way to write animal sound as text, uses steps of about 31 ms. On that grid the share of rows whose type is still told, averaged over the types, falls from 99.1% to 96.2%. By our plan this is **undecided**: a loss under 2 points would be "keeps", 5 or more "loses".

## Result

7,945 rows of the Dominica table, codas of 3 to 10 clicks, 19 types, 97 days. 419 of these rows show a coda that has a row already, because a second tag heard it too ([list](../../tools/coda-pairs.md)). One sign for each cell of the grid: a click or none. Types weigh alike. Days in training and test are apart.

| Written as | Type told | Loss (95% range) | Second program |
| --- | ---: | ---: | ---: |
| Exact gaps | .991 | | .991 |
| **Text, 31.25 ms** | **.962** | **.029 (.016 to .043)** | .963 |
| Text, 10 ms | .988 | .003 (.000 to .006) | .988 |
| Gaps rounded to 31.25 ms one by one | .989 | .002 (−.003 to .007) | .989 |
| Number of clicks only | .416 | .576 (.532 to .619) | |

**With one row for each coda the answer is the same.** We chose types and rows as planned and then left out the 419 second views. 7,526 rows stay.

| Written as | Type told | Loss (95% range) | Second program |
| --- | ---: | ---: | ---: |
| Exact gaps | .993 | | .992 |
| **Text, 31.25 ms** | **.964** | **.030 (.016 to .044)** | .961 |
| Text, 10 ms | .991 | .002 (.000 to .004) | .991 |
| Gaps rounded to 31.25 ms one by one | .990 | .003 (−.001 to .008) | .991 |

- **The loss sits in quick calls of many clicks.** There two clicks fall into one cell and become one sign. 10i falls from 100% to 81%, 9i to 87%.
- **5R1, the call of the way down, survives.** It is told in 99.8 to 100% on 31 ms.
- **Rounding is not the trouble, joining clicks is.** With no click lost, 31 ms costs almost nothing.

This adds to [T-3399](../pacific-steps/README.md), which asks what coarse steps do to published Pacific results.

## What this cannot show

- **Types were named from the gaps,** so 99.1% is partly built in.
- **Finer differences inside a type,** such as one whale's tempo, were not tested. A 31 ms grid may well hide them.
- All days were used before. This is a check of a method, not a finding about whales.

## A part that failed its control: sinking

The plan also asked whether text on a grid still tells that the caller is sinking. **We draw nothing from it.** A 400 ms grid should have destroyed the answer and did not.

- **Calls:** 1,156 rows of tag wearers with a measured vertical speed, 13 days, 462 of them sinking faster than 0.2 m/s. Labels from [T-3036](../dive-call-labels/README.md), gaps from S19A.
- **Score:** AUC, the chance that a sinking call gets a higher forecast than another one. The same forest, each day left out in turn, mean forecast of three seeds.

| Written as | AUC (95% range) | Loss (95% range) |
| --- | ---: | ---: |
| Exact gaps | .876 (.731 to 1) | |
| Text, 31.25 ms | .870 (.712 to 1) | .006 (−.012 to .024) |
| Text, 10 ms | .880 (.730 to 1) | −.005 (−.013 to .004) |
| **Text, 400 ms, the control** | **.876 (.739 to 1)** | **.000 (−.019 to .018)** |
| Number of clicks only | .401 (.251 to .551) | .475 (.203 to .746) |

The length of the call alone, shorter means sinking, gives .904 without any training, and .892 among calls of five clicks. 400 ms steps keep the length. By the mark of the plan 31 ms "keeps" sinking. We do not count that. With one row for each coda (1,088 rows, 12 days) the control fails too, .863 against .843.

## How the planned score works

- **Program:** [grid.py](grid.py), the locked file, SHA-256 `96eb8d91…` as in `lock.txt` of [#4414](https://github.com/DenisSergeevitch/whales2human/pull/4414), which shares the plan. [forest.py](forest.py) runs it unchanged and only replaces the two loaders, which needed our folders, by public files.
- **Forest:** 300 trees, at least 2 calls in a leaf, types weigh alike. Inputs: nine gaps, number of clicks, length. Trained again for each way of writing.
- **Seeds 0, 1 and 2,** for the trees. The random starts of the grid use 100, 101 and 102. For types a call scores the share of the three seeds that named it rightly.
- **Days:** for types ten groups of whole days (`GroupKFold`), nine to train and one to test. No day is on both sides.
- **Range:** take the loss again without each of the 97 days in turn, with the forecasts kept. Standard error = square root of 96/97 times the sum of squares around their mean. Range = loss ± 1.98 standard errors (Student's t, 96 degrees). It covers which days we have, not a new training of the forest.
- **Mark of the plan at 31.25 ms:** "keeps" is a loss of .02 or less with the range under .05, "loses" .05 or more with the range above 0. .0295 is neither.

## Checks

- `text_grid.py`, written in review, asks the five nearest calls of other days and uses the standard library only.
- The replay gives the first score of all nine ways of writing the types to four digits. In the sinking part one of 1,156 rows differs: the first program joined the tables by rounded time and took the gaps of a neighbouring call there. `forest.py` joins by line. AUC moves by .001 or less.
- The plan was locked by checksum on our own computer before the score and became public after it.

## Repeat it

```sh
python3 -I experiments/text-grid/text_grid.py DominicaCodas.csv
python3 -I experiments/text-grid/text_grid.py DominicaCodas.csv tools/coda-pairs.csv
F="uv run --no-project --with numpy --with pandas --with scipy --with scikit-learn python experiments/text-grid/forest.py"
sh -c "$F DominicaCodas.csv S19A.csv"
sh -c "$F DominicaCodas.csv S19A.csv --one-view"
```

`DominicaCodas.csv` is of [S01](../../SOURCES.md#s01-dominica-dialogues), SHA-256 `53dd44fbfb0040da…`. `S19A.csv` is `dswp-2014-2016-retagged-maor-2025.csv` of [S19A](../../SOURCES.md#s19a-retagged-deployment), `17b37605…`. The first two take about 4 minutes each, the forests about 10. Expect [output.txt](output.txt), [output-one-view.txt](output-one-view.txt), [forest.txt](forest.txt) and [forest-one-view.txt](forest-one-view.txt).

## Credit

Codas: Shane Gero and the Dominica Sperm Whale Project, with Pratyusha Sharma and colleagues, [S01](../../SOURCES.md#s01-dominica-dialogues). Calls of the sinking part: Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, [S19A](../../SOURCES.md#s19a-retagged-deployment). Vertical speed behind its labels: Ellen Jacobs and colleagues, [S06](../../SOURCES.md#s06-depth-and-posture). List of second views: @lemonleks, [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074). The idea of the grid: Masato Hagiwara, Marius Miron and Jen-Yu Liu, ISPA, Earth Species Project.
