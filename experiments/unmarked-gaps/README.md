# T-4102 · Replay the clock-only test

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Result](../../theories/current/unmarked-gaps.md) · [Derivation](proof.md) ·
[Numbers, limits and counterexamples](limits.md) · [Credits](../../SOURCES.md#s4102m-unmarked-gaps)

Can clock times alone require both a switching and a repeating regime?
Under the model, yes. It is the **joint pattern across several offsets**
that matters. All four plain-time moments in the example are positive.
Two differences work with symmetric transition times. Four differences
can handle direction-specific timing. Both answers can be wrong if
detection depends on the transition or the latent process is richer.

## What to collect

1. Keep consecutive registered start times in order. Select whole windows
   without using the observed gaps, caller, length in seconds or outcome.
   Use [the first plan](plan.md) for all assumptions. A fixed number of
   events at a stationary retained index is essential here.
2. Within a window set X_i to elapsed time or two to the negative elapsed
   time in a fixed unit. Set Z_i=X_i−X_{i+1}, starting at index zero.
3. For each of nine-start windows, use −Z_0 Z_{j+2} for j=1,…,4.
   This test needs symmetric timing laws. For the [extended design](four-plan.md)
   use 16 starts and Z_0 Z_3 Z_6 Z_{9+j} for j=0,…,4. The two
   analyses are distinct. Fix a design and units before inspecting data.
4. Compute the population averages with the same window law for every j.
   Use the matrix with successive rows (1st,2nd) and (2nd,3rd) averages
   indexed from j=1. A strictly negative determinant implies both signs
   under the assumptions. A nonnegative determinant alone cannot rule
   out a mixture. Plugging in noisy means and testing the sign as exact
   would give no error guarantee.
5. For a finite test the [two fixed contrasts](limits.md#sufficient-independent-windows)
   give a conservative bound for independent windows only. The cost in
   the small example makes this a poor field design. A useful deployment
   would first need an estimator tested at realistic sample sizes.

## Replay

From the repository root with Python 3.12 and no added dependencies,
with assertions enabled

```sh
python3 -IB experiments/unmarked-gaps/contrast.py
python3 -IB experiments/unmarked-gaps/check.py
python3 -IB experiments/unmarked-gaps/four.py
python3 -IB experiments/unmarked-gaps/verify.py
```

[contrast.py](contrast.py) uses a geometric sum over missed starts
and integrates timestamp errors. [check.py](check.py) independently
uses retained role and timestamp error together. [four.py](four.py)
checks the commutator calculation against an expansion into sixteen
terms for each fourth product. [verify.py](verify.py) is a separate
implementation from the written plans. Two other Codex agents wrote
the independent calculations. They check the same mathematical claims
and do not add independent biological evidence.

All regimes and inputs are synthetic. The initial directed-duration
failure, amended assumptions, two moment collisions and impractical
sufficient budgets are retained. The known geometric covariance identity
motivates the test. The additional question is what mixture signs can
be forced without marks under timestamp error and transition-dependent
durations.

## Follow-up with an external registration rate

[Plan before numerical checks](common-plan.md) · [Full-law test plan](full-plan.md)
· [Derivation and examples](common.md) · [Independent check](collision.md).

For one regime only, a different assumption on waiting times permits
registration to depend on the entire transition. The count of retained
starts divided by the externally verified number of all starts supplies
a useful extra measurement. A matched pair of models shows where even
this calibration fails. The programs use the Python standard library.

```sh
python3 -I experiments/unmarked-gaps/common.py
python3 -I experiments/unmarked-gaps/collision.py
python3 -I experiments/unmarked-gaps/full.py
```

[Main results](common.txt) · [Full-law check](full.txt). In the 729-case
grid expect 572 informative clocks including 18 sign corrections. The
third program checks a generating-function identity at finite orders.
The proof for all orders is in the derivation.
