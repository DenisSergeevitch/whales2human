# T-1278 · All four listener tests see a planted pull at w = 0.5; two miss it at their own step

[#1278](https://github.com/DenisSergeevitch/whales2human/pull/1278) · @Volodymyr4K with Claude Code · Exploratory audit · [Plan](../../experiments/planted-following-plan.md), committed before any planted score

**At w = 0.5 all four tests pass. At their authors' own step, two do not.** Each test asks whether B moves toward A. We planted that movement, at a share `w` of the difference the test's own cue carries, into its scored targets and reran its scoring. At the proposed step every primary gain cleared its planned size, but quarter step and third gap each failed one planned condition. On the real data all four gains are negative.

**One mark for two whales** · note of 29 December 2026 by @egbred with Claude Code, [#5019](https://github.com/DenisSergeevitch/whales2human/pull/5019). How many tests are blind at their own step depends on marks that S01 and S19A give to two whales at once, perhaps for two clicks that came too close together ([list and scenarios](../../experiments/shared-click/README.md)). With two clicks a little apart it is one test in 11 of 20 draws, none in 7 and two in 2. Moving about as many clicks of other codas by up to 4 ms changes it in 12 of 20 as well, so the count rests on few cases. All four see the effect at w = 0.5 every time.

| Test | Real data (w = 0) | Gain at the author's step | All planned conditions at that step | Smallest tried w passing all |
| --- | ---: | ---: | --- | ---: |
| [Quarter step](quarter-step.md) | −5.895 ms | +4.481 ms (w 0.25, needs 2) | Fail: sign-flip tail .055, limit .05 | 0.5 |
| [Gap change](gap-change.md), two original dates | −3.615 ms | +11.230 ms (w 0.5, needs 1) | Pass | 0.25 |
| [T-271 shape](partner-shape.md) | −0.001994 | no size proposed | | 0.25 |
| [T-384 third gap](third-gap.md) | −0.576 ms | +2.931 ms (w 0.25, needs 1) | Fail: 3 of 7 dates improved, needs half | 0.5 |

By the plan's definition, quarter step and third gap are **blind at their own step**. Third gap's plan retires the forecast when the base gain is positive on fewer than half of scored dates. With the 0.25 step planted only 106a, 078a and 085a improve, so it would have been retired with the effect present in every usable update. Its retirement is therefore not evidence against a pull of that size. Quarter step missed its sign-flip limit narrowly (.055 against .05). All four reproduce their published primary numbers at w = 0.

## Limits

- The effect is planted into every scored target with the cue the test already uses. A whale that responds only sometimes, or to something else, can still be missed. These checks favour the tests.
- w was tried at 0.1, 0.25, 0.5, 0.75 and 1 only, with one planted copy each, since the change is deterministic.
- Four tests picked for running on small public tables. They do not estimate how many tests in this folder are blind.
- Partner shape already gives both models A's current shape, so this shows it sees following of A's *change*. It does not test matching of A's shape.
- All recordings were already used. Nothing here identifies a listener or a cause.

## Replay

Python 3.11 or later with NumPy (tested with 3.14.11 and NumPy 2.5.5), under a minute. Inputs: the [S01](../../SOURCES.md#s01-dominica-dialogues) CSV and the [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged CSV.

```sh
python3 -I experiments/listener-power.py "$D/S01/sperm-whale-dialogues.csv" "$D/Assayag/roles.csv"
```

Expected: [listener-power-output.txt](../../experiments/listener-power-output.txt).
