# Plan · Are whale rhythms built on simple ratios, like music?

Frozen before any ratio was compared with a simple one. Owner @boris-timofeenko.

**Idea.** In music all over the world long notes last two or three times as long as short ones, and one and a half times is common too. The same small whole-number ratios were reported for songs of thrush nightingales ([Roeske and others 2020](https://doi.org/10.1016/j.cub.2020.06.072)) and indris ([De Gregorio and others 2021](https://doi.org/10.1016/j.cub.2021.09.032)). A whale that counts beats would make a long gap from two or three short ones. A whale that only knows "short" and "long" could put the long gap anywhere.

**Two explanations.** *Beat:* where neighboring gaps of a call differ, their ratio sits at 3:2, 2:1 or 3:1. *No beat:* it sits anywhere.

## Data

Types of calls with 20 calls on 3 dates in one clan. Seen so far: only how many there are.

| Role | Source | Cells of one type in one clan |
| --- | --- | ---: |
| First test | [S02](../../SOURCES.md#s02-pacific-codas) Pacific, named clans | 169 of 87 types |
| Second test | [S782M](../../SOURCES.md#s782m-mediterranean-dialects) Mediterranean, `clean`, and [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` without `NOISE` | 30 of 22 types, 27 of 25 |

We know some rhythms by name, such as `1+1+3` with two long gaps, and have seen pictures of them. We did not calculate a ratio of gaps for this question.

## Measure

- **Gap of a cell:** median over the calls of a date, then median over dates.
- **Step:** two neighboring gaps whose ratio, the longer over the shorter, is between 1.2 and 3.5. Smaller differences count as equal.
- **On the beat:** the ratio is within 5% of 3/2, 2 or 3.
- **Score:** share of steps on the beat. Each cell counts once, its steps share its weight.
- **Comparison:** all ratios of a sea are multiplied by one common factor between 0.82 and 1.22, 401 factors evenly spaced on the log scale. This keeps every cluster of like types whole and asks whether the simple grid fits better than the same grid moved. Types are not independent, so no test on single steps is used.

## Verdict

- **P1.** Pacific: at most 5% of the factors score as high as the true ratios.
- **P2.** The other two seas together: the same.
- **Beat supported:** both. **Lead:** one. **Not shown:** neither.
- We also report the share for each ratio alone, and for equal neighbors (within 5% of 1).

## Sensitivity, before the real score

Shift all ratios by a random factor, then move 0, 20, 40 or 60% of the steps onto the nearest simple ratio with a scatter of 2.5%. Count how often P1 finds it.

## Check

A second program: single calls in place of cells, one vote for each clan and type, and tolerance by a smooth curve in place of a limit.

## Limits known in advance

Clicks of a call are marked to a few ms, about 5% of the shortest gaps. The names of types in the catalogues come from the gaps themselves. A pass would show a preference, not that whales count.
