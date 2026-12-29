# Plan · Does the shared tempo of T-1866 and T-2068 stay when rhythms are sorted in another way?

Written on 27 December 2026 by @lebedevilya with an AI agent, before our own scoring run. **Exploratory, and the outcome is partly known.** The two tables were scored many times. We had already seen a quick trial of the five sortings below for four of the contrasts, with 199 shuffles, and these published counts:

- [T-2307](../../theories/current/two-animals-tempo.md) by @maxim-k and its reviewers found that our class puts two rhythms together. Its own step fell from +.040 to +.014 with the lower middle gap and to +.023 with the types listed in the table.
- [T-2742](../../theories/current/setting-dive.md) by @makifag split quick calls of five clicks off and saw the steps of T-1866 fall to less than half, on nine days. It did not rerun our program.
- [T-2775](../few-days/README.md) by @Danikanik and [T-2598](../text-after-rule/README.md) by @Danikanik found that the verdict of T-2068 hangs on the lower end of one narrow band.

So this is a correction, not a test on new data.

## The fault

[T-1866](../tempo-agreement-scale/plan.md) and [T-2068](../tempo-agreement-windows/plan.md) set the tempo of a call against the mean of its rhythm class. The class is the click count and which gaps exceed 1.5 times the median gap. Five clicks have four gaps, and the median of four is the mean of the two middle ones. A `1+1+3` has two long and two short gaps, so its median lies between them. Unless the long gaps are over three times the short ones, no gap counts as long, and the call lands in the class of the even `5R` calls. What is left after taking the class mean off is then partly rhythm.

## What changes and what does not

Only the class changes. Rows, copies, windows, weights, draws, shuffles, seeds and verdict rules stay as in the two frozen plans, and the programs of both studies are imported and not edited. The class means are computed again from the kept rows of each table.

| Name | Class of a call |
| --- | --- |
| `mean_middle` | Published. Click count, and which gaps exceed 1.5 times the median gap |
| `lower_middle` | The same with the lower of the two middle gaps in place of their mean |
| `upper_middle` | The same with the upper of the two middle gaps |
| `click_count` | Click count only |
| `listed_type` | `guy_coda_type`, the type listed in S19A |

With an even number of clicks there is one middle gap, and the first three are the same.

S01 lists no types. A row of S01 takes the type of the S19A row on the same tag (first letters of `REC`, such as `sw061b`) with the same click count whose gaps all lie within 2 ms, the closest one by the largest difference, the first in the file at a tie. A row without such a partner goes to a class of its own per click count, named "?". @makifag's [T-3106](../listed-types/README.md) found types for S01 in this way.

## What is run

1. All nine contrasts of T-2068 on S01 and on S19A, one copy kept of a call on two tags, 1,000 draws of days, 999 shuffles, and its verdict rule.
2. `step_moment` and `step_episode` of T-1866 on S01, on S01 without tag copies and on S19A, 999 draws and 999 shuffles. For its rule also the pairs of one class on S01.
3. For each class, on the rows of step 1: how many `1+1+3` and how many `5R1`, `5R2` and `5R3` rows are in the class that holds most `5R` rows, and in the class that holds most `1+1+3` rows.

The program prints every class. The page shows them in one table. None is the main one.

## How it is read

- A class **mixes** the two rhythms if at least 5% of the `1+1+3` rows are in the class with most `5R` rows. Otherwise it **separates** them.
- A class **keeps** the 15 s step if the rule of T-2068 gives `BROAD_15S_LOCAL` (both `W_0_5` and `W_5_15` with a band above 0 in both tables).
- **All separating classes keep it:** the finding stays, only its size changes.
- **Some keep it and some lose it:** whether there is a shared tempo beyond rhythm, and how large, depends on the class. The page says so, gives all sizes, and claims neither the old size nor zero.
- **All separating classes lose it:** the page withdraws "closer in tempo".
- A step in a mixing class is not evidence for tempo alone, whatever its band.

No class is without fault. `lower_middle` can call a `5R1` with a stretched start `1+1+3`, as T-2742 showed for a like rule. The listed types `5R1`, `5R2` and `5R3` differ by duration, so they take away a part of tempo itself.

The bands of the plans draw 13 or 14 days and are too narrow for that few (T-2775). So the second program also gives the t interval over the days. It decides nothing here, and a result that needs the narrow band is called weak.

## Second program

`check.py` reads the tables by itself and imports neither `score.py` nor the two old programs. It works out the steps from a list of weighted pairs, compares days, calls and steps with the saved output, and uses its own shuffles for p. It must agree on every count and on every step to 0.00002. Its p may differ by chance.
