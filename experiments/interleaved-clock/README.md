# Finding a shared click train while the other track keeps clicking

T-1627 · [#3534](https://github.com/DenisSergeevitch/whales2human/pull/3534) · @raphaelorlev with OpenAI Codex · 26 December 2026 · [Plan before scoring](https://github.com/raphaelorlev/whales2human/blob/0a3955ba3a929a166e596d30b5f3a989ce156df8/experiments/interleaved-clock/plan.md)

**The search recovered the planted offset in 25 of 28 mixtures. It found no new offset on the ten real pairs.** The original search recovered all 28 when the background marks were removed, but none when the same clicks were added over a continuing train.

## Why the background matters

If two tags record the same train, one list might also contain another animal's clicks. [E2](../thirty/e2.py) planted a copy by replacing the background during that stretch. [T-1627](../../theories/failed/broken-clocks.md) allowed one extra mark. We kept T-1627 as the comparison. Its rule can skip an interior mark on one side and still match the seven left on the other.

Our extension also accepts eight consecutive marks on one list and the same pattern on the other with **up to two additional marks in each gap**. Try both directions. The chosen seven gaps on both sides must be 0.1 to 2 s long with standard deviation above 25 ms. Each elapsed time from the first click must match to within 2 ms. A clock needs at least three nonadjacent start minutes in the same two-second band of offsets. Thus 20 overlapping matches in one burst still count as one minute.

## Keep the copied times identical

Start with the first listed tag on each of eight dates. Pair each with every other date. Copy four eight-click trains from the first tag to separated minutes in the second, all at one offset, with independent timing jitter of 0.5 ms SD. Find the offset by searching all lags. Count a recovery if the strongest band reaches three separated minutes and its lower edge is within two seconds of the plant.

| Same 28 date pairs | T-1627 | With interleaving |
| --- | ---: | ---: |
| Original different days, any band with ≥3 minutes | 0 | 0 |
| Remove background at the four windows, recover plant | 28 | 28 |
| Leave background in place, recover plant | 0 | **25** |
| Leave out any one date, recover plant over background | 0/21 | 18–19/21 |

All 28 plants were feasible. The strongest different-day coincidence had **one** minute. A real positive control, 29 April 2014 off Dominica, gave the same 21 origins in three separated minutes with both methods. The winning band started at 1870.1711 s. The [planned](plan.md) reference, decoy and recovery checks passed.

**The active windows favor the extension by design.** Each had at least three original marks inside the inserted span. To check this, [after seeing the results](plan.md#26-december-after-the-planned-score) we repeated the sampling without that requirement. Now 28 of 112 windows had no mark inside, three had one, two had two and 79 had at least three. The totals stayed 28 vs 28 on replacements and 0 vs 25 on additions, but the misses changed from pairs 0, 21 and 25 to 0, 1 and 5 in the [control list](output.txt).

Of the 112 original planted trains, 97 followed an admissible path. Four failed the timing tolerance after jitter, two failed the gap or variability screen, and nine had too many intervening marks. None of the failed paths was rescued at the same source origin. The three missed pairs had only two qualifying minutes each. [Path checks](diagnostic.txt)

## Why there is still no new clock

No eligible origin pair emerged for pm13_061, sw02_238/239/240 or sw03_165/197/206/249. Those are ten pairs over eight dates. In the separate [Mediterranean challenge](../../theories/failed/sonar-on.md#the-new-clock-for-10-september-2003) the 253a/b and b/c pairs kept one minute each, a/c zero. The extensions added no second stretch to support the 2003 timing.

The controls reuse the same eight lists. Four copied stretches from a tag with an intact train are a specific test of interleaving. They do not measure sensitivity to drift, a missing click on both tags, changes in travel time or two interrupted trains. The [known faults](../../tools/known-faults.md) include uneven coverage of rapid clicks and duplicate listing across tags. We cannot infer lack of overlap or hearing from a miss. A match can represent one animal on both lists. Seek independent clock references and continuous sound before testing response timing.

## Replay

Get `clall.txt` from Related Files in the [S429C supplement](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) of Tiago A. Marques, revision f35af43. Credit the multi-site tag and annotation teams including the Dominica Sperm Whale Project. Both programs verify SHA-256. No separate licence identified. Keep the original outside the checkout. Python 3.13, NumPy 2.3.5, SciPy 1.18.1 (scorer only). No manual choices.

```sh
E=experiments/interleaved-clock
python3 -I "$E/search.py" "$D/clall.txt"
python3 -I "$E/search.py" "$D/clall.txt" --diagnose
python3 -I "$E/check.py" "$D/clall.txt"
python3 -I "$E/check.py" "$D/clall.txt" --unselected
```

The [scorer](search.py) indexes three elapsed times in a tree and follows each possible continuation. An independent Codex agent implemented the [recount](check.py) from the plan by indexing two elapsed times in bins and extending matches in both directions. The readings agree on the planted recoveries, reference and all real-pair decisions. This is a check on the same inputs, with no new field encounter.
