# A companion buzz beats both ascent controls only if a deployment can carry over 39.35% of the weight

T-5966 · [#5966](https://github.com/DenisSergeevitch/whales2human/pull/5966) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/796ee39234b6815d2b9ce32774a05c12077e86d6/experiments/ascent-weight-cap/plan.md) · [Analysis](../../experiments/ascent-weight-cap/analysis.py) · [Output](../../experiments/ascent-weight-cap/result.txt) · Related [#5583](https://github.com/DenisSergeevitch/whales2human/pull/5583), [#5551](https://github.com/DenisSergeevitch/whales2human/pull/5551)

In [the preceding-buzz test](../../experiments/movement-placebo/README.md), an extra flag from another tag raised error against both the target’s own history and a later buzz used as a placebo. Giving more weight to some deployments can turn the comparison around, within narrow limits.

The target is a rise of at least 10 m during the next minute. The earlier buzz is marked during the preceding minute. The later flag lies beyond the outcome and serves only as a timing check. I kept the seven printed block fits and the within-block direction weights fixed across 6,508 eligible minutes.

| Maximum share of any block | Best smaller Brier gain |
| --- | ---: |
| 1/7 | −0.00085340 |
| 1/4 | −0.00023696 |
| 1/3 | −0.00009851 |
| 1/2 | +0.00013292 |
| 1 | +0.00030151 |

The earliest break-even cap is 0.393533076. At that boundary blocks 0 and 3 each receive the full cap, block 4 gets 0.09386 and block 6 gets 0.11908. Both gains must be positive to win. At a one-half cap placing 0.43972, 0.5 and 0.06028 on blocks 0, 3 and 6 does it. Weighting by eligible minute counts instead yields −0.00050111 against history and −0.00019766 against the later flag.

To bound the smaller gain, take a convex combination of the two gains. For that combination, allocate up to the cap in declining score order. Vary the combination through all ranking changes and take the lowest upper bound. Mixing the allocations from the two sides of a tie produces a witness at that bound. Since order is fixed between crossings, only reciprocal cap boundaries and linear zeros are needed.

Block 3 is the sw19_241 pair. Omitting it leaves the best possible smaller gain at −0.00012954. This calculation inherits the buzz repairs, concurrent history issue and attachment limitations described by the parent. No refit or intervention is implied.

## Replay and scope

[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) (Burslem, Miller and Isojunno) and [S148M](../../SOURCES.md#s148m-norwegian-minute-records) (Isojunno and the Norwegian 3S and earlier field teams) and [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) (Wensveen et al., 3S-2019-OPS) via @eugeneasib’s #5583 block losses. Optimize a common cap on block weights. All observations were used before. Code checks derived input bytes against the [plan](../../experiments/ascent-weight-cap/plan.md) and runs without external packages or manual steps. From the repository root use Python 3.11 or later.

```sh
python3 -I experiments/ascent-weight-cap/analysis.py
```

Compare with [the complete output](../../experiments/ascent-weight-cap/result.txt). Exact rational upper bounds and feasible allocations agree at every tested cap. Without block 3 even unrestricted weights fail. This optimizes a descriptive mixture of seven fixed-fit block scores. The companion mark does not establish arrival or hearing.

**Next test.** Evaluate fixed deployment weights on more synchronized pairs with verified buzz timing and measured prior movement.
