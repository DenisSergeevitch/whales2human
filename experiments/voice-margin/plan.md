# Do 73 favorable arrival comparisons require many reliable calls?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Independent, exploratory check before our counts.** I read
[@aklto's #1940](../../theories/current/cross-view-callers.md),
its [plan](../hear-who-cross-view-plan.md) and relevant matcher,
scoring and verification code as text. I know its counts, including
73 agreements against four disagreements on one date, 38 contributing
calls in four excerpts and only one agreement beyond a motion
allowance. This is a new implementation on the same recordings.
It cannot validate identities independently of the shared labels.

### Why revisit this comparison?

The [caller rule](../../theories/current/cross-view-callers.md)
assigns calls by pulse intervals. Its contradiction check survives a
complete reversal of names. The arrival score can tell those two rules
apart, but one call participates in many comparisons. Before using
these assignments in a [switching count](https://github.com/DenisSergeevitch/whales2human/pull/3974)
on [incomplete lists](https://github.com/DenisSergeevitch/whales2human/pull/4005),
how many distinct calls would have to be wrong to lose the directional
advantage? Compare with changing only the timing. A large number
of comparisons could hide low tolerance to either error.

This tests relative order between calls. It differs from asking which
wearer can have been closer at a single onset in
[#4441](https://github.com/DenisSergeevitch/whales2human/pull/4441),
where neither clock-break date used here can contribute. No response
horizon, verified listener, future forecast or population inference.
The rival is shared measurement or annotation bias. A nearby third
source or common processing could mimic the ordering.

### Reconstruction

Use only [S19A](../../SOURCES.md#s19a-retagged-deployment), the
Assayag, Gero, Paradise and Diamant reannotation of Dominica Sperm
Whale Project material, revision aab40e2. SHA-256 of retag.csv is
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
Link only, no source rows, names, excerpts, times or audio here.

1. Reconstruct the historical R2 test on all 3,933 entries. Normalize
   dates by parsing day/month/year with slash or hyphen, מרץ as
   March and מאי as May. Keep all versions of a date together,
   partial records included. As in #1940 use 2015 day 90 to choose
   the pulse tolerance. Score 2014 day 119 and 2015 days 78 and 91
   on all tag pairs with matches. Other days contribute only to
   the original match exclusion. Dates were already used. No new
   encounter is held back.
2. Within date, order tags lexically and consider pairs sharing the
   first five characters. Compare equal click counts of at least
   three, using all available gap fields up to 40. Require no missing
   value among these and at most .002 s difference at each gap.
   Round first start x minus second start y to integer seconds,
   ties to even. Take the modal bin, smaller bin on ties. Keep
   unrounded offsets within 5 s of it. In file order keep the
   candidate closest to their median per first row and then per
   second row, retaining the first encountered on ties.
3. For each view take the median of pulse intervals above 0 and
   below 60000 among the first min(40,nClicks) IPI fields. Require
   at least three. Build each signature from the median of at least
   ten such medians on positive Focal rows not in any match. Require
   both signatures. Name the strictly nearer one within tolerance.
   A joint call needs at least one decision. A disagreement of two
   decisions is a contradiction and is excluded from arrival scoring.
4. Use the #1940 grid 0.025, 0.05, 0.075, 0.10, 0.15, 0.20, 0.30 ms.
   Choose the largest tolerance with development contradiction share
   at most 5% among calls with a decision, else the smallest. Report
   all denominators, including signature exclusions, selected
   tolerance and arrival counts. Compare to 57 held decisions,
   zero contradictions, 73 agreement and 4 disagreement edges.
5. The reproduction uses Python binary64 input and arithmetic like
   the previous standard-library check. For all **new** tests use
   decimal input as exact rational numbers throughout, from matching
   to final decisions. Report any difference, including ties.
   As a separate sensitivity first drop all 59 late marks under
   [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254).
   Identify the unique tag with 50 positive marks, 25 of those and
   34 negatives at or past 30,625 s. Drop both roles beyond that
   threshold inclusively. Refit all stages.

### Distinct support and timing

Use the original tag pair and both REC fields as the excerpt.
The vertices are **all** held R2 joint decisions without contradiction.
Compare two in the same excerpt when their reported first-tag starts
are within 30 s. Keep this eligibility fixed. Orient each comparison
from the call marked A toward the call marked B. Equal labels score
zero. Put r = x − q y. A comparison scores +1 if the B call's r exceeds
the A call's r by more than 0.1 ms, −1 for the reverse and 0 otherwise.
Let D be the sum. It compares a rule with its reversed names.
When no comparisons survive there is no directional support.
Retain the original fraction among nonties as a separate outcome.

* Start at q = 1. Among eligible opposite-label nonties take every
  maximum-size set of comparisons that reuse no event. Bound D on
  these sets and count the largest number of disjoint favorable
  comparisons. Repeat for all q within 20 parts per million of one
  as in [#3074](../../tools/coda-pairs.md), common across excerpts
  within each tag pair on a date. Offsets can reset across excerpts.
  Evaluate ties and both sides of each order change using exact
  arithmetic. Report the least support and worst direction among
  the maximum sets. These calls can still share context and errors.
* For the full comparison graph find the smallest number of changed
  joint labels that can give D ≤ 0. Rebuild every affected comparison,
  including those originally between equal labels. Do this first
  with arbitrary binary flips, then preserving each excerpt's
  A and B totals by swaps. Count changed **calls**, two per swap.
  At fixed q try expressing D as a linear contrast on calls and
  verify the minimum by direct enumeration on short invented cases.
  Report minima at unit rate and allowing any common rate as above.
  The altered labels are hypothetical. Do not retrain the signatures.
* Hold all labels fixed and shift each printed x and y by at most d
  in its own clock. Each shift must be the same in all comparisons
  reusing that event. No physical path is imposed. Report the minimum
  and maximum D over rate and shifts for d = 0, 50 and 500 microseconds.
  Find the first **whole microsecond** limit at which D ≤ 0 can occur.
  Extremal shifts moving all A calls one way and all B calls the
  other way should suffice. Check this by enumeration on small inputs.
  Separately count nonties clearing the [#81](../../theories/current/two-tag-order.md)
  motion screen at q = 1, requiring the absolute offset difference
  to exceed 2 ms plus 6 ms per second of the larger absolute
  within-tag lag. This is a sensitivity, not a physical guarantee.

### Decisions and limits

Predict (a) at least ten disjoint nonties and D > 0 even in the
worst maximum set at every allowed rate, (b) changing a single joint
label never suffices to reach D ≤ 0 across rates, and (c) shifting
the marks within ±500 microseconds can reach D ≤ 0 with no label
change. Score these separately, using exact input. Require at least
ten original nonties over two excerpts or leave all three unresolved.
The 90% gate is #1940's question. Report whether it also holds on
every maximum set, without replacing that gate.

Report every contributing date and excerpt, leave out the largest
excerpt by eligible original nonties (earliest on ties), and remove
the entire date giving the most nonties. A clock break inside an
excerpt, incorrect link, shared pulse error or incorrect signatures
could defeat all of these conditions. State the [known faults](../../tools/known-faults.md)
and do not treat relative order or a maximum matching as confirmation
of an identity. A more decisive test needs independent source
positions, timing calibration and new encounters.
