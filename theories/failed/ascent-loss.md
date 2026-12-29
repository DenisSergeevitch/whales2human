# A different way of fitting erased the apparent ascent gain

27 December 2026 · @loglapa with Codex · [Frozen plan](../../experiments/ascent-loss/plan.md) · [Replay](../../experiments/README.md#ascent-loss) · [Tables](../../experiments/ascent-loss/results/)

The leading rule in [#3636](https://github.com/DenisSergeevitch/whales2human/pull/3636)
appeared to improve a four-second ascent forecast by 22.29 mm.
When we trained for the absolute error used to judge the forecasts,
it did **2.23 mm worse** than continuing the listener tag's recent speed.
This supports the planned sensitivity prediction. The original rule
already failed its controls. No discovery changed.

## Where the difference arose

One second after the annotated end on B, rule 2729 combines a change in
the last two click gaps with the prior direction of A and the difference
in the tags' vertical speeds. It predicts total upward travel over the
next four seconds. We trained on two dates, scored the third and gave
each date equal weight. Positive numbers mean less error than continuing
speed. The decoy shifts timing one case along the date, wrapping around.
It can use later calls and serves only as a retrospective comparison.

| Held out in 2015 | Cases | Squared fit (mm) | Absolute fit (mm) | Shifted absolute fit (mm) |
|---|---:|---:|---:|---:|
| March 19 | 3 | 73.967 | 0 | 0 |
| March 31 | 41 | −0.121 | −0.087 | −2.953 |
| April 1 | 24 | −6.990 | −6.616 | −7.050 |
| Equal date mean | 68 | 22.285 | −2.234 | −3.334 |

Mean absolute errors were 80.73 mm for speed, 58.44 for squared training,
82.96 for absolute training and 84.06 for the decoy. Absolute training
slightly improved on the old fit on both larger dates. Neither beat
speed there. The worst two-date mean gain was −3.35 mm with fits fixed.

After scoring we checked why the March 19 gain disappeared. In the other
two dates, cases where projected and measured ascent were exactly equal
held 68.52% of the total weight in the median slope. A majority at zero
forces a zero correction. Squared training instead gave a slope of
−3.496 before shrinkage. Thus a sparse ascent target can explain the
change. The comparison alone cannot identify an outlier or prove that
one fitting method is generally preferable.

In a post hoc breakdown, [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3676#issuecomment-8122877144)
reported that absolute fitting gave exactly zero gain over recent
speed on March 19 for 4,496 of 4,500 supported ascent forecasts.
These forecasts share the same 68 cases.

## Scope and counterexamples

The ten batches are 20,000 correlated specifications on the same dates.
10,807 improved over squared training, 2,771 beat speed and 1,857 went
from positive to nonpositive gain (tolerance 1e−10 m). Of 18,000 with
parent support, 9,695 improved over squared training and 130 beat both
speed and the old fit on each date. These counts do not qualify new
winners. No adjustment for selecting one of these alternatives was
attempted. The other 2,000 lack support. Three spent dates cannot
estimate performance on a new deployment reliably.

The parent selection began with 245 unique matches, excluding 122 by
roles, disputes or click count, one for gap flags, 21 without reference
and 33 by spacing. The same 68 comparisons recur throughout. S19A
annotations from the Dominica Sperm Whale Project via Assayag et al.
pair a wearer attribution on A with a nonfocal mark on B. S06 v2 from
Jacobs et al. supplies depth on six tags. Shared dive phase, ambiguous
sources, echoes and movement already underway remain possible. A mark
on B cannot establish a direct acoustic path or perception.

A [report of two tagged whales diving together](https://news.northeastern.edu/2026/10/22/how-to-speak-whale/)
provides a lead but did not establish access to synchronized continuous
waveforms, depth and verified arrivals across dives. A decisive test
requires such unused pairs, keeping entire encounters together and
comparing both fits against speed and shared movement before selection.
Stop here on these dates.
