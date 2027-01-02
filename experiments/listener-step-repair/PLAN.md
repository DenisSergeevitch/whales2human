# T-1816 · Do the repaired coda times change when a forecast qualifies?

**Retrospective method check.** @Shetalin with OpenAI Codex. Both counts were known before this public plan. [T-1816](../../theories/failed/heard-codas-next-move.md) by @yesetsissenov asked whether codas marked from another whale help forecast the wearer's movement over 10 and 60 seconds. [The timing audit by @aumkara](https://github.com/aumkara/whales2human/blob/5df29e04474654c38308ec8e39ee5b7bde897cfc/theories/current/listener-when.md) found that 1,374 of 1,923 selected moments need an end at or after the decision. It left the count after the row repairs open. Here the prediction under test is that the **same moments** still need a later end. A split row might shift the five-second grid, break a chain or change when its sixteenth step becomes available.

## Fixed inputs

Compare [S19A](../../SOURCES.md#s19a-retagged-deployment) with the default output of [both repairs](../s19a-rows/README.md) by @sergey-nechaev, using [S5064R](../../SOURCES.md#s5064r-s19a-repair-list). Check SHA-256 before counting.

```
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  original
8351d107d0d365ebe27d778b8a428c37c540effe7d870628b4e52e71407d9de4  both
```

One instrument per reused Dominica date, no training or reserved dates. The table gives date, key, on and off in local seconds, then **original only** checks for other and wearer codas, selected moments, moments requiring a late end, and waits of at least 60 seconds. Use the same [tag bounds](https://github.com/aumkara/whales2human/blob/5df29e04474654c38308ec8e39ee5b7bde897cfc/experiments/listener-when-plan.md) on both versions. No other changes to the annotations or boundaries.

```
2014-04-16 14_106a 9925 30598 20 23 31 19 3
2014-04-29 14_119b 0 31572 40 54 59 49 10
2015-03-02 15_061b 0 26738 857 406 793 515 53
2015-03-19 15_078a 0 35538 112 70 102 55 9
2015-03-26 15_085a 0 34153 227 199 291 245 40
2015-03-31 15_090b 0 32423 255 40 180 146 26
2015-04-01 15_091b 5373 29500 74 54 103 66 11
2015-04-07 15_097a 0 23060 29 15 41 26 3
2015-04-10 15_100b 0 33917 115 55 96 68 9
2016-04-12 16_103a 0 22118 87 47 132 112 22
2016-04-24 16_115b 0 2908 37 7 38 24 6
2016-05-12 16_133a 0 22222 20 30 27 25 5
2016-05-13 16_134a 0 13194 25 17 30 24 6
```

1. Key by the last two characters of Date, underscore and Tag after its first two characters. Drop empty Focal. Start at TsTo. End at TsTo plus the sum of ICI1 through ICI40 with blanks zero. Round each decimal time once to microseconds, halves up. Sort within key by start, end, Focal (0 other, 1 wearer), then by type. Give priority in sequence to the prefix 1+1+3 in guy_coda_type, prefix 5R, four clicks, at least six clicks, rest. Keep the first row and starts at least 10 ms after the preceding start in this sorted list **before** deletions. Then require start ≥ on and end < off.
2. Follow the [exchange rule](../listener-plan/listener.py) and [timing calculation](https://github.com/aumkara/whales2human/blob/5df29e04474654c38308ec8e39ee5b7bde897cfc/experiments/listener_when.py). Sort ends of both roles. Gaps over 60 s break a chain. Take whole seconds r from floor(first end) + 5 in steps of five through floor(last end) + 5 inclusive. Require r ≥ 40 and r + 60 < off − 5. Drop chains with fewer than 16 steps. Keep the ordered step lists, including steps that could fail the next screen.
3. Forecast time t is r rounded down to a multiple of five. Require t ≥ on + 45 and t + 65 < off − 5. For 15_078a drop t if t − 10 ≤ 3999 ≤ t + 31. Check for duplicate t on a date. Mark each role if it has an end in [t − 5, t). A missing mark does not establish silence or tell us who heard a sound.
4. Unknown sensor screens only remove steps or moments. The first screen acts before the 16-step test, the last after it. For each date compare the original upper count to the published total. If equal, every counted step must survive. Check that the first 16 steps of every retained chain are among those mandatory steps. Otherwise stop short of identifying the published selection this way.
5. For a surviving step r and the sixteenth surviving step u in its chain, take the first end at or after max(r,u) − 5. Compare this end with t. Count delays below 0, from 0 to <10, 10 to <60, and ≥60 seconds. Check equality at t separately. Also count late ends if the threshold were just r − 5 on the same selected moments. Compare exact end times and role flags separately from delay classes.
6. Stop the transfer if the ordered possible steps, grid times or known screens differ. Check the original date totals and all four role-by-delay rows in the timing audit. A single changed late flag defeats exact transfer. For a stronger check with arbitrary **common** sensor exclusions, test each retained r against every possible u from position 16 onward. Fifteen predecessors can always include r when it comes earlier. One differing delay class defeats that stronger claim. Report by date and repeat the count without 2 March 2015.

This is exact bookkeeping on fixed labels. It does not measure a response, validate a sensor screen, identify the caller or rerun the shifted-stream comparison. No inference from the number of overlapping moments or possible pairs to a whale population.
