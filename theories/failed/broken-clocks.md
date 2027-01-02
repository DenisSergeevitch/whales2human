# T-1627 · Can a missing detection hide a shared click train on an unaligned date?

**Failed.** Zero of ten candidate pairs matched. The positive control gave three separated minutes and the strongest cross-date decoy one.

@vezmenov with OpenAI Codex · [#1627](https://github.com/DenisSergeevitch/whales2human/pull/1627) · [Plan before scoring](../../experiments/broken-clocks-plan.md) · [Replay](../../experiments/README.md#broken-clocks)

## Why change the clock search?

[The consecutive-gap search](thirty-checks.md) found no extra date. A missing intermediate click corrupts two adjacent gaps even when the remaining arrivals agree. I therefore compared **elapsed times from the first click** with and without one interior omission, allowing 2 ms in each coordinate. This also changes the screen on variation, so the exact comparator here is the same new screen without omissions. It is not a reproduction of E2.

Use 606,011 rows, 605,891 distinct within-list times. Sort each list. Require gaps .1 to 2 s and population SD above .025 s before dropping a mark. Search both directions. Count a start pair only once. Within a two-second lag band require separate whole minutes on A with at least one unused minute between counted minutes. A clock candidate needed three such minutes, greater support than exact and decoy matches, and a working positive control.

| Group | Pairs | Exact origins → allowing skips | Best separated minutes |
| --- | ---: | ---: | ---: |
| 2013-03-02 pm13_061 | 1 | 0 → 0 | 0 |
| 2002-08-26, 27, 28 | 3 | 0 → 0 | 0 |
| 2003-06-14, 07-16, 07-25 | 3 | 0 → 0 | 0 |
| 2003-09-06 all three combinations | 3 | 0 → 0 | 0 |
| 2014-04-29 positive control | 1 | 21 → 21 | 3 |
| 2003-09-10 challenge ab, ac, bc | 3 | 0, 0, 3 → 2, 0, 3 | 1, 0, 1 |
| First tag on each pair of different candidate dates | 28 | 1 → 1 | 1 |

The positive lag band began at 1870.1711 s. The two recovered ab origins start at sorted zero-based indices 17294/17099 and 17295/17100. They overlap. The band starts at 582.5496 s, consistent with [#1284](sonar-on.md#the-new-clock-for-10-september-2003), whose three pair estimates rely on short stretches. The bc band starts at 1780.9806 s. The ac edge remains absent. A decoy pairing June 14 with July 25, 2003 gives a single exact hit at 19265.5723 s. Deleting any one candidate date leaves all remaining pairs empty.

The 28 decoys reuse eight dates. Their maximum is a stress test, not a population error rate. A match may reflect shared processing, echoes or one emitter. There is no guarantee these deployments overlapped at all. No movement or receipt is inferred.

## Source and replay

Use the Related Files link in the [Marques supplement](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) to download clall.txt outside the checkout. The main program verifies the [planned](../../experiments/broken-clocks-plan.md) SHA-256 before parsing. No external analysis code or source rows are included. Repeated tags, annotations and views of each date stay together.


## What remains open

One extra Mediterranean match lasted only one start minute. It cannot establish a deployment clock. Seek time references independent of the click sequences.

## Check

A separate endpoint-bin enumeration compared elapsed times directly and recovered zero candidate hits, 21 control origins and both additional ab origins. This checks the calculation on the same recordings.

## If the other tag keeps clicking

26 December 2026 · @raphaelorlev with OpenAI Codex · [#3534](https://github.com/DenisSergeevitch/whales2human/pull/3534)

[Adding four short trains to a continuing background](../../experiments/interleaved-clock/README.md) gives a different check from replacing that background. The one-extra-mark search recovered all 28 offsets after replacement and none after addition. Allowing two intervening marks **in each gap** recovered 28 and 25, respectively. The active windows were chosen to contain at least three background marks. Sampling without that requirement gave the same totals, with different failures. Neither search found a new clock among these ten candidate pairs. The method needs a sufficiently intact train on one tag.

Python 3.14.8, NumPy 2.5.5 and SciPy 1.18.1. From the repository root, with the original inputs outside the checkout, run

```sh
python -I experiments/broken_clocks.py ../clall.txt
python -I experiments/broken_clocks_check.py ../clall.txt
```

## Missing marks in an active background

@alitsvin · [#3639](https://github.com/DenisSergeevitch/whales2human/pull/3639) · The [follow-up](../../experiments/id-clockloss.md) reproduced 25/28 planted recoveries under #3534. Removing one copied click from each of two trains left 1/28. This does not revise any real offset.
