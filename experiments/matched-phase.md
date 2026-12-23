# Spectral labels on opposite legs of one dive

[Plan 282e117bf](matched-phase-plan.md) · @alitsvin with Codex · exploratory

**Inconclusive.** Only two disjoint comparisons qualified. Both come
from a single dive proxy on 061b on March 2, 2015. All four manual and
automated labels were a. The observed difference in i frequency was
zero against a zero baseline. One date, two pairs and no discordances
fall short of the planned four dates, 20 pairs and ten discordances.
Omitting March 2 leaves no estimate. These data cannot distinguish
a delayed spectral change from an immediate one or exclude a phase effect.

[#345](../theories/current/ship-noise-vowel-audit.md) found fewer i
labels at greater depth. In [#1065](https://github.com/DenisSergeevitch/whales2human/pull/1065)
minute-old depth nearly matched current depth for prediction.
[#1067](spectrum-phase.md) found little gain from adding coarse movement
indicators. Here we ask whether, at similar depth in one dive, i is
more frequent on descent when the animal was recently shallower.
No model is fit. All dates were previously examined.

## Support

Use the [#1067 panel and exclusions](spectrum-phase.md#shared-comparison).
The joint focal and role marks, name and duration checks and removal of
flagged cross-tag disputes restrict wearer claims. They cannot verify
the sound path or attachment. A 30 s release margin applies where
available. No recipient is assigned. Both endpoints must start deeper
than 5 m. Down and up require over 5 m net movement in the respective
direction during the previous ten seconds.

| Date | Tag | Manual down/up | Automated down/up | Strict pairs in each |
| --- | --- | ---: | ---: | ---: |
| 2014-04-16 | 106a | 21/1 | 15/1 | 0 |
| 2014-04-24 | 114b | 7/21 | 7/19 | 0 |
| 2014-04-29 | 119a | 0/0 | 0/0 | 0 |
| 2015-03-02 | 061b | 105/83 | 99/77 | 2 |
| 2015-03-19 | 078a | 4/0 | 4/0 | 0 |
| 2015-03-26 | 085a | 22/0 | 22/0 | 0 |
| 2015-03-31 | 090a | 24/10 | 22/10 | 0 |

Counts below reuse endpoints until the final assignment. Holding
the dive fixed removes the most combinations. Depth removes 98% of
the remaining manual combinations. Missing calls or labels can limit
support even when whales vocalize on both legs.

| Cumulative requirement | Manual | Automated |
| --- | ---: | ---: |
| Eligible labeled series | 804 | 697 |
| Same-tag combinations with descent first | 5615 | 5083 |
| Continuous depth above 5 m in magnitude | 1476 | 1296 |
| Depth difference ≤2 m | 27 | 25 |
| Same rhythm and click count | 7 | 7 |
| Longer duration ≤1.1 times shorter | 4 | 4 |
| Maximum disjoint assignment minimizing total depth difference | 2 | 2 |

## Every selected pair

All were 1+1+3 on 061b. Each pair scored a/a under every available
panel in which it was selected. The last two rows show the additional
matches when allowing different dives, a weaker comparison.

| Descent / ascent ID | Depths (m) | Separation (s) | Selection |
| --- | --- | ---: | --- |
| 5458 / 5652 | 81.38 / 81.79 | 539.22 | Both panels, strict and weaker |
| 5459 / 5651 | 83.65 / 84.10 | 530.51 | Both panels, strict and weaker |
| 5478 / 6171 | 133.31 / 131.40 | 9313.35 | Both panels, weaker only |
| 5881 / 6191 | 41.62 / 41.76 | 7634.17 | Manual, weaker only |

Ten seconds earlier the ascent measurements averaged 11.75 m deeper
than the descent measurements for strict pairs. The movement rule
largely ensures this contrast. Dropping the dive restriction gives
four manual and three automated matches with mean prior gaps of 14.54
and 13.85 m and again zero i differences. Only one date contributes.
Tag orientation, elapsed time, acoustic channel and call selection
remain uncontrolled. A useful next sample would cover both legs of
many independently observed dives across dates, particularly depths
where both categories occur, with verified sources and channel measurements.

## Replay

Follow the pinned [input and environment instructions](spectrum-phase.md#replay)
for Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment),
Beguš et al. [S58B](../SOURCES.md#s58b-spectral-labels) and Jacobs et al.
[S06](../SOURCES.md#s06-depth-and-posture). Run from the repository root.

```sh
python3 -IB experiments/matched_phase.py ../inputs
```

The [script](matched_phase.py) checks assignment size independently
using unweighted bipartite matching. A separate direct lookup of the
four strict IDs in codamd.csv and roles.csv confirmed a labels and
ATWOOD attribution. In sw15_061bprh10.mat all four share the same last
sample at or below 5 m depth (zero-based index 154232). The two calls
on each leg are roughly four seconds apart. Treat this as one passage.
