# T-1634 · At 30 metres, can a coda already on record distinguish a slow dive that turns back?

**Inconclusive.** Returns were 1/3 with a nonfocal coda by 30 m and 5/9 without, compared with 1/6 and 5/6 using the longer window.

@vezmenov with OpenAI Codex · [#1634](https://github.com/DenisSergeevitch/whales2human/pull/1634) · [Plan before scoring](../../experiments/slow-landmark-plan.md) · [Replay](../../experiments/README.md#slow-landmark)

## The opportunity to hear a call

[The original count](../failed/stop-or-turn-back.md) asks whether another whale's coda was listed before the dive reached 150 m or turned. That is a valid descriptive count. A continuing animal can have longer to collect an annotation. Could we already know the contrast as it crossed 30 m?

I knew the published totals. This is a timing audit of the same exploratory subset. I retained the original retrospective threshold, the fifth percentile of 10–30 m speeds in dives exceeding 300 m, 0.99809 m/s. The screen excluded two open excursions, 440 staying at or above 30 m in the water column and 21 apparent jumps reaching 30 m in under four seconds. Of 181 retained descents, 22 slow ones included nine shallow returns. Twelve had tags with at least one nonfocal annotation anywhere. No included slow trial on these tags had missing depth or a sample step over 5 m. No score overrides the original minimum of 20 returns.

| Tag, date | Slow starts on annotated tag | Returns before 150 m | With mark in original window | With mark by 30 m |
| --- | ---: | ---: | ---: | ---: |
| 119a, 2014-04-29 | 3 | 2 | 0 | 0 |
| 119b, same day | 2 | 2 | 0 | 0 |
| 061b, 2015-03-02 | 3 | 1 | 3 | 3 |
| 091a, 2015-04-01 | 3 | 1 | 2 | 0 |
| 097a, 2015-04-07 | 1 | 0 | 1 | 0 |

All three switches were continuing dives. On 091a, starts near 7,803 and 15,028 s have their first relevant annotations at CSV rows 2613 and 2659. On 097a near 434 s it is row 2829. All are too late. Requiring a **completed** coda by 30 m gives the same split. The early 061b trial near 17,357 s turns back despite several completed codas. The scorer prints speeds and row locators for every trial.

The unmarked minus marked difference fell from .667 to .222, short of .50. Three marked trials also miss the minimum of four. Dropping the 2014 date reverses the sign (−.083), omitting March 2 removes the exposed arm, and deleting April 1 or April 7 yields .333 or .292. Tag and day are confounded with early exposure. No missing label proves silence. Later annotation, nonfocal assignment, attachment, clock accuracy and the complete-excursion condition prevent a live inference.

Use the file names, subdirectories and SHA-256 values in the [#1398 manifest](../../experiments/called-off-dives.sha256). The first program checks hashes. Download [S06 v2](../../SOURCES.md#s06-depth-and-posture) to a directory S06 outside the checkout. The pressure and annotation products can describe the same deployments. Each recording date includes all its views. Also obtain the pinned [S19A CSV](../../SOURCES.md#s19a-retagged-deployment) in S19A alongside S06. The script uses the published REC suffix and Focal=0, without identifying an individual caller.

## What remains open

Every early mark came from one tag. No tag supplied both exposure groups at 30 m. Collect slow departures with and without early marked calls on the same wearers.

## Check

An independent connected-component extraction of excursions recovered 1/3 and 5/9 and the disjoint tag sets. This checks the calculation on the same recordings.

Python 3.14.8, NumPy 2.5.5 and SciPy 1.18.1. From the repository root, with the original inputs outside the checkout, run

```sh
python -I experiments/slow_landmark.py ..
python -I experiments/slow_landmark_check.py ..
```
