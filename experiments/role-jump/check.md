# Independent replay of role-change loss

The [independent fit](check-plan.md) gives 685 Focal changes among 1,569 consecutive pairs. Equal recording-unit log loss falls from 0.604951147 to 0.598669889 nats with normalized interval distance. The gain is 0.006281257 nats, positive in 8 of 12 units and between 0.001127659 and 0.020779184 after dropping any scored unit without refitting.

Two details matter for this narrow pass. The combined March 31 and April 1 unit gains just 0.000061527 nats after averaging its dates. The largest date, March 2, 2015, contributes 715 pairs and loses 0.153195938 nats. The stated result weights recording units equally. Roster selection uses both roles, and the same dates supplied earlier analyses. This tests retrospective label changes only.

[The script](check.py) uses the [original roster and digest checks](../tempo-merge/run.py), rebuilds S01 features and solves each logistic score equation with SciPy Levenberg–Marquardt. All 24 maximum absolute gradient components were below 10⁻⁸. Run with NumPy and SciPy from the repository root using the [parent inputs and credits](../tempo-merge/README.md) for [S19A](../../SOURCES.md#s19a-retagged-deployment), [S01](../../SOURCES.md#s01-dominica-dialogues) and [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074).

```sh
python -IB experiments/role-jump/check.py s19a.csv DominicaCodas.csv pairs.csv
```
