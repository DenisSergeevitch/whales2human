# Can weak correlations mimic all three measured moments?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex
· exploratory extension of the [five-click analysis](plan.md)

The original scalar ratio loses which of the two second differences
varies more. I know the primary covariance, sensitivity runs and
the original lower bounds. The stable-positive prediction failed.
For the pooled five-click matrix, the bound is 0.288–3.062 ms²
under uncorrelated errors, while the scalar ratio alone needs a
maximum absolute correlation of only about .034 to be mimicked
without a middle contribution. The scalar result cannot settle the
whole matrix. This addition keeps all original decisions fixed.
No new records, links, behaviour or biological conclusions.

## Target

Use the original primary and intersection selections in the first
plan. For each of their three dates, both encounters and the pooled
matrix, ask for the smallest maximum absolute pairwise correlation
among the four remaining differential displacement terms if the
middle term has zero variance. Impose **all** three moments
v, w and r as exact input. A zero-variance term contributes zero to
the maximum. Report zero when already feasible on independent terms.
Otherwise compare to the scalar lower bound. Seek a certified interval
of width at most 10⁻⁶, or report only the valid lower and upper
bounds obtained. No refit or threshold selection if the answer is
unfavourable.

For clarity the matrix of (z0,−z1) must equal X C Xᵀ with covariance
C of (−e0,e1,e3,−e4) and columns of X given by (1,0), (3,1), (1,3)
and (0,1). Require C positive semidefinite. Seek two certificates.

* **Lower.** For a symmetric two-by-two H with zero inner product
  with the measured matrix and strictly positive diagonal entries of
  G = XᵀHX, check positive definiteness of the matrix with the same
  diagonal as G and off-diagonal entries −ρ times the corresponding
  absolute entries of G. Then every nonzero C respecting a correlation
  cap of ρ gives a strictly positive inner product. Try H with off-diagonal
  −1 and first diagonal a, the other fixed by the inner product.
  Search the feasible open interval of a to increase this bound.
* **Upper.** Supply an explicit C. Try near-null directions from the
  lower-bound calculation as standard deviations and choose the
  extremal correlation signs. Rescale to match the trace and correct
  the first and fourth rows' principal two-by-two block to reproduce
  the target exactly. Check positive semidefiniteness, all three
  equalities and all six correlation inequalities in rational arithmetic.
  Compare to independent verification of the lower and upper
  certificates.

The two bounds need not come from globally optimal searches.
Only the certified interval can support a precision claim. This is
a sensitivity check of the observed moments on exactly the original
records. It cannot say which marks moved or whether the underlying
distribution satisfies the sample equalities.
