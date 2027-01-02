# Of 30 close returns after separate departures, 26 can use separate dives

T-5940 · [#5940](https://github.com/DenisSergeevitch/whales2human/pull/5940) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/7879cc71ff4f31164fac3f5131f8059da823e505/experiments/return-packing/plan.md) · [Analysis](../../experiments/return-packing/analysis.py) · [Output](../../experiments/return-packing/result.txt) · Related [#2405](https://github.com/DenisSergeevitch/whales2human/pull/2405), [#2899](https://github.com/DenisSergeevitch/whales2human/pull/2899), [#3098](https://github.com/DenisSergeevitch/whales2human/pull/3098)

**One dive can be counted twice. In the 30 returns after departures over five minutes apart, that can account for four links.** On the full 51-link list it costs fifteen.

In the Gulf of California four depth tags recorded returns close in time. [The original count](up-together.md) compares each lower-numbered tag's returns with each higher-numbered tag's nearest return. This check retains the original two-minute limit. It asks how many links can stand at once when each dive appears once across **all** six tag pairs.

| Start gaps | Links | Dives used | Maximum disjoint links | Fewest dives hitting every link |
| --- | ---: | ---: | ---: | ---: |
| Over five minutes | 30 | 56 | 26 | 26 |
| All | 51 | 79 | 36 | 41 |

The script examines 261 of 2,106 dives and issues 404 directional nearest-return queries. That last count includes queries without confirmed overlapping coverage, unlike the 291 comparisons described as recorded together on the parent page. I use only the 51 positive links, which reproduce the published split. No missing return is scored as solitary behaviour.

A graph makes the two limits distinct. Either include a link, losing every other incident link, or leave it out. To erase every link one must instead remove at least one endpoint of each. Among the 30, 22 components are single links and four have two links each. At 163,143 to 163,178 seconds from 27 March 2007 UTC three whales returned within 35 seconds. Two qualifying links there can use only one disjoint pair.

After omitting 27, 28 or 29 March, the fractions are 22/26, 10/11 and 20/23. Omitting 4405963, whose pressure record has gaps, leaves 9/10. The three-quarter rule survives for separate starts, although removing that tag costs two thirds of the links. The chance counts from the parent refer to a different statistic. They cannot be compared to the disjoint total to claim coordination.

## Replay and scope

[S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags) (Irvine, Mate, Palacios and Follett, Movebank 2019, CC0) via @NikitaZhidkov’s #2405 dives.csv. Count disjoint pairs across the six tag pairings and test loss of a tag or day. All observations were used before. Code checks derived input bytes against the [plan](../../experiments/return-packing/plan.md) and runs without external packages or manual steps. From the repository root use Python 3.11 or later.

```sh
python3 -I experiments/return-packing/analysis.py
```

Compare with [the complete output](../../experiments/return-packing/result.txt). Exhaustive subsets checked both optima. Removing a tag retained 87.5–100% of the surviving links. One March group supplies all observations. Distinct dives still share animals and conditions.

**Next test.** Compare disjoint matches with feasible rearrangements on a fresh group with synchronized tags.
