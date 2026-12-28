# Scalar check of all 37 games

[Plan](plan.md) · [Verifier](audit.py) · [Certificates](policies.json)
· [Expected output](audit.txt)

Use Python 3.12 with assertions enabled. From this experiment directory,
let `D` contain the two source CSVs and `A` point to
`experiments/turn-consensus/audit.py` in
[#3445](https://github.com/DenisSergeevitch/whales2human/pull/3445).
Review that reader before use. Its required SHA-256 is
`ba437d222ee2f6cb4e7a15ae01d0c85217cec94b51955f099138a12bb8a509cf`.

```bash
python3 -IB audit.py "$D" "$A" policies.json | diff -u audit.txt -
```

This check uses only the standard library. It reconstructs the field
windows from both CSVs, checking their digests and the inventory.
Blocks follow the text order of left tag, right tag, left REC, left
Bout, right REC and right Bout. Decisions within a block follow the
ordered links. The first seven lines show pair selection.

## A state based on remaining costs

Try each partial pairing of the two label sets for a whole block.
Within a run of overlapping windows, describe each name by its counts
over successive positions. A count of 0, 1 or 2 gives the number
of edits saved by choosing it. Two pairings with identical multisets
of these profiles in each run allow the same costs and comparisons.
Different runs share no decision position. Among such pairings retain
the least cost on the other positions.

Before each new position, keep just the remaining profiles of the
last two chosen names and whether they were the same name. There
are three kinds of choice.

* Reuse either name.
* Use a different observed name whose remaining profile has a spare
  copy after accounting for the preceding two names.
* Use a fresh name, which saves no edits.

Names with identical remaining counts are interchangeable except for
the recorded equality with the preceding names. Any previously used
name now absent from the remaining data and the last two positions
can be replaced by a fresh name. Thus each transition is realizable
from every history in its state and the transitions cover all future
costs and comparisons.

## Two checks

For a given policy and a **single** fixed rival, minimize the scalar
payoff at every state and edit cost. Combine integer budget splits
first within a pairing, then over blocks. The smaller of `vsV` and
`vsU` is the policy guarantee. The informed column uses separate
minimizations of the weights of positive and negative outcomes.

For each mixture term, restrict transitions to the specified signs of
the hit differences and compute its minimum extra edit cost. The last
columns give the number of terms and the range of these costs. To bound
the game from above, evaluate the mixture at each action separately
at each decision, take the larger local payoff and sum. At equality,
every positive-mass term must attain the value against the given policy.
Each action used with positive probability must maximize the local
mixture payoff. The verifier checks both identities exactly.

## An extra check after scoring

The last two lines construct alternative upper bounds by changing
only the outcome on 12 May 2016, the single sw133 decision. Take the
equal-date mixture at zero or one extra edit. The two fixed rivals
have equal total mass and that decision has zero hit difference.
Set its difference to +1 when the rival is U and −1 when the rival
is V. Leave every other difference and every weight untouched.

For any probability $p$ of choosing U, the change on that decision
is $((p-1)-p)/2=-1/2$. Equal weighting gives its date one fifth of
the total. The upper bound therefore falls by exactly 0.10.
The verifier checks that all five modified rows across the two
mixtures are feasible at their respective new budgets, two and
three. Both upper bounds match the policy guarantees at those budgets.
This locates a sensitivity to one disputed answer in the model.
It provides no evidence of an actual error on that date.
