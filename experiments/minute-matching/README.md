# Joint matching cut substitutions from 28 to 7 but displaced four correct neighbours

**Review update, 27 December 2026.** Counting lost neighbours as well as substitutes gives 28 versus 11 errors on 176 removal trials. Requiring no extra neighbour loss fails (0 versus 4). Checks suggested by [@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/3879#pullrequestreview-6521588514). The original plan and numerical outputs are preserved.

In this Blake Escarpment catalogue both rules recovered **173 of the same 176 requested links** before deletion. With the requested partner removed, independent searches accepted another track 28 times (15.9%) and a joint assignment did so seven times (4.0%). Joint assignment also cost four neighbouring rows a previously correct link across those deletion trials. This is a tradeoff when tracking several sounds at once.

@eugeneasib with OpenAI Codex · exploratory catalogue audit · [plan](plan.md) · [program](check.py) · [counts](result.txt)

## What changed

[T-3837](https://github.com/DenisSergeevitch/whales2human/pull/3837) reported 12 substitutions in 178 first-rival queries. Here a track can contribute in several UTC minutes, and entire file pairs were excluded before building the lists. Those earlier counts do not supply the baseline. We compared both methods on identical offers from [T-3512](../two-landers/table.csv.gz), including rows with a single option as competitors. We scored rows with at least one rival.

Each AMAR384 row either selects a candidate AMAR705 track or stays empty. Both methods use the same distance combining angle, log range and depth. Each test date has its own fit and rejection cutoff learned from other dates in its orientation period. Independent searches may reuse a candidate. A joint assignment minimizes total cost while permitting each candidate only once per minute and file pair. Each deletion removes a whole column for everyone in that minute. All other offers remain fixed.

| Queries | Rule | Correct | Wrong | Empty | Substitutes after removal | Other decisions changed | Formerly correct links lost |
|---|---|---:|---:|---:|---:|---:|---:|
| Both issued, 176 | Independent | 173 | 3 | 0 | 28 | 1 | 0 |
| Both issued, 176 | Joint | 173 | 3 | 0 | 7 | 4 | 4 |
| All eligible, 286 | Independent | 175 | 4 | 107 | 29 | 4 | 0 |
| All eligible, 286 | Joint | 173 | 3 | 110 | 7 | 7 | 4 |

The first three counts describe intact lists. The last three describe separate removal trials. A neighbouring decision may appear in more than one trial. Among all eligible queries the joint rule issued three fewer decisions, including two fewer correct links. On 1 November it gave 10 correct links versus 12 for independent searches.

The [planned test](plan.md#decision) passed on the shared decisions across eight dates and after dropping each date from the scored predictions. Equally weighting dates gave 13.44% versus 6.72% substitutions. On 2 November the counts fell from 13 to 3 and on 6 November from 10 to 0. Together those two dates account for 20 of the 21 fewer substitutions. A descriptive check after scoring drops both at once and leaves 5 versus 4 among 70 shared decisions. No date deletion retrains the models.

## How much of the catalogue remains?

Following [T-3448](https://github.com/DenisSergeevitch/whales2human/pull/3448), we excluded both files if either recording key matched the [T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) candidate list. We checked the list was unchanged between 84e8653d and ab308972. The original 98 pairs contain 824 geometry rows. Each stricter screen restarts calibration on what remains.

| Exclusion | Pairs left | Rows | Tracks | Eligible | Both issued |
|---|---:|---:|---:|---:|---:|
| Same recording | 76 | 602 | 179 | 286 | 176 |
| Same BLE date | 5 | 14 | 7 | 4 | 0 |
| Date plus either adjacent day | 2 | 10 | 4 | 4 | 0 |

All four remaining queries under each stricter screen come from 11 November. The folds lack two other training dates, forcing abstention. Neither screen can check whether the improvement extends beyond previously studied dates.

The [original selection](../id-landaudit.md) already favours a one-to-one assignment and uses shared echo windows. This test rewards recovering that convention. The upstream calibration also shares information across dates. The local catalogue labels cannot establish animal identity, independent sources, audibility or behaviour. A field test needs separately built rosters with missing and extra tracks, plus an independent timing reference for the entire minute.

## Repeat

Use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3 from the repository root. Use only the two recording identifiers from the [T-3448 exclusion procedure](https://github.com/eugeneasib/whales2human/blob/91d6bfd77a340573a775a596e4188aa656786abb/experiments/panel-overlap/README.md#replay-with-python-312). Save the first two columns of the pinned candidate list in original order with header `recorder,recording` as `reserve.csv` outside the checkout. Recheck the active reservation before reuse. The script verifies both file hashes and accepts only the pinned projection.

```sh
python -I -B experiments/minute-matching/check.py ../reserve.csv
```

Compare stdout with [result.txt](result.txt). The program checks every optimum and tie by exhaustive enumeration and tests known assignments, a deletion, equal costs and cutoff equality. A separate reconstruction using decimal timestamps, a weighted singular-value decomposition and recursive assignment agreed on the 11 primary cutoffs to six decimals, every daily count and all three row totals.

**Credit.** University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [2020 archive](https://doi.org/10.25921/0ysj-0c90), original terms. Bruce Martin and Jennifer Miksis-Olds, [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata), [v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0, upstream screening. @lemonleks supplied detections, @abarsegov the geometry, @alitsvin the [rival query](../id-landmatch-plan.md), @sergey-nechaev and @lemonleks the exclusion list. Aggregate counts only. No individual clicks, coda times or listener outcomes used.

## Review check

The original intact-list criterion compares 173 to 173 correct. Under the reading that intact neighbours must also keep their links during deletion, the rule fails. One lost link and a substitution in one trial count as two errors. The total is neither a count of affected animals nor an error probability. The substitution reduction is 11.93 percentage points (date bootstrap 95% interval 0.81 to 22.46). Including neighbour losses gives 9.66 fewer errors per 100 trials (−1.33 to 21.77). We resample all eight contributing dates with replacement, enumerating count vectors with multinomial weights and pooling counts within each draw. Three dates favour joint matching on substitutions and five tie (one-sided sign probability 1/8). All training rows in a retained track share its weight, including those outside the final offers. The reviewer reports 177 common decisions using offers only, still 28 versus seven substitutions, and 21 versus nine or 18 versus 14 moving the 5 November split by one day. These are exploratory checks of a small, reused sample.

From the repository root run `python -I -B experiments/minute-matching/review.py` and compare with [review.txt](review.txt).
