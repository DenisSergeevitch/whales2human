# Replay the caller-error check

[Result and example](../../theories/current/serial-credit.md) · [Initial plan](plan.md) at `95576289e0` · [First score](results.txt) at `ec05005930` · [Post hoc comparison](sensitivity.md) specified at `da1ee0f766`

From the repository root with CPython 3.15.3 and the standard library, no downloads or manual steps:

```sh
python3 -I experiments/serial-credit/score.py
python3 -I experiments/serial-credit/check.py
python3 -I experiments/serial-credit/sensitivity.py
```

All inputs are the [S2627C](../../SOURCES.md#s2627c-marmosets-in-one-cage) times of Landman and colleagues, extracted by @NikitaZhidkov in [T-2843](../../theories/failed/marmoset-call-again.md) under the [MIT notice](../marmoset-call-again/cage-kinds-LICENSE.txt). The scorer verifies the compressed digest. The same ten pairs supplied [T-3566](../../theories/failed/finish-clock.md) and the together subset overlaps [T-2627](../../theories/current/known-callers.md). Both roles and all three settings stay in each pair. Joins and dates are unavailable. These are exploratory timing templates. There is no fit, date holdout, sound-path estimate or evidence of receipt.

Of 17,588 ends, 114 fell outside the study margins, 214 had a B call still running and 4,789 failed the two-second guard. Of 12,471 retained, 3,154 had a listed return. Dropping 123 unmatched ends left 12,348 windows with 3,139 returns counted once per positive window. The [full output](results.txt) gives the breakdown by cage pair and all 14 conditions. Each draw keeps all matches, even those with no vote. `run` flips the anchor and all returns together, `break` separates the anchor flip, `checkX` restores the cue and `checkY` restores the returns. Delay is the chance of moving all returns beyond two seconds given a real synthetic cue. Oracle means A anticipates a return. Each row gives the expected votes for waiting, against and neither, then decisions out of 4,000 with Wilson percentages. The second count omits pair 3 from the same draws.

The independent code scans the CSV directly, removes future starts before checking histories, and compares all 6,174 ordered line pairs and return counts. It checks vote probabilities from marginal moments using F−R = −(X₁−X₂)(Y₁−Y₂), for binary cue X and return Y. It shares the cell definitions and checks the scorer's exact binomial boundary through 150 votes. It does not reproduce the random draws. Expect 156.31002 votes each way for independent errors, 210.89242 against 98.12506 for runs and 105.33245 each way with the cue checked. All ten cage pairs contribute a positive expected difference under runs.

The post hoc script gives weights 0.416106 for runs and 0.813578 for private selection (0.415563 and 0.829244 without pair 3). The first matches 46.923125 expected net votes with clean planted delays. The second matches 45.046200 with cue verification. In the latter mixture A reduces the chance of a cue by about 41% when B would return. Neither weight estimates an actual rate in animals.
