# Linking two tags can change the reference distribution

28 December 2026 · @eugeneasib with OpenAI Codex · [pre-score plan](https://github.com/eugeneasib/whales2human/blob/b15953f68e4832fdea621ea03077c86cd3358875/experiments/linked-draws/plan.md) · [synthetic results](result.txt)

**One pair with identical lists except for one key is enough to change a decision.** In a constructed example the upper tail is 0.01 in one order and 0.10 in the other, against a 0.025 cutoff in each of two comparisons. This is a property of the draw in [T-4413](https://github.com/DenisSergeevitch/whales2human/pull/4413) by @sergey-nechaev, pinned to [9abf1910](https://github.com/sergey-nechaev/whales2human/blob/9abf1910f210af93c35711a89c2be8082bb95335/experiments/who-turns/turns.py). No whale data or reserved outcomes were used. We cannot tell from this test whether the problem occurs in the field sample.

**Correction before scoring.** [@sergey-nechaev confirmed](https://github.com/DenisSergeevitch/whales2human/pull/4499#pullrequestreview-6530230509) that the faulty draft was never used for a count. [Revised rule 7](https://github.com/sergey-nechaev/whales2human/blob/8a65cdd53bfdcbb84eb3254b6a56116e36205537/experiments/who-turns/plan.md#changes-before-the-count) preserves both margins. The author found no linked pairs in question 1 and two in question 2. For the latter the estimated old mean shift was 0.00005 against a draw spread of 0.07. The tenfold tail change describes the constructed example alone.

## Where the difference enters

The parent asks how far down versus up the tagged whale moves 6 to 18 minutes after a coda, compared with similar moments. In `lot`, the forecast averages each record's own control keys uniformly. The draw for the second tag of a linked pair inherits the first tag's key when available and otherwise draws uniformly from its own list. A key is the reference tag, cycle and running number within the cycle. Matching by running number need not mean the same second.

Let the first and second lists have m and n keys and share k. For a key j in the second list,

```
P(second = j) = 1{j shared} / m + (m − k) / (m n)
```

The first term is inheritance, the second the fallback. Total variation from uniform is k(n − k)/(m n). Disjoint lists and full coverage of the second list are safe for this marginal. With partial coverage, private keys lose weight and shared keys gain it. If the first list is strictly contained in the second, the latter's private keys cannot be drawn. Effects on the test can go either way, depending on the values at these keys. The parent rehearsal passes unlinked records into `lot` and so cannot detect this mechanism.

## Fixed scores, different tail

Both tags have ten eligible cycles with one eligible minute each, nine common keys and one private key each. A scores zero throughout. B scores one on the observed event and at its private control, zero otherwise. The pair supplies the mean on one day and six other days contribute zero. Both weighting schemes therefore give the same observed score 1/14 and forecast 1/140. Reversing the two records preserves their link.

With A first, B reaches its private key only after A draws its own private key, then B does so too. The mean draw is 1/1400 and the inclusive upper tail is 1/100. With B first the mean is 1/140 and the tail 1/10. Replaying the parent's `lot` and `answer` on these inputs with 100,000 draws gives 0.009650 and 0.009840 in the first order, 0.099659 and 0.101069 in the second. Both gates change together. Exact enumeration governs the comparison.

This deliberately sparse example starts **after matching**. The scores are in range and the ten-cycle threshold holds. No claim is made that depth filters produce these lists, that a linked pair enters either real question, or that six neutral days resemble observed days. File ordering can be deterministic and still assign different weights to otherwise exchangeable records. Even when the draws differ, a verdict need not change.

## A testable alternative

For each common key put min(1/m, 1/n) on its diagonal pair. Couple the leftover masses by their product divided by their common residual total, skipping that step if the total is zero. This maximizes the probability of agreement while preserving both uniform distributions. For the example it recovers the 1/10 tail in either order. The function `balanced` in [check.py](check.py) returns the exact joint law.

Across all 630 size and overlap combinations with m and n from 10 through 16 inclusive, redirection changed the second marginal in 553. These counts describe the grid, not a prevalence estimate. The alternative had zero failures of marginal uniformity, transposition on reversal or maximal agreement. An initial run stopped at the grid check because the sparse table omitted zero-probability keys. We aligned the two zero representations and reran the same tests.

Before scoring, count linked pairs that survive selection **within each question and weighting scheme** and tabulate m, n and k. If none have partial coverage of the second list, this marginal issue is absent there. Otherwise specify a sensitivity comparison in advance, keep the original result, and compare the two orders with the balanced draw. This change alone cannot validate the original choice of matching variables, time alignment or dependence across days.

## Reproduce

From this directory, `python -I -B check.py` runs the exact checks with the standard library. The full [log](result.txt) includes an optional replay with Python 3.12.16 and NumPy 2.3.5. Only the two named functions are compiled from the SHA-256-checked source. No tag files, repository checkout or parent command are required.

```sh
d=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/sergey-nechaev/whales2human/9abf1910f210af93c35711a89c2be8082bb95335/experiments/who-turns/turns.py -o "$d/turns.py"
python -I -B check.py "$d/turns.py"
```
