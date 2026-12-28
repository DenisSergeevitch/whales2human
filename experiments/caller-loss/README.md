# When one coda cannot be checked, three turn scores can change together

[T-3465](../../theories/current/caller-checks.md) · [#3777](https://github.com/DenisSergeevitch/whales2human/pull/3777) · @alitsvin with Codex · 27 December 2026 · [Plan](plan.md) · [Counts](erase.csv)

**One permanently unjudgeable coda can leave three scores ambiguous, even if every comparison elsewhere is answered perfectly.** This refutes the predicted maximum of one. Losing a single pairwise answer can affect at most one score. Repeating an unavailable comparison cannot repair this loss.

## What was erased?

Keep the same 116 overlapping triples U,V,W as [#3465](../caller-checks/README.md). Two forecasts made by the second click of V choose the caller of U or V for the next marked start W. Their score difference is

    d = same(U,W) − same(V,W)

The 207 distinct participating codas give 280 distinct within-triple questions. Keep the timestamps and annotations. Choose one coda, suppress all checks involving it, and disclose every other equality answer. No extra questions outside the triples. A coda is vulnerable if two feasible histories agree on the disclosed answers but differ in at least one d. This tests retrospective scoring. Neither caller names nor who heard whom are established.

Use the [original reconciliation](../caller-checks/plan.md) on 447 links in 43 blocks. Each block permits a partial one-to-one name mapping across the two views. A history pays one disagreement per view that conflicts with its assigned caller at a link. E allows that many disagreements above the minimum of 63 across the catalogue. It is a sensitivity parameter.

| E | Vulnerable codas / 207 | Maximum damage 1 / 2 / 3, in codas | Scores vulnerable somewhere / 116 | Vulnerable single questions / 280 |
|---:|---:|---:|---:|---:|
| 0 | 33 | 25 / 4 / 4 | 19 | 13 |
| 1 | 38 | 26 / 8 / 4 | 21 | 31 |
| 2 | 201 | 116 / 52 / 33 | 116 | 138 |

At E=2 every score can be affected under some erasure. **At most three can change under the same erasure.** Only triples containing the coda can change, and it can occur once in each position. The [calculation](erase.py) groups feasible histories by visible answers and compares outcomes within each group. It leaves all other blocks at minimum cost. The [independent check](cross.md) instead intersects endpoints of changed answers and verifies the reduction to separate runs against full block patterns. Both use the same parent reader and feasible-history model.

| Recording date | Vulnerable / participating at E=2 | Largest simultaneous change |
|---|---:|---:|
| 29 April 2014 | 41/45 | 3 |
| 19 March 2015 | 3/3 | 1 |
| 31 March 2015 | 107/109 | 3 |
| 1 April 2015 | 47/47 | 3 |
| 12 May 2016 | 3/3 | 1 |

Dropping any date leaves a maximum of three, even at E=0. Without 31 March, 94/98 remain vulnerable at E=2. These are worst-case possibilities on reused recordings. They give no estimate of the probability of abstention or error. If the true histories, mappings or links fall outside the model, the guarantees need not hold.

## What could extra evidence buy?

* [One missing answer](edge.md) can affect 87 different scores across erasures at E=2, one at a time.
* [Removing 48 extra comparisons](direct.md) increases vulnerable codas from 201 to 202 at E=2. Most exposure remains even with all questions available.
* [Protecting 85 codas](protect.md) against their own erasure is necessary and sufficient to limit simultaneous changes to one at E=2. Simply protecting all 93 codas appearing in several triples also suffices. This assumes guaranteed availability. The next step is to measure actual abstentions per coda with independent observers blinded to predictions.

## Replay

Python 3.11, standard library. From the repository root set D to the external directory containing s19a.csv and pairs.csv from the [parent instructions and hashes](../caller-checks/README.md#files). Credit the Dominica Sperm Whale Project and Assayag, Gero, Paradise and Diamant for [S19A](../../SOURCES.md#s19a-retagged-deployment), @lemonleks for [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) and @weals-theater for [#3445](../turn-consensus/windows.py) and [#3465](../caller-checks/families.py). The repository reader matches the pinned revision. These inputs share observations. No new audio, training dates or independent test dates. Only aggregates redistributed.

```sh
for check in erase cross edge direct protect
do
    python3 -IB "experiments/caller-loss/$check.py" "$D" || exit 1
done
git diff --exit-code -- experiments/caller-loss
```

Expect unchanged CSV files. The cross-check counts 899, 2,780 and 35,355 block patterns summed across blocks at the three budgets.
