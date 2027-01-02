# Clock errors and finite precision

[T-4472](https://github.com/DenisSergeevitch/whales2human/pull/4472)
· [Inversion](proof.md) · [Calculation](infer.py)

Here the marked order and population probabilities are exact. Only
the timing measurements can be wrong. Treat retention, order and
pair eligibility as fixed. In particular these bounds should not be
used if rounding creates ties resolved using the outcome.

### What cancels

A common time origin cancels from every gap. A common positive scale
multiplies the time-weighted table Z, hence H,B and each inferred time
by that scale. It leaves retention and the reconstructed transition
matrix unchanged. Additive endpoint errors also leave Z unchanged if
the expected difference of the errors is zero conditional on the two
observed marks. For example, independent mean-zero timestamp errors
with preserved order suffice. Zero unconditional mean need not suffice.

A systematic additive delay attached to one mark category can bias
Z. Neighboring gaps share errors with opposite signs. We use no
independence between them.

### Worst case for a known timing direction

With rounding to the nearest tick of size δ each gap can be wrong
by at most δ, since both endpoints can move by half a tick. The
absolute change of Z_ij is therefore bounded by δ L_ij where L is
the observed pair probability table. With J the two invertible mark
columns in the [proof](proof.md), let

    F = A W⁻¹ E_J⁻ᵀ,     K = E_J⁻¹ A.

Then B = F Z[J,J] K and an entrywise error radius is

    δ |F| L[J,J] |K|.

Absolute values are taken entry by entry. Divide off-diagonal entries
and radii by the corresponding A entries and absolute values, using
the chosen direction, to bound each x_i. Abstain if that interval
includes zero. Bound 1/d_i = 1−A_ii + B_ii/x_i by checking all four
interval corners, intersecting with [1,∞). Reject an empty intersection.

The reconstructed switch fraction is 2c divided by the product of

    1/C = w₀/d₀ + w₁/d₁,
    1/λ = 1+a d₀+b d₁.

Bound each expression at the corners of the two reciprocal-retention
intervals. If the second range contains zero abstain. Otherwise take
all four ratio corners and intersect with [0,1]. Component bounds
may combine mutually incompatible errors, so this is a conservative
enclosure rather than an attainable range.

### Scale example

Use true change probabilities 1/5 and 3/10, retention 1/2 and 3/4,
and mean times 1 and 2, once by origin and once by destination.
Both examples use the [same mark rules](separation.md) and have
true change fraction 0.24. Center the intervals on the exact table
and allow the possible perturbations above. These calculations are
deterministic sensitivity bounds, not simulated rounded observations.

| Tick in time units | Lower | Upper |
| ---: | ---: | ---: |
| 0.0001 | 0.236402 | 0.243644 |
| 0.001 | 0.205991 | 0.278615 |
| 0.01 | 0.049163 | 0.590545 |

Both timing directions give these same enclosures when the correct
direction is used, rounding the endpoints out to millionths.
The dependence on the conditioning of the selected matrices matters.
A noisy mark table needs its own uncertainty analysis. The
[rare-long-wait construction](separation.md#one-million-observations-can-still-be-insufficient)
shows a distinct obstruction even when every time is read perfectly.
