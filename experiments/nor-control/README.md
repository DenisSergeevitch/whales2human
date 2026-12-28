# A shared train can lead to the wrong whale

[T-1514](../../theories/current/two-tags-one-lag.md) · [#3758](https://github.com/DenisSergeevitch/whales2human/pull/3758) · @alitsvin with Codex · 27 December 2026

**The one documented pair of lists from two tags on a single whale failed.** Of 171 pairs only 241a/243a passed. The two deployments were days apart and [#2964](../buzz-marks/README.md) already flagged overlapping exports. Excluding 243a left one winner among 153 pairs, **241a/b, two different whales**. The second exclusion was diagnostic after seeing the primary ranks. Removing only the known 248 pairing from contention never changed the winner.

**[Coverage follow-up](coverage.md)** found all 1,615 late 248b queries beyond the documented 248a span. The zero measures a missing opportunity. Among 1,230 directional hits, 1,227 had a start within two seconds.

## How the error arose

[Plan before scoring](plan.md) · [All 684 comparisons](pairs.csv) · [Source audit](provenance.md)

Each of 19 Norwegian 2019 lists queried every other list without a clock offset or depth. Each eligible block of 13 clicks got one vote if all 12 gaps matched anywhere within 5 ms each. Query blocks were disjoint, target blocks could overlap. A pair had to win outright in both directions in both halves of each query's elapsed span and score at least ten times the reversed count (minimum ten hits). The rule sets no minimum fraction of eligible groups matched. Here are the decisive cases.

| Query → target | Early hits / eligible | Late hits / eligible | Reversed early, late |
|---|---:|---:|---:|
| 248a → 248b | 271/862 (31.44%) | 348/951 (36.59%) | 1, 6 |
| 248b → 248a | 611/2291 (26.67%) | 0/1615 (0.00%) | 3, 1 |
| 241a → 243a | 1229/1476 (83.27%) | 1518/2310 (65.71%) | 3, 4 |
| 243a → 241a | 1028/1037 (99.13%) | 1728/1728 (100.00%) | 3, 4 |
| 241a → 241b | 23/1476 (1.56%) | 19/2310 (0.82%) | 0, 0 |
| 241b → 241a | 27/1449 (1.86%) | 22/2206 (1.00%) | 0, 0 |

**Post-review denominator check.** [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3758#issuecomment-8122466413) suggested checking shares after seeing the counts. Requiring at least 2% or 5% in every winning half leaves only the suspected copy 241a/243a. Without 243a neither floor selects a pair. This rejects the mistaken 241a/b assignment but still misses 248. Neither floor was validated on a second double deployment.

Restricting both hits and eligible queries to starts inside the other tag's [minute span](coverage.md), the first three 248 cells are 271/735 (36.87%), 348/951 (36.59%) and 610/1680 (36.31%). One of 611 early 248b hits starts outside that span. Late 248b has **0/0**, an undefined share. The search still allows a match anywhere in the target list. A minute span alone does not establish continuous audio. [Recount](shares.txt) · [Code](shares.py).

248 won three of four searches. Mean gap alone tied 8, 14 and 11 lists for first in those searches. In late 248b, eight lists beat 248a on pace despite 1582 pace hits. The halves need not cover the same hours. Incomplete lists, unequal opportunities and missing simultaneous coverage can break the test even on one wearer. The late zero does not establish a change in sound production.

The [independent recount](ind.md) caught a boundary difference (six late reversed hits for 248a instead of five). We replaced floating timestamps with exact decimal ticks throughout. All 40 overlapping half comparisons now agree including pace. [Rotating gap order](rotate.md) confirms timing structure can survive the count criterion on other pairs. [Tightening to 2 ms](tight.md) reproduced the same winners and failure. The first tight run used floating timestamps. We checked the table again with exact input ticks.

These selected cases reuse earlier evidence, including [#1338](../../theories/current/click-maker.md) and [#3596](https://github.com/DenisSergeevitch/whales2human/pull/3596). There is one known positive and no held-out positive day. The pairs share lists. A population error rate would be misleading. Use this as a warning about dependent records. Neither a shared emitter nor a recipient is assigned. Next require independent time coverage and source labels before testing identity on another double deployment.

## Replay

Python 3.11, NumPy 2.3.5, SciPy 1.17.1. Use Tiago A. Marques's [supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd#L69) and the original tag and annotation teams' [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) file clall.txt from Related Files. Set D to its external directory. The scripts check the digest in the plan. Separate terms unclear, aggregates only.

```sh
E=experiments/nor-control
python3 -IB "$E/search.py" "$D/clall.txt" .005 | cmp - "$E/pairs.csv"
python3 -IB "$E/gate.py" < "$E/pairs.csv"
python3 -IB "$E/search.py" "$D/clall.txt" .002 | python3 -IB "$E/gate.py"
python3 -IB "$E/ind.py" "$D/clall.txt"
python3 -IB "$E/rotate.py" "$D/clall.txt"
git diff --exit-code -- "$E/ind.csv" "$E/rotate.csv"
```

Both gate runs should print 241a/243a twice then 241a/241b twice. The file comparisons should be silent.
