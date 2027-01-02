# At Blake, a 3 dB reduction loses all original candidates on nine dates against 4.76 expected

T-5936 · [#5936](https://github.com/DenisSergeevitch/whales2human/pull/5936) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/5895cb53476228c78f8e48dbdb9d747dc56214db/experiments/lost-days/plan.md) · [Analysis](../../experiments/lost-days/analysis.py) · [Output](../../experiments/lost-days/result.txt) · Related [#4105](https://github.com/DenisSergeevitch/whales2human/pull/4105)

## Does a fainter copy erase more recording dates than expected from the losses at each level?

**The 3 dB copies lost all linked candidates on 9 of 37 Blake dates and 9 of 19 Jordan dates. Exact level-matched expectations were 4.76 and 8.29 dates.**

[#4105](https://github.com/DenisSergeevitch/whales2human/pull/4105)

The [parent experiment](../current/louder-sea.md) measured single-candidate recovery. A correction that restores a total count may still misrepresent how many days held detections. We counted a day as lost if none of its original candidates returned, even if a new detection appeared.

| Site | Linked again | Lost dates | Uniform loss null | Same printed dB null (SD) | Excess after any date deletion |
| --- | ---: | ---: | ---: | ---: | ---: |
| Blake | 153/316 | 9 | 4.71 | 4.76 (1.48) | +3.37 to +4.47 |
| Jordan | 33/97 | 9 | 7.05 | 8.29 (1.46) | +0.09 to +1.36 |

The direction survives every omission, but at Jordan the excess is under one null SD and nearly disappears without 22 July 2023. At Blake, for example, both candidates of 26 November 2018 disappeared together, a 0.108 probability in the level-matched allocation.

Every candidate enters. The comparison holds fixed both daily loudness composition and the number recovered at each printed level. To obtain uncertainty it counts ways of leaving a date empty and then ways of leaving two dates empty together. This accounts for allocating a fixed supply of hits without replacement. It cannot separate date-specific background, beam errors, length differences, or a common whale producing many hard-to-detect buzzes. The contrast tests the allocation assumption, not hunting rates.

## Scope and next test

Only listed candidates were followed. A newly flagged sound could still represent the same date in a fresh survey. Retain the original and new detections per date on independent fades and compare losses within the same noise and tracking conditions.

These are exploratory checks on reused tables. All dates are spent, and repeated recordings and annotations can share the same animals. Nothing here establishes caller identity, a listener response, or a biological replication. No change to the progress bar.

## Reproduce the counts

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) (University of New Hampshire and JASCO, NOAA NCEI) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) (J. Miksis-Olds, UNH, JASCO and NOAA NCEI, ONR N00014-20-1-2312, N00014-23-12767 and N00014-24-12740) via @lemonleks #4105, date occupancy of individual candidates at 3 dB attenuation. The source ledger gives credits, archive links and terms. Only derived summaries are used. No audio or underlying tables are redistributed.

From the repository root, run the following with Python 3.11 or later, standard library only.

```sh
python3 -I experiments/lost-days/analysis.py | diff -u experiments/lost-days/result.txt -
```

Expect no differences. The [plan](../../experiments/lost-days/plan.md) pins inputs and rules. The [program](../../experiments/lost-days/analysis.py) checks file digests before counting. Direct shuffles reproduced the analytic means and spreads to within 0.04 date. See the [complete output](../../experiments/lost-days/result.txt).
