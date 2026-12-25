# Second plan · Are Caribbean recordings quick or slow too?

Written on 24 December 2026, after the score of [plan.md](plan.md) and before any look at how Caribbean kinds of call are spread over recordings. @makifag with Claude Opus 5.6.

## Why

The two forms of the eastern Mediterranean call keep to different recordings (K +.74). [Looking further](results/after.txt), this is not special to them. In both parts of the Mediterranean, two of the authors' types keep apart the more, the more they differ in pace: rank correlation +.77 over 19 pairs in the east and +.75 over 22 in the west. **That was found after the score, among other looks.** It needs other whales. The question here: does the same hold off Dominica?

## Seen before

Many pages use these two tables. We have not seen how types are spread over recordings here. [T-1882](../../theories/current/file-tempo.md) and pages after it found, for the same kind of call, that recordings differ in speed. This asks about the choice between kinds.

## Data

- **Recordings:** [S28V](../../SOURCES.md#s28v-caribbean-repertoires), sheet `FULL`, `REC`, `FVUnit`, date and gaps. **Types:** [S01](../../SOURCES.md#s01-dominica-dialogues), `DominicaCodas.csv`, `CodaType`, given by its authors.
- The two are joined by date, number of clicks and the first five gaps rounded to 1 ms. Dates in S01 are day, month, year. Where S01 repeats such a key the first row counts. 8,313 of its 8,458 distinct rows find a partner.
- Types with NOISE in the name are out, and types with fewer than 30 joined calls.
- *Pace* of a call: log of its whole length over the number of its gaps. Of a type: the median of its calls. A *day* is one `FVUnit` on one date.
- For a pair of types and a day, files with 3 calls or more of the two count. The day counts with two such files or more, 3 calls or more of each type on the day, and both types left in the files that count. A pair counts with 5 days or more.
- 7,679 calls, 22 types, 398 recordings, 69 days. **31 pairs of 17 types.** Only these counts were seen.

## Score

K for each pair as in [plan.md](plan.md): 1 − unlike pairs inside files / unlike pairs between files, days equal. The *link* is the rank correlation, over pairs, of K with the absolute difference in pace.

Chance: the paces are dealt anew among the 22 types, 10,000 times, so pairs that share a type stay together. One-sided. Random start 20261226.

- **Holds:** link above 0 with p < .05.
- **Does not hold:** anything else. A link below +.22 would also speak against a strong lean, see below.

**Second, only if the first holds.** Types with more clicks are often quicker. So the same with the difference in number of clicks held fixed (partial rank correlation, clicks dealt together with pace). With p < .05 pace counts beyond length. Otherwise the two cannot be told apart here.

## Can it see anything?

Real files and types. The calls of each day are dealt over its places so that quick calls go rather to files with a lean to quick ones. 200 worlds, 200 deals ([output](results/caribbean-planted.txt)):

| Lean | Middle K | Link, 95% of worlds | Holds |
| ---: | ---: | ---: | ---: |
| 0 | −.01 | −.02 (−.37 to +.35) | .04 |
| .25 | −.01 | .00 (−.38 to +.32) | .04 |
| .5 | .00 | +.13 (−.25 to +.45) | .20 |
| 1 | +.05 | +.53 (+.22 to +.75) | .92 |
| 2 | +.18 | +.77 (+.63 to +.88) | 1.00 |

A weak lean would be missed.

## Also reported

Every pair, and the link without each type. A second program without shared code.

## Prediction

The first holds, with a link of +.3 to +.7.

## What it cannot say

Why a recording is quick or slow. Different whales in it, a situation, or answers in kind would all do this. The table names no caller. The dates are spent, though not for this question.
