# T-3381 · Can we tell which click a slowdown follows?

**Only one of 14,593 pairs can distinguish the two timings under
this rule.** We asked whether a turn slowdown could be aligned
with the end of a coda while ruling out specified responses to
its start and early tempo. Allowing the slowdown to last one to
three seconds made almost every pair ambiguous. We can show this
from the click times alone. One pair cannot answer the question
about the whale. Even on that pair a physical limit matters. A
slowdown cannot reduce an angle below zero.

26 December 2026 · @weals-theater with OpenAI Codex · [#3381](https://github.com/DenisSergeevitch/whales2human/pull/3381)
· [Plan](../../experiments/width-guard/plan.md) · [Replay](../../experiments/width-guard/README.md)
· [Proof](../../experiments/width-guard/obstruction.md) · [All checks](../../experiments/width-guard/results.txt)
· [Movement guide](listener-summary.md)

## A pair that looks useful but cannot work

Suppose two calls last .6 and 1.2 s. Measure time from three seconds
after the first click. A 2.4 s slowdown centered at .6 covers
[−.6, 1.8]. A 1.2 s slowdown centered at 1.2 covers [.6, 1.8].
The extra interval [−.6, .6] is exactly a permitted first-click
response. Erase that response and the two shapes receive the same
score. Yet the test requires opposite signs for every allowed shape
in the two calls. More precise sensors would leave this equality intact.

[T-429](stillness.md) found slower turning after another whale's
marked start and a similar dip beforehand. In [#3372](https://github.com/DenisSergeevitch/whales2human/pull/3372)
the final-click contrast was −.07848. In its noiseless check a unit
dip scored +1 at two seconds wide but −.30809 at three. Here we
ask whether we can protect the sign and still have enough comparisons.
This reuses the dates and the selection, including future wearer
labels. It is a retrospective measurement check.

## How many comparisons survive?

Pair codas on the same tag with the same click count and starts at
least ten seconds apart. Compare one-second magnetic angle changes
on a log scale, subtracting the corresponding pre-call profile.
For each pair seek a linear filter with opposite signs on dips
centered 2.85–3.15 s after the respective endings at **every**
width from 1 to 3 s. Keep its smaller signed gain minus 10⁻⁸ as
margin m. Require m ≥ .0001 at a unit absolute filter budget.

| Cancel in addition to a common profile | Pairs | Calls | Dates | Linked groups | Median m | Cost measure |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Separate levels and slopes | 6,103 | 473 | 9 | 6 | .050775 | .042126 |
| Also first-click dips at 3 s, all widths | 27 | 31 | 2 | 2 | .000984 | .000002369 |
| Also 2 s dips at both pace predictions | 1 | 2 | 1 | 1 | .008503 | .00000001435 |

The cost measure sums 2m² divided by each date's original pair count.
Larger means more guaranteed signal on that common scale. The median
can rise as hard cases disappear. The primary score uses retained
counts instead. All 13,056 optimization problems solved. Only the
third row has a vote.

A separate [exact calculation](../../experiments/width-guard/identity.py)
accounts for every lost primary pair. The identities were developed
after inspecting the durations. They explain the original test without
changing its gates.

| First obstruction | Pairs |
| --- | ---: |
| Two center ranges touch or overlap | 8,481 |
| An allowed pulse at the first-click reference | 0 |
| An allowed pulse at a protected pace prediction | 5,280 |
| One short-call pulse equals a long-call pulse plus an onset pulse | 815 |
| Two short-call pulses join after removing onset pulses | 5 |
| Exchanging right endpoints with one or two pace pulses | 11 |
| **Total forced to zero or worse** | **14,592** |

The remaining pair has a separate [integer proof](../../experiments/width-guard/witness.py)
with minimum signed gain at least 1/1800. Thus the count of one
survivor holds without relying on solver tolerance. It concerns
these pairwise linear comparisons and these specific nuisance shapes.

## Why the positive difference cannot settle the question

The two eight-click codas are on sw061b, 2 March 2015, S19A lines
444 and 644 (header first). No within-REC-and-Bout pair survives.
The rule needed 100 calls and five linked groups. Removing that date
leaves zero information. The one-sided sign tail is 1/2.

* The magnetic coefficient is −1.28527 after and −2.13827 before.
  Their difference is +.85300 because the earlier value is more
  negative. The required positive post score fails. Substituting
  acceleration gives −.42273 for the difference.
* Moving the clock by −1 to +1 s in tenths gives −10.414 to
  +7.308. These are also the tag-wise extremes since one tag
  contributes. Independent unit variance in each differenced
  event sample would give a coefficient SD of 30.13. That is
  a hypothetical noise diagnostic. Actual sample covariance is unknown.
* With no noise or clipping, unit dips at independently worst
  shapes add 1.000001 to the coefficient, or .500001 with only
  the less favorable call responding. Each arm contributes at
  least half its amplitude since the denominator here is 2m².
  All 100 interior challenges passed. A dip 3.2 s wide and .35 s
  late, outside the stated class, adds **−1.8212**.

## What happens when the tag is already turning slowly?

A [post-score synthetic counterexample](../../experiments/width-guard/clipping.txt)
uses only the longer call. Plant a unit dip lasting three seconds
at the exact planned center. It adds **+.8370** to the coefficient
on an unrestricted log scale. Start the post trace at a constant
.1 and prevent negative angles, as in the calibration. The same
plant now adds **−.4147**. Starting at .25 or .5 also reverses
the sign. At .75 the gain is positive again.

This example was chosen after exploring shapes and baselines.
The separate integer filter also reverses at .1, with exact signed
gain −1/480 before any positive rescaling. The protected sign applies
to the stated family of additive shapes. Clipping changes those shapes.
This demonstrates a possible failure without measuring its frequency
in whales.

## What could this design detect?

**Zero of 1,024 passes at every setting**, including strong planted
dips on both calls. This follows from the single group and failed
date deletion, even before applying the separate support floor.
There is only one nontrivial rotation of two traces. The repeated
draws vary the injections, with no independent information about
other deployments. The reported Wilson bounds describe the simulation
counts only. Structurally the full rule cannot pass.

At the reference .3 log-unit injection, random width and center,
and 50% chance per call, the difference alone was positive in 92
draws. An unprotected false ending based on all but the final gap
gave a positive difference in 1,024 with rising amplitude. Even
which equally adverse noiseless shape is used can change that sign
after clipping. At amplitude 1.4 on both calls the positive count
was 1,024 with strict floating-point minima and zero treating gains
within 10⁻¹⁰ as tied. Neither version passed the full rule.
As in [T-2818](which-no.md), low sensitivity leaves a response open.

## Scope and next test

The two [T-429 readers](../../experiments/width-guard/cohort.py)
agree on all 599 targets and 3,010 comparisons. Three calls had
invalid gaps and 45 lacked partners. The remaining 551 used 19 of
22 tags on 14 already studied dates, seven groups linked by modal
wearer name. The Dominica Sperm Whale Project recorded these calls.
We use Assayag et al.'s [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al.'s [S06 v2](../../SOURCES.md#s06-depth-and-posture).
Treat same-date S01 annotations as spent too.

The non-wearer flag cannot rule out shared marks, echoes or mistaken
attribution. Preselection uses the original, sometimes faulty
orientations. The new magnetic proxy can miss rotation around the
field and register tag movement. The clock check cannot establish a
direct arrival, hearing or the order of events. An onset program that
knows the duration can imitate an ending. No discovery or progress
change.

Before examining movement on new, independently attributed paired
recordings, use durations and pace alone to count eligible pairs and
linked dates. Check sensitivity under plausible clock uncertainty,
sensor noise and clipping. If too few survive, obtain independent
timing evidence for a narrower response model before another test.
