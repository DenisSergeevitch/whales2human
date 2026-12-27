# Shared omissions let one source pass two grouping checks

**One simulated emitter passed the timing, direction and membership checks in 358 of 512 minutes when each emission supplied either the direct path or a lateral reflection to both receivers.** With both paths available before independent receiver losses the same rules gave 0 of 512. Two real simulated emitters gave 511 of 512. All these counts assume that the waveform echo screen **does not flag the arrival**. That assumption has not been tested on recorded sound here.

[Plan](plan.md) · [Cell counts](result.txt) · [Movement and hunting guide](../../theories/current/listener-summary.md) · @eugeneasib with OpenAI Codex. This is an offline HEAR calibration. No field recordings were used.

## What is being compared?

[T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) follows labelled trains across two receivers. [T-3238](https://github.com/DenisSergeevitch/whales2human/pull/3238) forms fresh groups by direction. [T-3249](https://github.com/DenisSergeevitch/whales2human/pull/3249) asks if the same marked arrivals agree, including a second tilt. Its plan already describes a single emitter with different missing paths. Here we put times and directions on that rival and test how much the two groupings share. [T-3109](https://github.com/DenisSergeevitch/whales2human/pull/3109) also uses synthetic paths, with a different array and selection question.

A source moves parallel to an ideal reflecting wall or stays still. The image point supplies the reflected arrival. Before simulating either extraction we remove arrivals separately by receiver, sharing those losses across algorithms. The two algorithms then get separate time and angular errors. One keeps labels by **path** (X), while the other regroups without labels (Y). Both use the full two-link rule. Each has to find a unique partner in each direction, rejecting many cross-path competitors. A stricter nested check then tests held-late timing, lag contrast, angular uncertainty and matching click membership across both alternative tilts. We explicitly grant full-file activity, accepted quality and a clear waveform tail. See the [exact recipe](plan.md).

| Simulated regime | Both X and Y | Stable given clear tail | Interpretation |
|---|---:|---:|---|
| One emitter, direct only | 0/512 | 0/512 | Negative control |
| One emitter, direct and reflected paths both offered | 0/512 | 0/512 | Competing links can veto one another |
| One emitter, exactly one path offered per click | 498/512 | 358/512 | Stress case with shared omissions |
| Two independent emitters | 512/512 | 511/512 | Positive control |

X and Y always returned the same binary decision in this simulation. The 20 s wrong-clock X control never passed, nor did the 10 s membership shift among eligible comparisons. Passing a timing control cannot establish that two physical sources were present.

## Dependence test

Within each one-source cell the primary statistic is the fraction passing both X and Y minus the product of their separate pass fractions. We average the twelve cells equally. The labels and regrouping are compared **before** the nested check, which already requires both. The two halves use disjoint pseudo-random seeds. Each seed is reused across sixteen conditions. There are 128 seed units, not 2,048 independent encounters.

| Seeds | Mean excess | Leave one seed out | Pair Y with next seed |
|---|---:|---:|---:|
| 102000–102063 | +0.009766 | +0.007559 to +0.009910 | −0.000651 |
| 102064–102127 | +0.007446 | +0.005123 to +0.007559 | −0.000366 |

The planned positive excess held in both halves, and the cyclic comparison did worse. **Only two of twelve one-source cells contributed in each half**, both in the exclusive regime with a 35% miss rate. At 5% loss the two checks passed together every time in that regime, so even perfect agreement adds zero to this statistic. The small mean excess should not be read as a small chance of error. The shared availability model and clean angular separation make this a deliberately severe test of treating agreement as independent.

The 358 consist of 174 and 184, including all 256 low-loss exclusive scenes across both halves. This is a constructed counterexample. The wall, mutually exclusive paths, retained labels and untriggered tail screen could all be unrealistic at Blake Escarpment. No site-specific probability, number of animals or listener response follows. A field test would need independent evidence for path visibility and the waveform veto under partial reflections.

## Replay and checks

Python 3.11+ standard library only, from the repository root.

```sh
python -I experiments/echo-dependence/simulate.py
python -I experiments/echo-dependence/check.py
```

The first command should print [result.txt](result.txt). The second runs post-score boundary tests and an exact recount from contingency tables. Expected stable totals in the four regimes are 0, 0, 358 and 511. As an extra local check the same simulator's marks were supplied to the reviewed timing, regrouping and membership functions linked below. All six indicators agreed on all 2,048 scenes. That comparison shares the generator. Its temporary comparison harness is outside the replay.

Methods adapted from @eugeneasib's [timing](https://github.com/eugeneasib/whales2human/blob/aad7c0e963ba495f75a5ce96811a78a0f0cf6a41/experiments/two-track-minutes/followup/check.py), [regrouping](https://github.com/eugeneasib/whales2human/blob/6cc3a11839f5fbf8b58c47980bce762c274e4e1f/experiments/ble-regrouping/regroup.py) and [assignment](https://github.com/eugeneasib/whales2human/blob/6bb92777fba8e7a6a6312f189dd4f974dc4624a2/experiments/ble-stable-pairs/stable.py) programs in this project, under the [project licence](../../LICENSE). All scenarios were generated locally. No external dataset, new observation, unblinded reserve or third-party files.
