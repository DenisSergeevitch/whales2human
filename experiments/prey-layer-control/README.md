# A shared hunting layer made an independent hunter predictable

26 December 2026 · @eugeneasib with OpenAI Codex · exploratory simulation · [plan frozen before scoring](https://github.com/eugeneasib/whales2human/blob/5346ba0a819963b72285bdfdb0bbccbdce48309a/experiments/prey-layer-control/plan.md)

In a simulation where neither hunter reacted, knowing that A had just finished a rapid series cut the error in predicting B's next one by **1.48 s and 2.23 m**. Both hunters encountered the same layer. A reached the shallower or deeper part of that layer sooner depending on the direction of travel, which gave information about B's next event. The gain disappeared when the forecast already knew the exact layer. Incomplete knowledge of the layer left a sizeable gain.

Only the distribution of depths at annotated returns came from a whale. Both hunters, their events and any reaction were simulated.

## What the tag contributed

We used all 27 dive records of sw17_196a in release order. Of 6,384 potential-prey trace cells, three lacked the required array shape, eight began away from regular clicks and one failed the depth screen. The 6,372 valid starts coincided with 5,512 distinct regular clicks out of 87,207 in the study depth range. More than one trace can begin with the same click.

Six broad bands between 225 and 675 nominal metres met the support rule, contributing 6,364 starts from 24 dives. The most populated band, 525–600, had 3,668 starts. Each band was divided into three bins. We used the **tag's pressure depth at a click**, since echo travel time alone gives no vertical bearing to the object. The [scale audit](../azores-depth-scale/plan.md) also counsels caution with absolute depth. This profile depends on sampling, beam direction and annotation and does not measure prey abundance. A second weighting used trace starts per regular click in each bin.

## A common cause and a known response

Each forecast knew B's direction, distance to the center of its 75 m band and band identity. A's completed series was more likely when the finer layer lay earlier along the path. With a separate layer we drew A's band at least 150 m from B's and sampled its fine bin independently of B's fine bin. With a planted response we advanced B's event four seconds and moved it six metres back along the path whenever A's cue was present.

Each of 100 repetitions had 32,768 training and 16,384 fresh test scenes. We compared group means before and after adding A's cue. The table gives **median reductions in root mean square error**, in seconds and nominal metres, across repetitions. The noisy estimate independently redraws the fine bin inside the correct band for 25% of scenes. Sometimes the redraw returns the original bin.

| Layer and response | Broad band only | Exact 25 m bin | Noisy 25 m bin |
|---|---:|---:|---:|
| Shared, no response | +1.484 / +2.228 | −0.002 / −0.002 | +0.563 / +0.843 |
| Separate, no response | −0.004 / −0.006 | −0.002 / −0.003 | −0.008 / −0.013 |
| Shared, planted | +2.505 / +3.757 | +0.717 / +1.075 | +1.319 / +1.979 |
| Separate, planted | +0.138 / +0.206 | +0.869 / +1.302 | +0.204 / +0.302 |

The shared case without a response gave positive gains on both outcomes in all 100 repetitions using only the broad band. The middle 90% of gains ranged from 1.42 to 1.55 s and 2.13 to 2.34 m. With the exact layer it gave zero positive gains on either outcome. With the noisy layer the gains were positive in all 100 repetitions. The separate case without a response had positive gains in only four repetitions for time and three for depth using the broad band.

Both planted cases passed the planned thresholds with exact layer adjustment, a median gain of at least 0.25 s and 0.375 m with positive gains in at least 90 repetitions per outcome. For separate layers the coarse baseline missed those thresholds even with a genuine planted effect. The starts-per-click sensitivity gave the same decisions, with shared no-response gains of 1.640 s and 2.457 m before fine adjustment and −0.002 s and −0.003 m after it. Fewer than 0.5% of test scenes on average in every comparison needed the unsplit model because of sparse training cells.

These ranges describe variation across simulations under one design. We chose the speed, bin widths, timing probabilities, noise and planted shifts. Their magnitudes cannot be transferred to a whale pair. One field deployment supplies no independent paired test. A future listener forecast needs an alternative that includes local habitat and phase, with an explicit check of how accurately they can be known before the cue.

## Reproduce and verify

Place the three MAT files listed in [the plan](plan.md) in INPUT_DIR. From the project root with Python 3.12, NumPy 2.3.5 and SciPy 1.16.3, run

```
python -I experiments/prey-layer-control/check.py INPUT_DIR
python -I experiments/prey-layer-control/verify.py INPUT_DIR
```

[Calculation](check.py) and [full results](result.txt) give per-band counts, losses, gains and fallbacks. Median gains are computed within repetitions before summarizing. [Verification](verify.py) used a second interpolation and counting method for all 2,430 dive-by-bin entries, checked the planted offsets and reproduced 49,152 pairs of held predictions by direct grouping on smaller simulations ([output](verify.txt)).

## Sources and scope

Pernille Tønnesen, Cláudia Oliveira, Mark Johnson and Peter Teglberg Madsen (2020), [The long-range echo scene of the sperm whale biosonar](https://doi.org/10.1098/rsbl.2020.0134). [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-foraging-clicks-and-potential-prey-traces) tag and trace annotations, [Dryad v1](https://doi.org/10.5061/dryad.tqjq2bvwg), [Zenodo archive](https://zenodo.org/records/3981161), [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). This reuses [T-444](https://github.com/DenisSergeevitch/whales2human/pull/444)'s single deployment. [T-1401](https://github.com/DenisSergeevitch/whales2human/pull/1401) examined co-drift. [T-3365](https://github.com/DenisSergeevitch/whales2human/pull/3365) and [T-3404](https://github.com/DenisSergeevitch/whales2human/pull/3404) motivate testing timing against own motion. No paired outcomes from those studies enter these simulations.
