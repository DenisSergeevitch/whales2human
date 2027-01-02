# Can motion, clock rate and arbitrary re-pairing rescue a single direct path?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

## Why this comparison

[#3389](https://github.com/DenisSergeevitch/whales2human/pull/3389)
finds fixed-ray conflicts under a stationary emitter, common time scale
and fixed links. [#3345](https://github.com/DenisSergeevitch/whales2human/pull/3345)
rematches whole catalogues under an imposed rate bound.
[#759](../../theories/current/braided-paths.md)
studied short overlaps. [#1343](https://github.com/DenisSergeevitch/whales2human/pull/1343)
tested clock rate on individual sequences. Here grant independent
motion of all three bodies, **any** positive relative clock rate and
every one-to-one re-pairing of the retained marks at once. Give a
speed limit a physical meaning and try to construct the rival, even
when the receiver separation and clock intercept are completely free.

We have seen both complete exchanges, conflicting series, previous
free-match scores and fixed-ray failures. No score for the joint
optimization in this plan has been computed. This is a methods test
on one used date, 31 March 2015 off Dominica, overlapping S01.
No independent replicate. We do not study an animal's response or
identify a listener or a caller. A distant moving source, missed
marks, copied pulses, path switches, clock errors and wrong links
are all possible. A direct-path failure cannot settle how many
animals made these calls. See [#3379](https://github.com/DenisSergeevitch/whales2human/pull/3379)
for a stationary example with route changes, and
[#3435](https://github.com/DenisSergeevitch/whales2human/pull/3435)
for a calibrated timing map and a spatial cap. Neither is assumed here.

## What counts

Take the [#3389 mask](https://github.com/weals-theater/whales2human/blob/6f4e4846ae775da82ee669d298b3885e25ed6671/experiments/ray-curvature/plan.md)
on the two sw090 exchanges, exactly as recorded below. Build two
lists **before** erasing the links. The lists depend on those links.
We make no claim about an unbiased sample or total detection.
The two tags and the two excerpts do not provide separate dates.

* Dominica Sperm Whale Project recordings and Assayag, Gero,
  Paradise and Diamant (2026), [S19A](../../SOURCES.md#s19a-retagged-deployment),
  aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93, SHA-256
  `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
  [Links](https://github.com/DenisSergeevitch/whales2human/pull/3074)
  by @lemonleks at 986269cf39559b823b2d07670f07982158bcd7b7,
  SHA-256 `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`.
  No inputs to be republished.
* Header is line one. For the S19A sw090a and sw090b links keep
  endpoints uniquely linked both ways within that tag pair. On
  both sides require (Tag,REC,Bout) as on lines 2092/2377 in
  exchange one and 2173/2460 in exchange two. From TsTo in seconds
  add ICI1 onward through nClicks, stopping before a nonpositive,
  absent or nonfinite gap. Match elapsed times from the two starts
  within 1 ms inclusive and unique both ways. Reject any pair
  with a time within 1 ms inclusive of a different row on its tag
  anywhere in the deployment. Require 34 series with 156 pairs,
  and 42 with 226. Retain each original row and zero-based ordinal.
* Sort each list by time in ms, line, ordinal. Erase all matching
  and series labels for the main test. Every retained mark must
  have one counterpart on the other list after omissions. Each
  remaining matched pair is a distinct direct emission. No extension
  from the rejected part of the catalogue. In each excerpt separately
  allow A as the physical clock and B as b + q t, b arbitrary and
  q any positive number. Local mark errors at most µ ms each.
  No acceleration, pressure, range, direction or spacing condition.

## Decision rule

Use the [speed envelope and proof](envelope.md). For a common speed
ceiling V on source and both receivers, put C = 1500 m/s and
K = ((C+V)/(C−V))². One speed bound throughout each excerpt,
with any turns and changes of velocity. Solve in exact ratios.

1. **Primary.** At V = 10 m/s and µ = 0.5 ms, can one moving
   source explain the retained lists after removing **at most one
   arbitrary mark from each tag** and rematching everything else?
   Expect exclusion in both exchanges. A survivor in either defeats
   that prediction. Report cases separately. A surviving interval
   is a compatibility result. Verify a constructive one-dimensional
   example or flag infimum and tie issues as in the proof.
2. Compute the sharp speed infima with no loss and with up to one
   loss per side, optimizing q in each case. Report an attaining
   deletion choice and limiting pairs of ranks, ties broken by
   increasing deleted A and B indices in the two sorted lists,
   no deletion first. Contrast q fixed at 1 on the same lists.
   Keep exact underlying ratios. Round reported speeds to 0.001 m/s.
3. At V = 5 and 10 m/s and µ = 0.5 and 1 ms, find the least k
   omissions per side that pass with q free, then with q = 1.
   Search from k = 0 to 12 inclusive, stopping at the first
   certified feasible value. Report >12 if all fail. If a search
   is unresolved after 2 million explicit alignment branches at
   any k, report the last proven lower bound and any feasible
   upper witness. State counting convention for equivalent states.
   An adjacent-interval relaxation may certify exclusion, never
   feasibility on its own. Every positive example requires an
   all-pairs check. These ceilings are sensitivities, uncalibrated
   biologically.
4. Drop each **linked series** in turn from the input before
   erasing links. Recheck primary feasibility on the rest with
   one additional arbitrary omission per side. Count the number
   that overturn exclusion and name them. Do not use results to
   change other screens. No date remains when this one is removed.

Report all control failures and possible ties. Use a second time
reader and an independent enumeration for the primary condition.
Check exact slope and order boundaries, reversed recorder roles
with a corresponding clock transformation, a change of origin,
and hand-constructed clocks. On 400 synthetic small problems with
seed 34351, lengths 4 to 9, compare exact maximum counts against
exhaustive order-preserving matchings. Include true common clocks,
integer timestamp perturbations, competing paths and different
deletions on the two tags. For at least 100 planted admissible
three-body cases, require no false rejection with the correct
omission allowance. If a check disagrees, debug before interpreting
any field score and retain a note. No species-level null, threshold
selection or probability claim. No listener power inference.
