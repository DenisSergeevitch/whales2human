# Can the endpoints tell us when to relax the pulse threshold?

29 December 2026 · T-4955 · @eugeneasib with OpenAI Codex

[Steer](steer.md) missed both gain targets. Most of its improvement came
from the louder half. In this follow-up we change **only the final reading
threshold** between arms. Can a level estimate from the outer pulses
rescue paired readings on quiet trains without accepting many more
incomplete trains? This assumes that pulses within a train tend to share
a level. The [detection guide](../../theories/current/start-detection-guide.md)
explains why this still leaves source identity and behavior open.

**Already seen.** On calibration and the first 1,000 old Steer backgrounds
per mode we explored gate ranks 97–98%, raw ranks from minimum through
95%, noise scaling and endpoint factors 0, .45, .50, .55, .60, .65, .70.
With the old graph and 98% gate, lowering the raw rank from 95 to 20%
raised difficult W2 paired reading from 41.20 to 44.25%, but increased
labels on single omissions from 0.05 to 2.59% overall. The .50 endpoint
rule gave 44.25 and 0.51%. For P5 this rule gave 39.30 and 0.39%. These
development choices inform this test. No recordings, external samples,
animal inference, date split or discovery claim.

## Frozen comparison

Use the [Steer plan](steer-plan.md) and its generator and filter at
d784b3b7, changing calibration, test and jitter seeds to 29127901,
29127902 and 29127903. As before, 1,000 calibration and 4,000 new test
backgrounds per mode. Score each 256 ms window from its four channels
alone. Keep all test forms 0–29. One calibration and one test panel,
no exclusions. Stop on nonfinite scores or a failed check of the counts.

All arms share Steer alignment and its gate, with a common correction.
Extend the component graph from relative samples 585…905 to **584…906**
inclusive for the extra taps described in [the support check](steer.md).
Recompute component sizes, denominators and gate calibration on this graph.
Check all six alternative pairs at every index in this range. Require
zero observed switches in the gate between true orders in both families.
This finite test does not prove exact symmetry after rounding.

Use the 3,920th smallest maximum control gate score. Let H and L be the
3,800th and 800th smallest per-background maximum raw control scores,
normalized as in Steer. With the chosen beam, define E as the maximum
endpoint sum across t=620…850, divided by twice the product of the beam's
prefix RMS and the template norm. Use three floors on the weakest winning
raw slot at the selected start, requiring strict exceedance after a passing
gate and unanimous votes.

- High uses H. It is the reference with the expanded graph.
- Low uses L. It tests indiscriminate relaxation.
- Adaptive uses min(H, max(L, E/2)). It requires half the estimated
  endpoint level within these same limits.

Because labels are fixed before the floor, decisions are nested. Check
this for every window. A gain in correct pairs over High and a loss
against Low are each a zero-or-one event. The same nesting applies to
the six-variant mean of labels on omissions.

## Decision fixed before scoring

Each independent simulated background contributes a value in [0,1] to
each relevant mean. Condition on calibration and fixed mode and scale
counts. For each of 19 one-sided limits at total error .05, invert
n D(observed || limit) = log(19/.05), with binary relative entropy and
the usual endpoint conventions. The exponential moment on [0,1] is
bounded by the Bernoulli chord, and the product at different means by
the product at their average. This applies to the nested gains and
within-background means without independence of variants. We chose this
bound before scoring because the differences are nested, unlike the
earlier two-sided changes in hits. These are new criteria. Steer's
previous failed thresholds remain failed.

Require the upper bound for either control to pass the common screen
to be at most 5%. For each of W2 and P5 require all nine limits below.
Use all 16,000 backgrounds except where noted.

1. Adaptive lower bound ≥50% for both orders read correctly.
2. Separate Adaptive upper bounds ≤5% for one-sided availability, any
   wrong label on the two true forms, and the fraction of six mixed
   forms labelled. Upper bound ≤2% for the fraction of six single
   omissions labelled.
3. On 8,000 difficult backgrounds (weak and impulsive), lower bound ≥1
   percentage point on correct pair gain over High. Repeat on their
   4,000 lower-scale backgrounds (even index). Upper bound ≤1 point
   on paired loss against Low in the 8,000.
4. Lower bound ≥1 point on the fraction of omission labels removed
   from Low by Adaptive, averaging six variants per background.

One point is one pair per hundred opportunities or one fewer spurious
label per hundred omissions. Require all bounds, nesting and finite
gate checks. Report all three arms, raw counts by mode, lower and upper
bands, direction of abstentions, control labels and sensitivity to
omitting a mode. Subsets outside the decision are descriptive. No tuning
on the new panel. Independently recompute the decisions. Run
`python3 -IB experiments/rhythm-read/floor.py` with the Steer environment.
