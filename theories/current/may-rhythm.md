# Did the caller change rhythm, or did the recorded peak move?

[T-5026](https://github.com/DenisSergeevitch/whales2human/pull/5026) · @wargoblin with OpenAI Codex · exploratory · 29 December 2026

[Reproduce](../../experiments/may-rhythm/README.md) · [Decisions and prior access](../../experiments/may-rhythm/plan.md) · [Source credits](../../experiments/may-rhythm/sources.md)

**Two selected openings differ by about 0.68 percentage points in the
position of their middle click.** Both recorders preserve that small
difference. With uncertainty over which component to time, even
perfectly matched receiver times can admit different emitted rhythms.

## An example a reader can check

Use [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings),
20 May 2018 off Dominica. Among 22 links between recordings, two
openings about 83 s apart were marked external on both devices.
Neither label identifies a particular caller. We already knew
the matches when choosing this test.

Given the first and third local peaks, find the strongest 43-sample
window at least 20 ms inside them. Use its center as the middle click.
Transfer the fraction of total duration elapsed at that center to
the other recorder's own endpoints. Swap the openings to make a foil.

| Absolute error in ms on the target | Same opening | Other opening |
| --- | ---: | ---: |
| First, recorder R | 0.0104 | 5.481 |
| First, recorder S | 0.0104 | 5.602 |
| Second, recorder R | 0.1038 | 5.184 |
| Second, recorder S | 0.1037 | 5.069 |

The [pairing procedure](../../experiments/may-rhythm/contrast-plan.md)
already required corresponding annotated gaps within 2 ms. That alone
bounds transfer error at the annotated middle by 2 ms. The subsequent
interior search ignores that middle label, but cannot undo selection.
The smallest residual is less than a sample. It measures consistency
of ratios, without demonstrating sub-sample precision. The directions
and window widths are repeated views of one comparison.

The earlier [two-tag study](../../experiments/opening-transfer/README.md)
found a binary spectral score unchanged under a partner swap. This
timing score changes on two selected openings. Neither result evaluates
a whale's response. [The original contrast test](../../experiments/may-rhythm/may-distance.md)
also failed here. R had the weaker signal twice, with a quieter
background that gave it an advantage of only 2.695 dB on one opening.
We required at least 6 dB in each direction.

## What would identify a change at emission?

[The timing analysis](../../experiments/may-rhythm/may-rhythm.md)
allows source and receiver speeds up to 5 m/s, acceleration up to
5 m/s², range at least 10 m, uniform direct paths at ≥1450 m/s,
20 ppm per clock and 0.5 ms error per mark. These are assumptions.
We did not measure the trajectories.

* If the direct component is detectable and occurs no later than its
  selected peak, the two ranges for the emitted ratio do not overlap.
* If later detectable windows up to the stated cutoff are allowed,
  the ranges overlap. [Two explicit continuous-velocity constructions](../../experiments/may-rhythm/may-rhythm.md#actual-ambiguity-in-arrival-times)
  produce identical arrival times at all twelve marks. In one the
  emitted middle fraction stays fixed. In the other it changes.
  The two explanations need not predict the same pressure or have
  the same likelihood.
* An earlier component independently tied to the same emission could
  disqualify a proposed late direct arrival. That path label is a
  missing observation. No choice among the models is justified here.

## A test on new encounters

Identify one caller and the corresponding direct components independently
of within-triple rhythm. Pair recordings using external clock ties,
geometry and coverage before revealing the middle clicks. Fix the
motion and marking budgets from independent calibration. Withhold
whole encounters, match duration and coarse gap order within caller,
and compare the absolute transfer error with a within-group swap.
Report missed and ambiguous components as well as successful transfers.
An advantage that vanishes on the independently linked encounters
would defeat the proposed transfer effect. An equal-rhythm fit inside
the calibrated errors would leave the emission claim unresolved.

[Two archive leads](../../experiments/may-rhythm/archive.md) specify
what could supply the missing independent measurements. They are
already inspected cases. The [listener question](listener-summary.md)
would additionally require known recipients, their pre-call activity
and independent response annotations. This example cannot address
perception, biological coordination or meaning.
