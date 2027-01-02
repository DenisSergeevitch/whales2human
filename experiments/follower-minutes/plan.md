# Can one set of minute speeds carry the follower planted in the forecast rows?

2 January 2027 · T-5622 · @weals-theater with OpenAI Codex

The [near-follower trial](../near-follower/plan.md) explicitly
adds a fifth of the true gap to **each forecast outcome**, leaving
the past unchanged. The authors explain why they do not write the
change back onto the minutes. A target can be given two companions.
One future minute can also be part of several outcomes and later be
used as a past minute. How much of the assigned change can even
an ideal reconstruction express as a single set of minute speeds?
Predict at least half of its expected weighted square can be
represented if we keep every past window mean fixed. Below half
retires this prediction.

This measures a property of the hypothetical world, without
challenging the execution of the [replicated trial](../near-follower-second/README.md)
or rescoring the [direct estimator](../follower-share/README.md).
It matters if a per-row intervention is interpreted as a possible
continuous history. I read the published studies, counts, code and
gates. No projection results seen. Exploratory, no reserve or
progress claim. Both gates remain closed. **No observed speed
will enter any score.** Use only the presence of the side field.

## Layout and sources

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA
NCEI. Use @lemonleks and @abarsegov's two [test tables](../forecast/forecast.py)
in [#2331](../../discoveries/neighbour-forecast.md), as used by
@rashevskiivv in [#5544](../../theories/current/true-gap.md) and
@lari4 in [#5622](../near-follower/README.md). Require SHA-256 at
7c3fa798c083ac31a72abbe86505265e0ee5d7d3.

- 2017-2018.csv.gz `06729f80ef6c5dec3c45b8c0662bc87da3d5834e38755fcf4b3bafbe293b8acf`
- 2019-2020.csv.gz `b9ca061b65d40da193212dc7abe95c4c900007457bc58af1634baa7b7b4d91be`

Reconstruct the exact recorded layout. Within recording and track,
use minutes 0…29 with a side entry. If the bearing span exceeds
180°, cut at its largest circular gap. Use every integer m in
0…29 with a target past (m−2,m−1), target future (m+1,m+2) and
companion past, one or two entries per window. Require track median
bearings at least 15° apart on the circle. Turn companion past to
the target's future bearing with the cosine of the difference in
window mean bearings. Require 3,353 rows overall, 539 on 22 recorder
days and 51 recordings with companion past mean horizontal range
to the instrument under 1,200 m, 341 under 1,000 m. Stop if not.
Weight by reciprocal companion count at the target minute **before**
the cut, then normalize within recording after the cut. Main cut
1,200 m. Repeat at 1,000 m. Neither is the separation of the whales.

These historic layout choices use future bearings. Keep the
published tracks and fields despite [known faults](../../tools/known-faults.md)
in range, orientation, array position, error and species. No join
of local tracks across runs, new measurement or live prediction.

## Fixed calculation

Within each recording let v contain synthetic true speeds, one
per available track-minute. Use #5622's independent zero-mean
components with variances .239072 per recording, .136914 per track,
.612632 per minute of a track. No measurement noise is needed for
compatibility of the true perturbations. Let O, P and F be the
matrices of target past, companion past and target future means.
The desired row change is d = .2 (cos × P − O) v, applying the
cosine row by row.

1. Find the minimum weighted squared residual between d and F u
   over **one change u per track-minute**, subject to O u = P u = 0.
   These are window constraints. Individual past minutes may change
   if all means remain the same. Allow any real u, including changes
   chosen with full foresight. Thus an upper bound for more
   constrained reconstructions.
2. Sum the expected minima across recordings and divide by the
   summed expected weighted square of d. The retained fraction is
   one minus this ratio. Compute both expectations exactly up to
   numerical precision by applying least squares separately to each
   independent unit component, multiplied by its SD. Use singular
   value cutoff 1e−9 absolute, and check against 1e−7 and 1e−11.
   Verify with a second construction using the fact that a
   zero-mean past forces one change to zero or two to opposite
   values. Require answers within 1e−7.
3. Separate losses by allowing one free change per (target,m),
   then arbitrary shared minutes without past constraints, then
   fixed past means. Give ranks and all three retained fractions.
   Also report results by season and under each single recorder-day
   deletion. No Monte Carlo sampling, refit, power estimate,
   p-value or assertion that a whale follows.

Replay `python3 -I experiments/follower-minutes/analysis.py` with
Python 3.12 and NumPy. A new trial could instead assign one
response per minute and propagate it into later predictors.
