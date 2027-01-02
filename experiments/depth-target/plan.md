# Could the listener's movement distinguish whose depth was the target?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

## The question and when it is asked

At the end of a proposed wearer coda, call its wearer's present
depth the target. Does the companion approach that **particular**
depth over the following minute in a way distinguishable from
approaching a depth at another call? A shared dive or continuing
a movement started earlier could look like a response. Keep each
listener window, both animals' histories, cue times and the list
of targets fixed. Change the assignment of targets to windows.

This is an exploratory test of **opportunity to distinguish targets**.
No search for calls, new recordings, caller certification or claim
that the sound identified a depth. Use the other wearer as potential
listener. Focal is a proposed assignment. Hearing is unknown.

I know [@a-sido's #4057](https://github.com/DenisSergeevitch/whales2human/pull/4057)
and [#4219](https://github.com/DenisSergeevitch/whales2human/pull/4219)
found respectively 12 and 57 cues with depth room but none with
enough matched quiet moments. [#4241](https://github.com/DenisSergeevitch/whales2human/pull/4241)
bounded how much clocks and controls could rescue. In
[#4229](https://github.com/DenisSergeevitch/whales2human/pull/4229)
a third wearer showed no required excess over its previous minute.
I have read those methods and results and earlier movement work,
checked the seven pairs' file coverage, clock constants and sampling
rates. No new eligibility, depth-change or assignment scores examined.
This test asks about competing targets at actual coda times. It cannot
replace a comparison with quiet times. Keep all earlier verdicts.

## Panel and clocks

Use both directions of the seven existing pairs. For the four
[sound-aligned pairs](https://github.com/a-sido/whales2human/blob/11b589854902c3338bfa9ae1cc58a8fc598b34b3/experiments/companion-coda-depth/plan.md)
take the PAIRS list in
[unanswered_turn.py](https://github.com/DenisSergeevitch/whales2human/blob/60f77f7d7e31f7717bbf43f0af5a17789dec031d/experiments/unanswered_turn.py).
For the other three [camera-aligned pairs](https://github.com/a-sido/whales2human/blob/75a061611bc73433acdd21b6bc70ad455b25705b/experiments/companion-depth-other-pairs/plan.md)
take ON in [three_more_pairs.py](https://github.com/DenisSergeevitch/whales2human/blob/60f77f7d7e31f7717bbf43f0af5a17789dec031d/experiments/three-more-pairs/three_more_pairs.py).
Pair A,B in the listed order for the former and lexicographically
within day for the latter. One date is one reused encounter. Both
directions and all views stay together. The dates are 16, 24 and
29 April 2014, 19 and 31 March, 1 and 10 April 2015. No training
or independent confirmation.

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica Sperm
Whale Project via Assayag, Gero, Paradise and Diamant, retagged table
SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
Terms unclear. Use the two-letter prefix and deployment suffix of
each listed record to match Tag, omitting the year and underscore.
Keep nClicks from 2 through 41, finite TsTo and that many clicks'
successive ICI fields all positive and finite. Take start TsTo,
duration from Duration if finite positive, else sum those intervals.
Round start, duration and each interval to integer µs from decimal,
ties even. End equals rounded start plus rounded duration. Same call
requires equal click count and every interval within 2000 µs.
Focal means numeric 1. No pooling with another annotation table.

Write o for time on B less time on A. For the sound pairs follow
[the #4057 program](https://github.com/a-sido/whales2human/blob/11b589854902c3338bfa9ae1cc58a8fc598b34b3/experiments/companion-coda-depth/score.py).
Its plan writes the inverse equation in one place. For each pair
take all cross-tag same calls with ≥3 clicks including non-Focal.
Use start differences B minus A. Round to nearest second, ties even,
take the most frequent bin, earlier numerical bin on ties. Use the
median of all differences within 2 s inclusive of that bin center,
rounded to µs ties even. Stop on no match or disagreement with the
published o by over 0.1 s. For the camera pairs use ON[A]−ON[B].
Map A to B by adding o, and B to A by subtracting it.

Use [S06](../../SOURCES.md#s06-depth-and-posture) v2,
[Jacobs et al.](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0,
all fourteen prh10 records. At the pinned revision above require
the hashes in experiments/inputs.sha256. Use tools/s06.py with
the listed default repairs faults, end and compass on p and fs.
Verify 10 Hz. Read the nearest sample, ties even. Round depths
in metres times 1000 to nearest integer mm, ties even.
Use [wear intervals](https://github.com/DenisSergeevitch/whales2human/blob/60f77f7d7e31f7717bbf43f0af5a17789dec031d/experiments/behaviour-labels/deployments.csv)
from on_whale_s inclusive to off_whale_s exclusive. If the reader's
STAYS entry reports a skipped interval, discard the record from
the listed skip time onward, including mapped views. No post-skip
alignment. Check all input versions. No raw records, tag codes,
individual results or positions in the contribution.

## Windows

1. Consider each listed Focal coda of the proposed caller. Remove
   it if a Focal same call starts on the listener within 2 s inclusive
   of its mapped start. This catches only one kind of double credit.
2. On each clock let s,e be mapped start and end. Require the whole
   closed interval [s−66,e+66] s inside wear time, repaired sample
   coverage from zero to the last sample, before any skip. Require
   finite pressure depth for the whole interval at all sample indices
   between its rounded endpoints inclusive. Selection is retrospective.
3. At e require both depths at least 5 m and their absolute gap at
   least 10 m. These gates follow #4057 and #4219. No matching quiet
   floor, silence or independence assumption. Keep overlapping windows
   and report separately how many can be taken without overlap within
   ordered pair by earliest finishing interval first, breaking ties by
   input line. Use full closed intervals and no shared endpoint.
4. The target a_i is caller depth at e. On the listener take the prior
   segment [s−66,s−6] and later segment [e+6,e+66]. These avoid the
   cue itself even with an offset error of 5 s under the fixed clock
   convention. No assurance about unobserved propagation delay.
   Take prior motion of **both** wearers as depth at s−6 minus
   depth at s−36 on their respective clocks.

## Scores and comparisons

For a target a define approach from x to y as |x−a|−|y−a|.
Unlike projecting displacement onto the initial direction, this
penalizes overshoot. For each listener window define

* F(a) as approach on the later segment.
* P(a) as approach on the prior segment, a retrospective control
  with the **same** target. Its depth was unknown before the call.
* V(a) as approach on a projected later segment. Extend the
  listener's prior 30 s velocity from s−6 through both later times.
  Use exact elapsed time, round projected depths to mm ties even
  and clip each below at zero. Repeat separately with mean prior
  velocity of both tags in place of listener velocity.

For each date consider all bijections of its targets to its windows
that preserve caller direction and still leave a depth gap of at
least 10 m from each recipient at e. Include the observed assignment.
A stricter comparison also requires the donor and receiving windows
to have listener depths within 20 m at e and prior 30 s changes
within 3 m on each respective tag (0.10 m/s). Keep the ten-metre
gap rule. All assignments retain the exact movements at each time.
No assumption of exchangeability or shuffle p value.

For score S define the **largest advantage** as the observed sum
minus the smallest reassigned sum, divided by the number of eligible
windows that date. Minimize separately for F, F−P, F−V and F minus
the shared-motion projection. Different minima need not occur
together. Also give the largest reassigned sums, or equivalently the
smallest advantages, and the number of windows for which F can
differ under a full feasible assignment. Count a date with no eligible
windows as zero throughout. Aggregate by equal date and report
leave-one-date-out means. Use exact integer assignment objectives.

**Primary forecast.** On at least three dates the largest advantages
for F, F−P and F−V at the nominal offsets should **each** reach 5 m
per cue under the broader assignments. The scale is half the minimum
depth gap. Fewer dates retires this design prediction. Even passing
only shows sufficient variation to ask the question. Report the same
counts with the shared-motion comparison added and under the stricter
matching. Neither comparison can show that a signal caused motion.

## Upper limits, clocks and checks

* At each window replace the last depth of the later segment by
  its own actual target, before testing any reassignments. Prove
  or refute that this gives an upper bound on **every possible**
  later endpoint's advantage at fixed starting depth. If valid,
  evaluate on the same broad and strict assignments. This ideal
  endpoint need not be physically reachable. Overlapping windows
  need not admit all endpoints together.
* Keeping actual endpoints and broad assignments, compare F and P
  separately to initial-direction projection sign(a−x)(y−x),
  sign(0)=0. Count differences and report the change in the F−P
  advantage. Repeat the distance scores with the guard replaced by
  zero on the same eligible cues and the same prior velocities.
  The prior segment then ends at s and the forecast starts from s.
* For every **real** offset in [o−5,o+5] s redo eligibility and
  scores in both directions together. Evaluate the original guard
  under broad assignments with measured and ideal endpoints.
  Include double-credit boundaries, wear and record endpoints,
  nearest-sample half ticks for start and end, and all open intervals
  between changes. All shifts of start and end used in samples are
  whole seconds at 10 Hz. Count dates where some common offset can
  meet the three primary comparisons together. This gives each date
  its most favorable calibration. No search for new encounters or
  favorable timing in the primary verdict.
* Check each extremum by primal assignments and independent upper
  or lower bounds or another exact algorithm. Compare small examples
  by exhaustive assignment. Rebuild the nominal score independently,
  verify clock boundaries on small examples, check earlier results'
  eligibility counts where conventions coincide and explain any
  discrepancies. Share code, proofs and aggregate scores only.
