# T-4037 · Reproduce the duration and placement tests

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Result](../../theories/failed/past-pace.md) · [Original plan](plan.md) ·
[Follow-up plan after the uniform comparison](entry-plan.md)

Codex designed the comparisons, wrote both the analytic calculation
and its arithmetic checks, and replayed the source CSV. The checks
use the same data, role assignments and panel. Earlier support counts
were available from [@abarsegov](https://github.com/abarsegov/whales2human/blob/69c9432993ba01357f004d194792345b15ddb778/experiments/solo-history.md).
There are no manual case decisions.

## Input and commands

[S19A](../../SOURCES.md#s19a-retagged-deployment) · Dominica Sperm Whale
Project fieldwork, Assayag, Gero, Paradise and Diamant
([study](https://doi.org/10.1080/09524622.2026.2684665), 2026).
Download the [retagged CSV at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
outside the tree. The repository has inconsistent license notices
and no clear separate data license. Link only. [panel.py](panel.py)
checks the SHA256 in the plan before reading the source. Use Python
3.12 and its standard library from the project root. Replace the
path on each line.

```sh
python3 -I -B experiments/past-pace/score.py /path/to/dswp-2014-2016-retagged-maor-2025.csv
python3 -I -B experiments/past-pace/check.py /path/to/dswp-2014-2016-retagged-maor-2025.csv
python3 -I -B experiments/past-pace/entry.py /path/to/dswp-2014-2016-retagged-maor-2025.csv
```

* [score.txt](score.txt) gives exclusions, date means, individual
  counterexamples, both failed decisions and sensitivity checks.
* [check.txt](check.txt) verifies 283 + 187 + 185 fits under the
  three readings. It reconstructs solo status after removing the
  future, enumerates 16 endpoint settings and eight speed settings
  for each, and integrates independently by splitting the offset axis
  at changes of slope, sign and duplicate eligibility.
* [entry.txt](entry.txt) gives the rank reassignment and comparisons
  holding the current rows fixed. The final count of decisions able
  to change under empirical reassignment is a descriptive diagnostic
  added after the follow-up. No planned threshold changed.

## Panel

The [encounter register](../../tools/encounters.csv) lists the 14
dates from 16 April 2014 through 13 May 2016. The plan joins 31 March
and 1 April 2015 for omissions. Other tags and S01 or S06 views add
no encounters. From 3,030 eligible rows in 186 blocks we find 580
positive overlaps across the two Focal labels with distinct Whale.
The 2 ms screen removes 117, and nine more lack a repeated template
in the block. The 454 retained pairs use 889 rows in 74 blocks.
Earlier solo history is missing for A alone in 55, B alone in 58
and both in 58. The 283 scored pairs use 555 current and 219
predicting rows in 49 blocks. They remain dependent within dates.

Role and eligibility are granted. In [check.py](check.py), at a
cutoff each interval already started is clipped to that cutoff.
It can exclude a prior solo, but cannot become a predictor until
strictly complete. All 454 forecasts or abstentions agree with
this prefix calculation in each reading. The block repeat rule
uses later information to select the panel. A role could have a
duration forecast even if no overlap ever followed.

The [source cautions](../../SOURCES.md#s19a-retagged-deployment)
include missed surface calls and duplicate or reflected clicks.
No inference of silence, source location, attachment, hearing or
delivery follows. A propagation delay constant throughout one call
cancels in its duration, but differing delays between sources alter
relative onsets. The 2 ms endpoint uncertainty is uncalibrated.

## Why the bounds are exact

Write the speed of a latent clock in observed seconds as u times a
function taking values in [1,K]. Each overlap gets its own u > 0.
For fixed spans A and B, divide both integrated speeds by u. On
their intersection the common integral C lies in [h,Kh] for overlap
length h. On the two exclusive parts, X and Y range independently
from their lengths to K times those lengths. Constant speeds on
each of these three sets realize any point in that box, including
when one set has two components. Zero length forces zero integral.

The ratio (C+X)/(C+Y) increases with X and decreases with Y. After
minimizing X and maximizing Y its derivative in C has the sign of
Y−X, so a minimum occurs at h or Kh. For any fixed speed, shrinking
A and widening B can only lower the ratio. Thus we first move both
endpoints of A inward by δ and both of B outward by δ. Call the
new lengths a,b, and compute h on these adjusted spans. All spans
remain positive. The lower bound is

```
L = min(a/(Kb−(K−1)h), (a+(K−1)h)/(Kb)).
```

Swap A and B and take the reciprocal for U. Intermediate values
occur by continuous interpolation of the endpoints and the two
extreme speed functions. With separate speeds in the same range
the common portion places no constraint and we can use h = 0.
An attainable ratio matching the two forecast durations up to
factors in [1/q,q] suffices. Choose u to match either length and
the other then agrees. Thus q must be at least
sqrt(max(1,L/r,r/U)), where r is the forecast ratio.

## Why the placement test has a single cutoff

With R = rq², both terms in L must exceed R to reject on the
lower side. Rearranging gives the threshold T in the [plan](plan.md).
If T is in [0,min(a,b)), a B onset at offset t from A fails this
side exactly when T−dB < t < dA−T. Here dA and dB are the original
lengths. Shrinking A and widening B cancel in both cross-endpoint
differences. The reversed test has the same form with a possibly
different T. Their intervals nest. An always or never failing side
is handled separately in [geometry.py](geometry.py).

Once we know which role starts first, failure therefore occupies an
initial interval of the lag. Removing the forbidden 2 ms regions
creates holes but preserves this ordering. Let f be the fraction
of allowed length in that initial interval and u the fraction
before the observed lag (here u denotes a rank). Failure is
exactly u < f. Equality fits. [entry.py](entry.py) verifies this
identity for all 283 cases. Because f depends on the fixed rhythms,
forecast ratio and leading role, it is unchanged by movement across
the admissible set. We also check the midpoint of each component.
Selection by f uses both current durations and patterns. It is
valid for this conditional timing diagnostic only.

## How sensitive is the result?

| One change at a time | Pairs | Fail separate | Fail shared | Position sensitive | Uniform minus actual on sensitive, points |
| --- | ---: | ---: | ---: | ---: | ---: |
| Main | 283 | 19 | 67 | 101 | −22.27 |
| No adjustment of p | 283 | 21 | 85 | 163 | −28.80 |
| Exact current endpoints | 283 | 19 | 71 | 114 | −30.80 |
| ±5 ms | 283 | 17 | 62 | 98 | −19.62 |
| 1.5-fold speed range | 283 | 42 | 95 | 107 | −28.66 |
| No overlap with any third eligible row | 251 | 19 | 61 | 85 | −23.07 |
| Grant main form | 187 | 0 | 10 | 56 | −9.19 |
| Grant decision tree form | 185 | 0 | 8 | 55 | −9.10 |

For all 283 targets the equal-date failure rate is 21.19% against
16.74% under uniform placement and 20.60% reassigning ranks within
date and leading role. Among the 101 sensitive targets this last
comparison can vary 88 outcomes across five groups. Restricting
donors to other pairs excludes two targets, leaving 99 in seven
groups. On those, expected failure is 59.51% against 65.16% observed.
No rank tied a threshold in any comparison. Reassignment preserves
the marginal ranks within each pool. Shared rows, bout context,
opportunities to enter and selection on duration limit the
interpretation. This is a comparison of fixed pairs. It does not
regenerate a sequence or supply a calibrated chance of imitation.
