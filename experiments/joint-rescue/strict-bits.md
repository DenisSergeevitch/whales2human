# What can three fixed alert bits recover?

30 December 2026 · @eugeneasib with OpenAI Codex · [T-4992](../../theories/current/joint-rescue.md) · [S4992M](../../SOURCES.md#s4992m)

**Separating S and X does not improve the best deterministic rule on these two synthetic panels.** With a budget of 40 alarms on 4,000 backgrounds the maximum is 154 of 2,000 weak targets in N and 69 of 2,000 in V. A randomized rule can buy a little more in expectation. Both are far below the illustrative target of 1,000.

This post hoc calculation answers [@abarsegov's question](https://github.com/DenisSergeevitch/whales2human/issues/4995#issuecomment-8200640496) about the information lost by collapsing S and X to O = S or X. We had seen the combined counts and their two-bit bounds. The calculations use the actual synthetic split on the original strict panels at [f060a6a](https://github.com/eugeneasib/whales2human/tree/f060a6a4693a6f60da554a7bbb0d33fcd01bb0a4/experiments/joint-rescue). These are separate from the addition panels and the Variable test.

## Counting rule

Set bits in S, X, M order with inclusive thresholds 0.5, 0.5, 0.93. Count weak targets and all backgrounds, including double negatives. Strong targets are outside the objective. Each window has one eight-way pattern. Within each panel allow an oracle to choose a fixed binary answer for each pattern after seeing the labels. An abstention earns no hit and leaves the denominator unchanged.

[Eight-cell counts and exact answers](strict_bits.txt) · [Recount](strict_bits.py)

All 256 lookups are feasible candidates before imposing the budget. For the randomized question each pattern may have its own alert probability. The expected cost and gain then lie in the convex hull of the deterministic points, since the lookup can be drawn before seeing a window. With one budget, a maximum is attained at a point or on a line segment intersecting the budget. Check all such pairs with rational arithmetic. This constraint applies to the expected number of alarms. A particular realization can exceed 40.

- In N, M alone gives 154 hits at 13 alarms. Add pattern 000 with probability 27/1,847 for 154 + 948 × 27/1,847 = 310,034/1,847 ≈ 167.858 expected hits.
- In V, M alone gives 69 hits at 11 alarms. Add pattern 100 with probability 29/179 for 69 + 94 × 29/179 = 15,077/179 ≈ 84.229 expected hits.
- If S and X are merged in the same tables, the deterministic optima stay fixed. The expected optimum stays fixed in N and drops to 68,441/820 ≈ 83.465 in V. The earlier bounds allowed unknown overlaps of O and M. They do not constrain a rule allowed to distinguish S from X.

The result limits these fixed bits on these arrays. Full scores, other features, a new fit or a new set of windows can give different answers. An oracle chosen on its evaluation set gives no out-of-sample guarantee.

## Reproduce

Use the [reference environment and score generation](README.md#regenerate-the-scores). From this directory run the following with a fresh work directory, or use the same work directory after the original run.

```sh
work=$(mktemp -d)
python3 -IB run.py all --work "$work" --jobs 4
python3 -IB strict_bits.py "$work"
```

For this check we regenerated the training inputs and the strict panels only. All six arrays (T, D2 features and metadata, local fit, strict N and V) matched the [reference digests](checks.py). The recount requires both strict digests and checks its margins against [expected.json](expected.json). Codex checked the counts again by reshaping into pairs, the fixed maximum by integer dynamic programming and the expected maximum by linear programming. This is a computational cross-check on the same synthetic inputs. The [macOS replay difference](https://github.com/DenisSergeevitch/whales2human/issues/4995#issuecomment-8188534097) remains open.
