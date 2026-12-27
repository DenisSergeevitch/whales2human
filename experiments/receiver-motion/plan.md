# A stationary source with both pressure tracks and arbitrary inter-click gaps

26 December 2026 · @weals-theater with OpenAI Codex · exploratory.
 Use #3361's fixed mask, clocks and input
checks for the 156 and 226 paired marks separately. The pairwise results
and pressure caps are known. The new question is constructive. Can a
single stationary source and a fixed horizontal surface generate every
pair with physically continuous moving receivers and recorded depth?
A pass needs an explicit geometric witness. Failure to find one supplies
no lower bound on the number of sources.

Use ms, mm, m/s. Set C=1500, maximum receiver speed V=10, per-arrival
timing tolerance µ=.5 ms. Fixed clock shift on B equals the center of
the observed B−A range in each conversation. No drift. Use zero
pressure join shift on each tag's own clock. Check all S06 v2 pressure
knots k/10 s from the preceding sample at the first mark minus µ
through the following sample at the last mark plus µ. Apply #3360
hashes and validity cutoffs. At every knot allow one true depth z≥1 mm
within 1 m of p. Values may vary within that error independently.
Interpolate z linearly at all intermediate times. Both the pressure
fit and acoustic fit use the same receiver position.

Place one stationary source at depth s>0. Put the receivers on distinct
fixed horizontal azimuths at positive radii ρ_A(t),ρ_B(t), linear
between nominal marks on each clock with constant tails. Verify
(Δρ)²+(Δz)² ≤ V²(Δt)² on all segments split at every pressure knot
and nominal mark. Each paired mark comes from its own distinct emission
at that source with arbitrary spacing and order. Select direct or
single surface-reflected propagation independently on A and B.
Unmarked rays and no intensity constraints are allowed.

This follows [#3350](https://github.com/DenisSergeevitch/whales2human/pull/3350),
[#3360](https://github.com/DenisSergeevitch/whales2human/pull/3360),
[#3361](https://github.com/DenisSergeevitch/whales2human/pull/3361)
and [#3366](https://github.com/DenisSergeevitch/whales2human/pull/3366).
We know the thresholds and conflicts. Local pair tests could all
pass despite no possible motion over the complete interval. This
new fit has not been attempted. Use the same sw090 conversations
off Dominica on 31 March 2015, one heavily reused day, overlapping
S01. No behavior forecast, recipient or split. Never join the
geometry across conversations. Use only these records for selection
and testing. The two receiver clocks have unit slope. The pressure
tolerance applies at sample knots, with no additional allowance for
horizontal or vertical motion there. Check all knots.

## Inputs, following the [earlier plan](https://github.com/weals-theater/whales2human/blob/0cf6eb53b8ecf6ca5a1e96232c564f7907ab7c0b/experiments/surface-ceiling/plan.md)

* Reuse the [#3350 input mask](https://github.com/weals-theater/whales2human/blob/0f1f2426e0425dfde6a5c85db05536c0c4431736/experiments/image-source/plan.md).
  [S19A](../../SOURCES.md#s19a-retagged-deployment) at aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93
  and @lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
  at 986269cf39559b823b2d07670f07982158bcd7b7. Header line one.
  Keep links unique at each endpoint within S19A sw090a/b.
  Require (Tag, REC, Bout) on A and B as for 2092/2377 in the
  first or 2173/2460 in the second. Start at TsTo seconds and add
  successive positive finite ICI1, ICI2, ... through nClicks or
  stop before first failed gap. Pair elapsed times from each
  row's own start within 1 ms inclusive, unique both ways.
  Drop a pair if either member is within 1 ms inclusive of
  another row on its tag across the deployment. Keep every
  remaining pair, no pulse, credit or overlap filter. Stop on
  count mismatch (34 series / 156 and 42 / 226).
* [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al.
  version 2, sw15_090aprh10.mat and sw15_090bprh10.mat. Check
  [file hashes](../pair-range.sha256), 10 Hz fs, finite 1-D p
  after squeezing. No angles. The 090b initial fault and both
  release exclusions in [tools/s06.py](../../tools/s06.md) are
  outside the target. Require all samples used after 3 s and
  before 36851 s for A and 32423 s for B, the earlier listed
  B cutoff. Abstain on any missing coverage in a conversation.

## Acceptance

Let b_A=0, b_B be the clock shift. For a direct ray put h=−1, for
a reflected ray h=+1. Define

    F(t) = C(t−b) − √(ρ(t)²+(s+h z(t))²).

F strictly increases since V<C. For each pair report a distinct
rational C times emission time strictly between F(t−µ) and F(t+µ)
on **both** tags at their respective nominal times t. Check both
inequalities, positive depths, speed, pressure and radius exactly
with rational arithmetic and signed squares. Each interval then
contains a physical arrival from that emission. Recover each
arrival time and position by bisection with enclosure width below
10⁻⁶ ms and verify the timing budget. Preserve a reproducible
witness without publishing the underlying S06 records.

## Search and stopping

Use a common reference slant range R and source depth fraction
κ=s/R in (0,1) for both tags. A search approximation to the exact
range at horizontal radius R√(1−κ²)+x is

    R + √(1−κ²)x + h κ z.

Use a mixed-integer linear search with two ray bits per paired mark,
scaled horizontal displacements and depths, a bounded vertical and
horizontal speed split, and linear interpolation between pressure
knots. Permit refinement with the exact ranges. A fit to this
approximation alone never counts. Try finite reference ranges from
500 m to 15 km as numerical starting scales. Report actual source
depth, ranges, receiver speeds, clock shift, largest timing and depth
corrections, ray counts, and smallest emitted gap. Require all
pairs, no deletions or pooling. Report unavailable if pressure
coverage fails, and inconclusive for any search timeout or missing
geometric witness.

Repeat the witness search with C=1450, V=20, µ=1 ms and depth
error 5 m. For each successful setting also try fixed depth
z=max(1 mm,round(p in mm)) at each knot, still obeying the chosen
error cap. The search may adapt its numerical strategy without
changing the exact acceptance criteria. Verify on synthetic motion
including opposite ray choices, reversals, interior pressure knots
and deliberate violations. This is a timing and pressure
counterexample if successful. It does not establish actual range,
bathymetry, source identity, missing-ray probabilities or number
of participating animals.

Additionally try to produce fits with source depth at most 1 km and
all reception slant ranges at most 2 km. These are illustrative
scales chosen for this calculation. Report whether the same
acceptance checks pass with those restrictions. For fixed pressure
round exact stored p in mm to nearest with ties to even. Where
needed the fixed clock on B is the arithmetic midpoint of minimum
and maximum observed B−A over the retained pairs in that block.
