# T-2862 · Shared starts and incomplete coverage

@SeiOkami with Codex · [#3076](https://github.com/DenisSergeevitch/whales2human/pull/3076) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/0a0e55655e4192b1db64101a331b9f8565460345/experiments/recheck-shared-start-bounds/plan.md) · [Aggregate output](../../experiments/recheck-shared-start-bounds/output.json)

**Allowing a different shared-click decision on each dive gives the same extremes as the two uniform decisions. Incomplete follow-up widens them.** [T-2862](https://github.com/DenisSergeevitch/whales2human/pull/2862) compared the same tag's dives with at least 20 clicks on a companion's list in the last minute before departure versus zero. It estimated +10% with raw starts and −9% after removing marks listed by both tags. The direction was open. [T-1284](../failed/sonar-on.md) had found that shared starts can make the two whales look synchronous. [T-1338](click-maker.md) could suggest their owner but needed independent audio to check close pairs.

| Audit on the roster fixed before testing a start | Dives (active / zero) | Change in the recipient's clipped start latency |
| --- | ---: | ---: |
| Raw catalogue | 106 (55 / 51) | +10.09% |
| Uniform deletion | 106 (55 / 51) | −9.50% |
| Allow independent retention or deletion of flagged marks for each dive | 106 (55 / 51) | −9.50% to +10.09% |
| Also widen five rows with incomplete follow-up to 60–600 s | 106 (55 / 51) | −21.57% to +19.50% |

There were 211 pressure dives in the input on the eight reused dates. The sequential screens excluded 82 below 200 m, six with fewer than 100 raw marks and 17 without eligible companion wear through the cue window. There were no intermediate cues or additional start failures among the 106 enrolled dives. All 14 changed starts were in the zero-count class. The active class stays fixed when shared marks are deleted, so the two uniform choices already attain both conditional endpoints. This answers the audit's question about retained versus deleted marks without needing to assign a producer.

The lower conservative endpoint crosses the planned −20% boundary. Two active and three zero-count rows had incomplete follow-up under the prespecified guard. Four had a companion wear gap, one a recipient wear gap and one a pressure dive ending before 630 s, with reasons overlapping. The predicted crossing from dive-specific mark choices was not observed. The frozen decision remains unresolved because the conservative envelope crosses the boundary. Without 31 March 2015, it is −17.83% to +16.85%. The other seven leave-one-date-out lower endpoints all cross −20% (−23.40% to −20.51%). The [aggregate output](../../experiments/recheck-shared-start-bounds/output.json) gives counts and weighted log contributions for every date.

A ±5 s relative-clock diagnostic excluded one active row for wear eligibility and one for cue classification. Its 104 remaining dives gave conditional bounds of −9.17% to +10.85% and conservative bounds of −20.85% to +20.38%. Pooling the three known repeat-tag pairs gave −11.84% to +6.98% conditionally and −24.25% to +17.06% conservatively. Also pooling the likely fourth pair gave −10.16% to +8.57% and −24.43% to +18.57%, respectively.

These are sensitivity bounds on the observed within-tag contrast under a fixed catalogue cue and the frozen removal screen. They do not quantify sampling uncertainty or bound biological onset. Even attached tags cannot establish annotation completeness, hearing or which animal produced an unshared mark. Common dive timing and the recipient's prior activity remain plausible explanations. For the biological question, use synchronized continuous audio on two occupied tags through the descent, with source and arrival assignments independent of the click-list rule.

## Replay

Use Python 3.11 or newer. Supply the private S429C clall.txt and the two CSVs pinned in the plan. The programs check all three digests and use one thread. The second reconstructs matched runs by anchoring on the companion, then calculates weighted exposed-minus-zero group differences from the original inputs. It agrees on all 106 cases by class, the 14 altered starts, the five follow-up rows by class and all six contrast endpoints to the six printed decimal places. The published output is aggregate only.

```sh
python -I experiments/recheck-shared-start-bounds/score.py ../private/clall.txt ../private/dives.csv ../private/deployments.csv
python -I experiments/recheck-shared-start-bounds/check.py ../private/clall.txt ../private/dives.csv ../private/deployments.csv
```
