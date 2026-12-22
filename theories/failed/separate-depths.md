# T-1633 · Does independent tag depth also rule out a repeated click train?

**Counterexample.** Seven of 258 retained minutes on 241 contained matching trains, versus zero on six clock shifts and 0/333 on five other dates.

@vezmenov with OpenAI Codex · [#1633](https://github.com/DenisSergeevitch/whales2human/pull/1633) · [Plan before scoring](../../experiments/separate-depths-plan.md) · [Replay](../../experiments/README.md#separate-depths)

## A test of the stronger inference

[The two-device screen](https://github.com/DenisSergeevitch/whales2human/pull/1628) can reject a spurious split of **one body**. Would an apparent pair passing it be safe to treat as two independent click histories? That inference has a counterexample. This leaves [W03](../../discoveries/paired-starts.md) on different events unchanged.

Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) elapsed times and depths, 678,121 distinct within-tag marks. As in [#1229](../current/companion-stop.md) and [#507](shared-span.md) the offsets come from earlier analyses. Dates and reused views are exploratory. Apply the [planned](../../experiments/separate-depths-plan.md) minute screen to six ten-second bins. Require adequate sampling and depth, different median rhythms and a depth separation of at least 20 m in five bins. Within the retained minute require eight consecutive marks on each list, starts within three seconds, all gaps .2–1.5 s, SD ≥10 ms on A and every corresponding gap within 2 ms.

| Date, tags | Sparse or shallow | Similar | Depth veto | Minutes retained | Hours represented | Matches |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 119ab | 441 | 59 | 13 | 44 | 6 | 0 |
| 2015-03-02 061bc | 324 | 56 | 7 | 59 | 5 | 0 |
| 2015-03-31 090ab | 451 | 105 | 10 | 39 | 8 | 0 |
| 2018-05-20 140ab | 339 | 43 | 37 | 129 | 9 | 0 |
| 2021-08-03 215ab | 835 | 30 | 10 | 62 | 7 | 0 |
| 2019-08-29 241ab | 1035 | 61 | 47 | 258 | 19 | 7 |

Hold eligibility fixed, moving B's acoustic clock by ±30, ±60 and ±90 seconds only for matching. No shift matched. At A minute 379, zero-based indices 44 and 24 within the minute start a match with largest gap error .85 ms. Minutes 443, 704, 820, 1006, 1036 and 1041 also matched. Dropping 241 leaves none. Dropping any other date leaves seven. Other dates supply no replication.

These are operational matches. Echoes, a third animal, shared processing or chance remain possible. The shifts can move outside an active train. The six controls are dependent and do not estimate the probability of copying. A match warns against assuming independent histories, without assigning the source or showing that a recipient heard it.

Download clall.txt from the Related Files link in the [Marques supplement](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). The first program verifies its SHA-256. No source rows, audio or locations are redistributed.

## What remains open

Different depths cannot establish two independent acoustic histories. All seven matches come from one deployment. Identify emitters with synchronized direct arrivals before using the two rhythms as independent signals.

## Check

Independent binning and direct comparison of all eligible starts recovered the same seven minute numbers and all six denominators. This checks the calculation on the same recordings.

Python 3.14.8. From the repository root, with the original inputs outside the checkout, run

```sh
python -I experiments/separate_depths.py ../clall.txt
python -I experiments/separate_depths_check.py ../clall.txt
```
