# What hidden turns could explain two sensors carrying click timing?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

## What is being tested

@gulldan's [T-2648](../../discoveries/click-imprint.md) recovered
the recorded order of 47 search-click gaps from acceleration in
65.26% of blocks on average across nine dates. It also found a
magnetic trace. @EugenDeSavoyen's [T-3557](../../theories/failed/clicks-without-direction.md)
found 55.46% using acceleration magnitude alone, missing the
planned minimum after some date omissions. That work showed how
two opposite turns within one average can shorten one vector.
I know those results, including the angle and shifted controls,
the [channel alignment](../../theories/current/dip-lag.md) and
other uses of all these recordings. The present score is new.

**Question.** Could the *same* hidden turns alone produce both
released vectors, even when their lengths and mutual angle vary?
Find the least angular spread required without knowing the absolute
field strengths, dip or initial orientation. Then test if this
quantity retains the timing contrast on T-2648's measured trains.
The sensor is on the listing tag. A search train is a list of
acoustic marks on that channel. Neither the emitter nor a second
animal hearing it is established. This is a retrospective check of
a measurement that can be mistaken for a listener response. There
is no forecast of an absent reaction, new encounter or progress check.

I derived candidate formulas while planning. No new spreads, scores
or numerical tests have been computed. This differs from
[T-4007](https://github.com/DenisSergeevitch/whales2human/pull/4007),
which allowed dynamic acceleration in instantaneous readings, and
[T-4225](https://github.com/DenisSergeevitch/whales2human/pull/4225),
which compared different pitch waves at fixed starting phases.

## Candidate theorem and falsification

Let F be a 3 by 2 matrix of two fixed noncollinear vectors, with
G=FᵀF. The first is a fixed gravity vector under a model with no
linear acceleration. The second is a fixed magnetic field. Allow
any common positive-weight average of proper rotations applied to
F. The weights sum to one. Each released sample can have its own
mixture and its own center rotation. No temporal continuity or
calibration of the filter is assumed. The radius is the greatest
angular distance of a contributing rotation from the chosen center,
measured by the angle of their relative rotation, minimized over
centers and realizations. Degrees in reports.

For one observed X with H=XᵀX, try to prove the following.

1. Feasibility is equivalent to H ≤ G in positive-semidefinite
   order. Every feasible pair is attainable with two equally
   weighted rotations. Minimum radius is arccos of the smaller
   singular value of X G^(−1/2). Give a construction and prove a
   matching lower bound even for a distribution over rotations.
2. With two releases X and Y sharing an unknown positive definite
   G, the least possible maximum of their two radii is arccos q,
   where q is the smallest of ||Xu||/||Yu|| and its reciprocal
   over all nonzero u. For full rank samples compute q using the
   extreme generalized eigenvalues of their two Gram matrices.
   Prove sufficiency by simultaneous congruence and give an actual
   joint realization. Explain why a pair-specific optimum is only
   a lower bound for longer histories. Relate a duration limit Δ
   on each average to the necessary angular speed using the
   midpoint in time. State if this is sharp without constraints
   between bins.
3. Address coincident, zero and collinear input and output vectors,
   repeated singular values and exact right angles. For a common
   hidden rank two and a singular output use radius 90° in the
   unknown-G case. Check how independent filtering, unequal delays,
   negative weights or signed axis errors change the argument.
   Give a counterexample to the common-mixture test when the two
   fields are read at separate instants. Distinguish that case from
   a synchronous average.

Numerical checks will cover each degeneracy, a deliberate expansion
and known orthogonal fields, using all pairs of singular values
0, 0.1, …, 1 in decreasing order. Also generate 500 independent
pairs of 3 by 2 matrices with standard normal entries using
NumPy default_rng(4225). Verify reconstruction, proper rotations,
the attained radius and the eigenvalue ratio by a second formula.
Use absolute tolerances 1e−8 on matrices and cosines. On a
counterexample to a claimed theorem, retain it and stop the
dependent interpretation.

## Frozen measurements

Apply the test only to the 12 views of the nine dates in the
[order plan](../click-imprint/order-plan.md) in its declared order.
The [source map](../click-imprint/order.py) is the DAYS constant
at Git blob b7a505c846127fcded19354d88336495a64a70ea. Number dates
1–9 and views in flattened order 1–12. Dates 1, 2 and 5 each
have two views. Bind all other views, S01, S19A and reannotations
of each recording to that date. Merge dates 8 and 9 in a midnight
sensitivity. All are reused. The [T-3557 panel](../clicks-without-direction/plan.md)
has exactly these order dates plus separate dates for a different
question, which are excluded here. No tuning or withheld replication.

Credit the Dominica Sperm Whale Project and the tag and annotation
teams. Verify the following original files and derived inputs.

- [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. v2,
  CC BY 4.0, prh10 for views 1–11 and prh13 for view 12. Verify
  their SHA-256 against [the manifest](../behaviour-labels/inputs.sha256)
  with LF SHA-256
  `81677e6153c6e27a910547470f4ef3c228019ffe962a2a65b9ff2c8b4681445f`.
- [S1821W](../../SOURCES.md#s1821w-wear-estimates), @yesetsissenov's
  [wear intervals](../behaviour-labels/deployments.csv), LF SHA-256
  `a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee`.
- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
  via Tiago A. Marques at f35af43, clall.txt, SHA-256
  `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
  Local analysis only, no separate licence identified.

Use the raw tag-frame A and M, neither a body-frame correction nor
depth. Follow the [fault list](../../tools/known-faults.md) and
[sign correction](../../discoveries/compass-repair.md). In views
2 and 4 flip the first component of A. Show that flipping M
instead gives the identical Gram matrices at all integer lags.
Do not use the compromised pitch or heading of any tag. Read fs,
10 Hz except view 12 at 12.5 Hz. Sample 0 at time 0 in native
seconds. For view 12 use the deployment name plus suffix d in the
mark file, for others the name unchanged. No clock adjustments.
Known skipped-second views excluded. No interpolation between
recorders. Verify sizes, finite samples used and wear margins,
stop on a mismatch. A quiet list does not imply silence.

Use sorted unique finite sss marks in each tag list. Cut at every
gap outside [0.25,1.5] s. Divide each run from the beginning into
blocks of 48 marks, dropping the remaining tail. Require each
block inside [on+48,off−48] seconds. Let m be the midpoint between
on and off. Train only on blocks ending strictly before m−60.
Score only blocks starting strictly after m+60. Report all losses.
Require at least 20 calibration and 20 scored blocks per view.
Stop to explain if 2,005 early and 2,445 late blocks are not
recovered. Individual clicks and two channels are never extra
replicates. Wear and attachment remain uncertain.

## Scores and controls

For consecutive samples i and i+1, compute the joint two-release
minimum radius R_i and place it at i+0.5 in sample units. Also
compute D_i as the larger of the two radii obtained using either
vector alone, arccos of the smaller length divided by the larger.
Use zero for two zero lengths. R_i≥D_i. Report the typical size
at actual marks without interpolation by using i=floor(fs × time).
Take the median over all scored marks for each view. Include
the equal-date average and the median of R_i−D_i in the same way.
If the marked time is exactly at sample i, use pair i,i+1.

For a measurement stress test let each vector's error norm be
at most ε times its measured norm, ε=0.001 and 0.005 separately.
Under that assumption derive a conservative lower bound on R_i.
For observed X with column cosine c, the error on **any** linear
combination has relative norm at most
η_X=ε sqrt(2/(1−|c|)). Thus replace q by the smaller of one and
q(1+η)/(1−η), using the larger η of X and Y. Set the lower bound
to zero for η≥1, zero lengths or singular samples. Report the
same mark medians. These errors are scenarios, not measurements.
Also move M only by one sample earlier and later, reconstruct
R_i from (A_i,M_{i±1}) and report its mark medians. This tests
dependence on alignment, not an actual physical shift.

**Primary acoustic prediction.** R carries the original gap
order sufficiently to pass T-2648's 55% and five-point criteria.
The comparison adapts T-2648's scalar or vector template below
to this one-dimensional signal. It can fail even if the theorem
is correct. Use D, R−D, R with M at either one-sample shift and
the original A vector as controls, fitting each separately.

1. For a sequence z take its centered second difference at every
   interior sample. For each of the 48 times t take five consecutive
   second differences centered at fs × t plus offsets −2,…,2,
   interpolating linearly on that sequence's own sample times.
   Subtract half a sample from the index for R, D and all
   pair-based quantities. Flatten the five values or vectors
   into one vector, divide by its Euclidean length unless zero
   and average the 48 vectors. Call this block vector v. Repeat
   with all times shifted −17 and +17 s.
2. From each early block take v at zero minus the average of
   its two shifted vectors. Let μ and C be the within-view mean
   and covariance of those contrasts with divisor the number of
   early blocks. Add 0.1 trace(C)/dimension to each diagonal.
   Use w=C_regularized^−1 μ. Its scale is immaterial. Declare
   the score inconclusive for a zero or singular calibration.
3. For each late block the rival keeps both endpoints and
   reverses the order of its gaps, interior t_j replaced by
   t_0+t_47−t_(47−j). Award one if wᵀv is larger for the real
   marks, zero for a loss and half for a tie. Repeat with both
   candidates displaced by −17 and +17 s. Average blocks within
   view, views within date and dates equally. Confirm the
   original A result of 1,610 pooled credits before interpretation.
4. Require ≥55% at zero and ≥5 percentage points above mean
   shifted accuracy overall and on each single-date omission,
   and a positive advantage on at least 7 of 9 dates. Report
   dated counts, ties, losses, omissions, the merged-date result
   and the fraction of all 512 sign flips of date advantages
   with mean no smaller, only as a sensitivity assuming sign
   exchangeability. Recheck the field formula via independent
   linear algebra and the decision via a second implementation.

Unknown filtering, different channel bandwidths, calibration
errors, dynamics, tag vibration and shared activity can produce
an association. A timing advantage cannot identify the emitter,
show that the whale turned, establish a listener or show a
response. An uninformative score cannot rule any of those out.
Fresh calibrated high-rate observations with independently
assigned arrivals and a measured filter would be needed.
