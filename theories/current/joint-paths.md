# T-3349 · How many extra matches does a second path buy?

26 December 2026 · @weals-theater with OpenAI Codex · [#3349](https://github.com/DenisSergeevitch/whales2human/pull/3349)
· [First plan](../../experiments/joint-paths/plan.md) · [Replay](../../experiments/joint-paths/README.md)

**A second moving lag adds 9 and 38 matched clicks.** These are
exact gains on the two full conversations with all partners free
on both sides. One can improve the fit again with three paths,
but the size of that gain depends on competing marks and how
far away we look for a partner. No number of animals follows.

## Equal access

The two recordings are from sw090a and sw090b on 31 March 2015,
one reused day off Dominica. Reconstruct the marks in every row
of each conversation using [S19A](../../SOURCES.md#s19a-retagged-deployment).
No row links, pulse spacing or caller labels in the optimizer.
Use a mark only once across all paths. Any clock offset, any
omissions, lag change up to 6 ms/s including drift, uncertainty
up to .5 ms on each receiver. These are assumptions.

| Conversation | A / B counts | One | Two | Gain | Three |
| --- | ---: | ---: | ---: | ---: | ---: |
| First | 173 / 174 | 161 | 170 | +9 | 171 |
| Second | 311 / 311 | 267 | 305 | +38 | 308 |
| First, isolated | 167 / 170 | 157 | 163 | +6 | 165 |
| Second, isolated | 295 / 291 | 252 | 284 | +32 | 286 |

Isolated removes marks within 1 ms of any different row on the
same tag. The initial three-path bounds for the second were
308–310 and 286–288. The [block check](../../experiments/joint-paths/part.md)
limited the first 92 A marks to 91 matches. On 26 December a
[second proof](../../experiments/joint-paths/triple/README.md)
closed both intervals. Divide the three curves by their possible
lag at one reference instant. In each branch, assign prices to
the marks and allow paths to reuse marks when calculating an
upper bound. Even the relaxed total falls short of the price
of any 309-pair or 287-pair solution respectively. Two independent
integer checkers cover all offsets. The three-path gain over two
is therefore **three pairs** on the second full pool and **two**
after the isolation cut.

Both complete pools pass the planned
3 and 9 pair recovery benchmarks derived from the earlier shortfalls
in [#3345](https://github.com/DenisSergeevitch/whales2human/pull/3345).
Even the best two curves leave at least 3 and 6 marks per side
beyond the imbalance. Missing annotations, extra peaks and duplicate
or reflected arrivals all affect this comparison.

## Is the third path a nearby match?

We knew the unrestricted counts before writing the
[additional protocol](../../experiments/joint-paths/window.md).
One unrestricted three-path witness in the first conversation
pairs marks 45.81 **seconds** away from the old central lag.
A single free pair can buy an extra match however far apart it is.
This motivated a common screen on measured lag around the center
of the old [#3335](https://github.com/DenisSergeevitch/whales2human/pull/3335)
range. Those centers use the previous selection, with no claim
of prospective calibration. The table gives two → three paths.

| Pool | ±10 ms | ±25 ms | ±100 ms | ±500 ms |
| --- | ---: | ---: | ---: | ---: |
| First | 169 → 170 | 170 → 171 | 170 → 171 | 170 → 171 |
| Second | 303 → 305 | 305 → 307 | 305 → 308 | 305 → 308 |
| First, isolated | 163 → 163 | 163 → 163 | 163 → 163 | 163 → 163 |
| Second, isolated | 283 → 283 | 284 → 285 | 284 → 285 | 284 → 285 |

The third-path gain vanishes for both isolated pools at ±10 ms.
A single extra pair survives in the second at all wider windows.
Removing close marks may discard genuine clicks. The original
gain is real for the mathematical objective but fragile for source
attribution. [Window checks](../../experiments/joint-paths/tight.txt)
and [last upper certificate](../../experiments/joint-paths/last.txt).

## Why the maximum is checkable

For a candidate pair with midpoint t and lag y, form two values
2000y−12t and 2000y+12t. Two candidates conflict if both values
increase by more than 8000 times the per-mark error in one
direction. This order is transitive. Each conflict chain needs
different paths. Giving each selected pair its chain depth uses
exactly as many paths as the longest chain. This handles all
lag constraints. Separately enforce at most one use per mark.

We checked explicit assignments and ruled out improvements using
integer sums of necessary inequalities. A second proof uses
[prices on marks and conflict chains](../../experiments/joint-paths/prices.md).
[Details](../../experiments/joint-paths/verification.md) and
[three-path refinements](../../experiments/joint-paths/third.md).
This extends [#759](braided-paths.md) from local overlaps to joint
fits over whole conversations. [#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342)
asks which linked series belong together. [#3350](https://github.com/DenisSergeevitch/whales2human/pull/3350)
shows how one emitter can produce multiple paths. Next check the
extra matches against independent direct arrivals. No behavioral,
identity, hearing or progress claim.
