# Catch-up forecast: counts before scoring

Printed by `catch_up_forecast.py` at the commit that adds this file, before any held-out score was computed. Inputs as in [the plan](catch-up-forecast-plan.md).

Self-tests (`--test`):

```text
synthetic null world: 1600 intervals, K-over-B leave-one-date-out gain -0.002664 nats/start
synthetic postpone world: 1600 intervals, K-over-B leave-one-date-out gain 0.430291 nats/start
self-tests passed
```

Gate (`--gate`):

```text
S19A: intervals 1002, starts 959, dates 14
S04: intervals 244, starts 234, dates 2
starts per date: 2014-04-16 73, 2014-04-24 23, 2014-04-29 2 (not scored), 2015-03-02 378, 2015-03-19 60, 2015-03-26 184, 2015-03-31 59, 2015-04-01 21, 2015-04-07 13, 2015-04-10 67, 2016-04-12 40, 2016-04-24 6 (not scored), 2016-05-12 18, 2016-05-13 15, 2018-05-20 129, 2018-05-23 105
intervals 1246, starts 1193, dates 16, scored dates 14
same-cluster risk sets: 99 activity clusters with starts; 73 starts alone in their risk set
```

The 73 starts alone in their same-cluster risk set add 0 to every same-cluster gain.

## Added after scoring, following review (21 December 2026)

Everything below was added after the held-out scores were computed. The sections above are unchanged.

**When the scorer was written.** Push times from the fork's activity log (`gh api repos/lemonleks/whales2human/activity?ref=refs/heads/research/catch-up-forecast`): the plan branch was created at 16:17:53 UTC (de81f0e2) and the scorer and counts were pushed at 16:20:40 (c3a50f87). Our local session log, which is not in this repository and cannot be checked here, records the scorer first saved at 16:19:12, run only with `--test` and `--gate` before c3a50f87, and the scored run starting at 16:20:46.

### Scored run (verbatim)

Printed by `"$P" -I experiments/catch_up_forecast.py "$D"` at [c3a50f8](https://github.com/lemonleks/whales2human/commit/c3a50f87), the single scored run. The scorer has not changed since. Timing lines are from `time`.

```text
S19A: intervals 1002, starts 959, dates 14
S04: intervals 244, starts 234, dates 2
starts per date: 2014-04-16 73, 2014-04-24 23, 2014-04-29 2 (not scored), 2015-03-02 378, 2015-03-19 60, 2015-03-26 184, 2015-03-31 59, 2015-04-01 21, 2015-04-07 13, 2015-04-10 67, 2016-04-12 40, 2016-04-24 6 (not scored), 2016-05-12 18, 2016-05-13 15, 2018-05-20 129, 2018-05-23 105
intervals 1246, starts 1193, dates 16, scored dates 14
same-cluster risk sets: 99 activity clusters with starts; 73 starts alone in their risk set
== K over B, tag risk sets: pooled 0.003028 nats/start (date bootstrap -0.005726 to 0.014477); positive on 10 of 14 scored dates; without 2015-03-02 0.008265
   2014-04-16: starts 73, gain -0.012001
   2014-04-24: starts 23, gain -0.065636
   2014-04-29: starts 2, gain -0.000363 (not scored)
   2015-03-02: starts 378, gain -0.008264
   2015-03-19: starts 60, gain 0.005621
   2015-03-26: starts 184, gain 0.023350
   2015-03-31: starts 59, gain 0.032252
   2015-04-01: starts 21, gain -0.025370
   2015-04-07: starts 13, gain 0.054488
   2015-04-10: starts 67, gain 0.005647
   2016-04-12: starts 40, gain 0.004336
   2016-04-24: starts 6, gain 0.003845 (not scored)
   2016-05-12: starts 18, gain 0.013182
   2016-05-13: starts 15, gain 0.014667
   2018-05-20: starts 129, gain 0.008334
   2018-05-23: starts 105, gain 0.002889
== K over B, same-cluster risk sets: pooled -0.000742 nats/start (date bootstrap -0.011562 to 0.012937); positive on 9 of 14 scored dates; without 2015-03-02 0.007734
   2014-04-16: starts 73, gain -0.001287
   2014-04-24: starts 23, gain -0.015385
   2014-04-29: starts 2, gain -0.001152 (not scored)
   2015-03-02: starts 378, gain -0.019018
   2015-03-19: starts 60, gain 0.002461
   2015-03-26: starts 184, gain 0.015838
   2015-03-31: starts 59, gain 0.035262
   2015-04-01: starts 21, gain -0.012124
   2015-04-07: starts 13, gain 0.036365
   2015-04-10: starts 67, gain 0.008087
   2016-04-12: starts 40, gain 0.006969
   2016-04-24: starts 6, gain -0.006983 (not scored)
   2016-05-12: starts 18, gain 0.013113
   2016-05-13: starts 15, gain 0.003417
   2018-05-20: starts 129, gain 0.012284
   2018-05-23: starts 105, gain -0.011975
   S19A starts only: pooled 0.002330
   S04 starts only: pooled 0.005891
== K over W, tag risk sets: pooled 0.001424 nats/start (date bootstrap -0.004903 to 0.009954); positive on 8 of 14 scored dates; without 2015-03-02 0.004565
   2014-04-16: starts 73, gain -0.021974
   2014-04-24: starts 23, gain -0.031454
   2014-04-29: starts 2, gain -0.001229 (not scored)
   2015-03-02: starts 378, gain -0.005349
   2015-03-19: starts 60, gain 0.008389
   2015-03-26: starts 184, gain 0.016070
   2015-03-31: starts 59, gain 0.013562
   2015-04-01: starts 21, gain -0.027816
   2015-04-07: starts 13, gain 0.037445
   2015-04-10: starts 67, gain 0.015141
   2016-04-12: starts 40, gain -0.004576
   2016-04-24: starts 6, gain 0.021298 (not scored)
   2016-05-12: starts 18, gain 0.016903
   2016-05-13: starts 15, gain 0.032169
   2018-05-20: starts 129, gain -0.002755
   2018-05-23: starts 105, gain 0.004736
== K over W, same-cluster risk sets: pooled -0.000869 nats/start (date bootstrap -0.004744 to 0.004634); positive on 6 of 14 scored dates; without 2015-03-02 0.000796
   2014-04-16: starts 73, gain -0.010619
   2014-04-24: starts 23, gain -0.011990
   2014-04-29: starts 2, gain -0.000860 (not scored)
   2015-03-02: starts 378, gain -0.004458
   2015-03-19: starts 60, gain -0.002937
   2015-03-26: starts 184, gain 0.008953
   2015-03-31: starts 59, gain 0.008913
   2015-04-01: starts 21, gain -0.016229
   2015-04-07: starts 13, gain 0.030262
   2015-04-10: starts 67, gain 0.008938
   2016-04-12: starts 40, gain -0.003635
   2016-04-24: starts 6, gain 0.011754 (not scored)
   2016-05-12: starts 18, gain 0.015918
   2016-05-13: starts 15, gain 0.019823
   2018-05-20: starts 129, gain -0.003896
   2018-05-23: starts 105, gain -0.009083
   S19A starts only: pooled 0.001624
   S04 starts only: pooled 0.000606
== W over B, tag risk sets: pooled 0.001604 nats/start (date bootstrap -0.002961 to 0.007296); positive on 7 of 14 scored dates; without 2015-03-02 0.003700
   2014-04-16: starts 73, gain 0.009973
   2014-04-24: starts 23, gain -0.034181
   2014-04-29: starts 2, gain 0.000866 (not scored)
   2015-03-02: starts 378, gain -0.002915
   2015-03-19: starts 60, gain -0.002768
   2015-03-26: starts 184, gain 0.007281
   2015-03-31: starts 59, gain 0.018690
   2015-04-01: starts 21, gain 0.002447
   2015-04-07: starts 13, gain 0.017043
   2015-04-10: starts 67, gain -0.009494
   2016-04-12: starts 40, gain 0.008912
   2016-04-24: starts 6, gain -0.017453 (not scored)
   2016-05-12: starts 18, gain -0.003721
   2016-05-13: starts 15, gain -0.017502
   2018-05-20: starts 129, gain 0.011090
   2018-05-23: starts 105, gain -0.001847
== W over B, same-cluster risk sets: pooled 0.000127 nats/start (date bootstrap -0.008248 to 0.010719); positive on 8 of 14 scored dates; without 2015-03-02 0.006939
   2014-04-16: starts 73, gain 0.009332
   2014-04-24: starts 23, gain -0.003395
   2014-04-29: starts 2, gain -0.000292 (not scored)
   2015-03-02: starts 378, gain -0.014560
   2015-03-19: starts 60, gain 0.005398
   2015-03-26: starts 184, gain 0.006885
   2015-03-31: starts 59, gain 0.026348
   2015-04-01: starts 21, gain 0.004106
   2015-04-07: starts 13, gain 0.006103
   2015-04-10: starts 67, gain -0.000851
   2016-04-12: starts 40, gain 0.010604
   2016-04-24: starts 6, gain -0.018737 (not scored)
   2016-05-12: starts 18, gain -0.002804
   2016-05-13: starts 15, gain -0.016406
   2018-05-20: starts 129, gain 0.016180
   2018-05-23: starts 105, gain -0.002891
   S19A starts only: pooled 0.000706
   S04 starts only: pooled 0.005284
PRIMARY (bands over base): weak or mixed
SECONDARY (bands over window): weak or mixed
-- transfer (tag risk sets), reported
   K over B: fit S19A, score S04 0.010024; fit S04, score S19A 0.001874
   K over W: fit S19A, score S04 0.003884; fit S04, score S19A 0.001076

real	0m41.655s
user	0m41.778s
sys	0m0.174s
```

### Recount (verbatim)

Printed by `"$P" -I experiments/catch_up_forecast_check.py "$D"` after the scored run:

```text
Gains in nats per start
K vs B
  Pooled: tag=+0.003028; same-cluster=-0.000742
  tag bootstrap 95% interval: [-0.005726, +0.014477]
  same-cluster bootstrap 95% interval: [-0.011562, +0.012937]
  S19A: tag=+0.002330; same-cluster=-0.001264
  S04: tag=+0.005891; same-cluster=+0.001398
  2014-04-16: tag=-0.012001; same-cluster=-0.001287
  2014-04-24: tag=-0.065636; same-cluster=-0.015385
  2015-03-02: tag=-0.008264; same-cluster=-0.019018
  2015-03-19: tag=+0.005621; same-cluster=+0.002461
  2015-03-26: tag=+0.023350; same-cluster=+0.015838
  2015-03-31: tag=+0.032252; same-cluster=+0.035262
  2015-04-01: tag=-0.025370; same-cluster=-0.012124
  2015-04-07: tag=+0.054488; same-cluster=+0.036365
  2015-04-10: tag=+0.005647; same-cluster=+0.008087
  2016-04-12: tag=+0.004336; same-cluster=+0.006969
  2016-05-12: tag=+0.013182; same-cluster=+0.013113
  2016-05-13: tag=+0.014667; same-cluster=+0.003417
  2018-05-20: tag=+0.008334; same-cluster=+0.012284
  2018-05-23: tag=+0.002889; same-cluster=-0.011975
  Tag positive dates: 10/14; without 2015-03-02: +0.008265
  Decision: Weak or mixed
K vs W
  Pooled: tag=+0.001424; same-cluster=-0.000869
  tag bootstrap 95% interval: [-0.004903, +0.009954]
  same-cluster bootstrap 95% interval: [-0.004744, +0.004634]
  S19A: tag=+0.001624; same-cluster=+0.000438
  S04: tag=+0.000606; same-cluster=-0.006224
  2014-04-16: tag=-0.021974; same-cluster=-0.010619
  2014-04-24: tag=-0.031454; same-cluster=-0.011990
  2015-03-02: tag=-0.005349; same-cluster=-0.004458
  2015-03-19: tag=+0.008389; same-cluster=-0.002937
  2015-03-26: tag=+0.016070; same-cluster=+0.008953
  2015-03-31: tag=+0.013562; same-cluster=+0.008913
  2015-04-01: tag=-0.027816; same-cluster=-0.016229
  2015-04-07: tag=+0.037445; same-cluster=+0.030262
  2015-04-10: tag=+0.015141; same-cluster=+0.008938
  2016-04-12: tag=-0.004576; same-cluster=-0.003635
  2016-05-12: tag=+0.016903; same-cluster=+0.015918
  2016-05-13: tag=+0.032169; same-cluster=+0.019823
  2018-05-20: tag=-0.002755; same-cluster=-0.003896
  2018-05-23: tag=+0.004736; same-cluster=-0.009083
  Tag positive dates: 8/14; without 2015-03-02: +0.004565
  Decision: Weak or mixed
W vs B
  Pooled: tag=+0.001604; same-cluster=+0.000127
  tag bootstrap 95% interval: [-0.002961, +0.007296]
  same-cluster bootstrap 95% interval: [-0.008248, +0.010719]
  S19A: tag=+0.000706; same-cluster=-0.001702
  S04: tag=+0.005284; same-cluster=+0.007622
  2014-04-16: tag=+0.009973; same-cluster=+0.009332
  2014-04-24: tag=-0.034181; same-cluster=-0.003395
  2015-03-02: tag=-0.002915; same-cluster=-0.014560
  2015-03-19: tag=-0.002768; same-cluster=+0.005398
  2015-03-26: tag=+0.007281; same-cluster=+0.006885
  2015-03-31: tag=+0.018690; same-cluster=+0.026348
  2015-04-01: tag=+0.002447; same-cluster=+0.004106
  2015-04-07: tag=+0.017043; same-cluster=+0.006103
  2015-04-10: tag=-0.009494; same-cluster=-0.000851
  2016-04-12: tag=+0.008912; same-cluster=+0.010604
  2016-05-12: tag=-0.003721; same-cluster=-0.002804
  2016-05-13: tag=-0.017502; same-cluster=-0.016406
  2018-05-20: tag=+0.011090; same-cluster=+0.016180
  2018-05-23: tag=-0.001847; same-cluster=-0.002891
Transfer S19A -> S04: K vs B=+0.010024; K vs W=+0.003884
Transfer S04 -> S19A: K vs B=+0.001874; K vs W=+0.001076

real	0m11.086s
user	0m11.159s
sys	0m0.065s
```

Recount self-test, printed by `"$P" -I experiments/catch_up_forecast_check.py "$D" --test`. It uses the recount's own synthetic worlds, not T-929's, so its gains differ from the scorer's self-test above:

```text
Equal predictors: -1.609438; self gain: 0.000000
null: K vs B LODO gain -0.006261
postponement: K vs B LODO gain +0.251025

real	0m0.548s
user	0m0.611s
sys	0m0.039s
```

Recount gate, printed by `"$P" -I experiments/catch_up_forecast_check.py "$D" --gate`. Its counts match the scorer's gate above:

```text
S19A: 1002 intervals / 959 starts / 14 dates / 77 activity clusters with starts
S04: 244 intervals / 234 starts / 2 dates / 22 activity clusters with starts
pooled: 1246 intervals / 1193 starts / 16 dates / 99 activity clusters with starts
2014-04-16: 73 starts; scored
2014-04-24: 23 starts; scored
2014-04-29: 2 starts; not scored by date
2015-03-02: 378 starts; scored
2015-03-19: 60 starts; scored
2015-03-26: 184 starts; scored
2015-03-31: 59 starts; scored
2015-04-01: 21 starts; scored
2015-04-07: 13 starts; scored
2015-04-10: 67 starts; scored
2016-04-12: 40 starts; scored
2016-04-24: 6 starts; not scored by date
2016-05-12: 18 starts; scored
2016-05-13: 15 starts; scored
2018-05-20: 129 starts; scored
2018-05-23: 105 starts; scored
Same-cluster singleton starts: 73

real	0m0.421s
user	0m0.642s
sys	0m0.026s
```

### Review statements quoted (not recomputed)

Quoted from @siriusfreak's [review](https://github.com/DenisSergeevitch/whales2human/pull/949#pullrequestreview-6445503523) and his corrections [1](https://github.com/DenisSergeevitch/whales2human/pull/949#issuecomment-7921134325) and [2](https://github.com/DenisSergeevitch/whales2human/pull/949#issuecomment-7921456042). We did not rerun these simulations. His leakage point is omitted because he withdrew it.

> - **Power.** I simulated on the observed risk sets, assuming #929's effect (HR 0.79 / 1.26) is real and identical on every date. The expected held-out gain is then about **+0.0068 nats per start (SD 0.0044)**, and the frozen tag-risk-set criteria would pass only **about 33%** of the time (21% for same-cluster sets). Under a zero-effect null the gain averages −0.0025. The observed +0.0030 falls at the 99.5th percentile of the null and the 22nd of the effect, so the data don't separate the two. The result is inconclusive rather than evidence of no forecast. The observed bootstrap interval (width 0.020) is also wider than either simulation gives (mean width 0.016 under the effect). That points to real between-date heterogeneity, beyond sampling noise. For a size target in the next test: doubling the data to ~2,400 starts on ~32 comparable dates would raise the pass rate to about 78%, and tripling it to about 98%.

He corrected the reading in that point ("the data don't separate the two", "inconclusive") in the next comment:

> In the homogeneous simulations, the observed +0.0030 sits at the **99.5th percentile of the zero-effect null** and at the 22nd percentile under #929's effect. So the observed gain is unusual if the bands carried nothing, and typical if the effect were real. The pooled date bootstrap includes 0 mainly because dates differ more than either simulation allows (observed interval width 0.020 vs about 0.016 simulated).

> - **Power is an upper bound.** The "about 33%" pass rate uses the in-sample penalised all-date fit as the true effect (in-sample gain +0.0094), which is inflated by winner's curse. It also ignores the same-cluster criterion, which can't be redrawn jointly with the tag risk sets. So the real chance of passing the full frozen rule was at most about a third. The size target (about 2,400–3,000 starts over 30 or more dates for about 80%) carries the same homogeneity caveat.

### Keyed comparison of the two recorded outputs (added after review)

[catch_up_forecast_compare.py](catch_up_forecast_compare.py) reads the two verbatim blocks above. It compares values under the same key (comparison, risk set, date or summary), not as unordered numbers.

```text
python3 -I experiments/catch_up_forecast_compare.py
keyed values in both outputs 116, differing by more than 5e-7: 0
  pooled and per-date gains (3 comparisons x 2 risk sets): 90
  bootstrap bounds: 12
  by-cohort gains, tag risk sets: 6
  transfers: 4
  positive-date counts: 2
  gains without 2015-03-02: 2
scorer only 20: K/B same-cluster 2014-04-29; K/B same-cluster 2016-04-24; K/B same-cluster positive; K/B same-cluster without 2015-03-02; K/B tag 2014-04-29; K/B tag 2016-04-24; K/W same-cluster 2014-04-29; K/W same-cluster 2016-04-24; K/W same-cluster positive; K/W same-cluster without 2015-03-02; K/W tag 2014-04-29; K/W tag 2016-04-24; W/B same-cluster 2014-04-29; W/B same-cluster 2016-04-24; W/B same-cluster positive; W/B same-cluster without 2015-03-02; W/B tag 2014-04-29; W/B tag 2016-04-24; W/B tag positive; W/B tag without 2015-03-02
recount only 6: K/B same-cluster S04; K/B same-cluster S19A; K/W same-cluster S04; K/W same-cluster S19A; W/B same-cluster S04; W/B same-cluster S19A
```
