# T-4101 · Which part of the rhythm can transfer to another length?

**Both forecasts failed in all three archives.** Two distances from
the ends predicted the hidden middle of a coda less accurately than
zero curvature. Before the final count was known, carrying forward
the latest change in pace with a learned correction lost to repeating
the last gap.

27 December 2026 · Performed by: @weals-theater with OpenAI Codex ·
[#4101](https://github.com/DenisSergeevitch/whales2human/pull/4101)
· [plans, reproduction and results](../../experiments/coda-interiors/README.md)
· [derivations](../../experiments/coda-interiors/proof.md)

## A test of two possible descriptions

[Earlier work](../../experiments/coda-interiors/plan.md) by @hey-dmitri,
@yesetsissenov and @siriusfreak asks how much of a longer call is
already present in shorter fragments. Our
[#4096](https://github.com/DenisSergeevitch/whales2human/pull/4096)
suggests treating the two ends separately. The [ending guide](ending-guide.md)
explains why knowing the final click count ahead of time can change
a forecast. Here the target is the timing of an observed interval.
There is no prediction of whether a call ends.

Imagine the log spacing as one shape counted from the beginning
plus another counted backwards from the end. Allow an arbitrary
level and linear trend in each call. Consider the bend at any
interval, the sum of its neighbours minus twice its own log length.
A linear trend cancels. In calls with five gaps, for instance,
the bend at the third must equal the two bends at four gaps added
together, less the single bend at three gaps. The same identity
holds inside longer calls. It characterises separability on a
complete array of mean profiles.

A rival stretches one shorter profile onto a longer grid. The
[exact overlap](../../experiments/coda-interiors/proof.md) is surprising.
There is a family of non-flat shapes where **both** forecasts
are right at every interior position. It includes a harmonic sum
counted from either end. Scoring the outer bends as well can
separate the two exact descriptions.

## What happened on previously studied recordings?

Train on strictly earlier years in each archive. The first test
also excludes the target length from training. The second uses
only the target's first three intervals and predicts the fourth
if observed. Its rule averages the earlier length-specific
corrections without using the target's completed length. Lower
squared error is better. The two tasks have different targets.

| Archive | Known length, calls | Two ends vs zero bend | Unknown length, scored | Carry change + correction vs repeat last |
| --- | ---: | ---: | ---: | ---: |
| [Pacific S02](../../SOURCES.md#s02-pacific-codas) | 7,301 | .17108 vs .16617 | 13,900 | .24146 vs .17652 |
| [Mediterranean S782M](../../SOURCES.md#s782m-mediterranean-dialects) | 576 | .17610 vs .09537 | 1,091 | .74884 vs .20569 |
| [Dominica S01](../../SOURCES.md#s01-dominica-dialogues) | 1,138 | .18547 vs .13984 | 6,009 | .10822 vs .02076 |

The two-end forecast also lost to stretching in each archive.
Neither test survived the required comparison against every rival.
Dropping any single year and refitting leaves both failures in
place. The exact overlap cannot explain the first result. On these
data the two forecasts differ at every scored position.

**Could a better correction fix the second failure?** In an
[exploratory follow-up](../../experiments/coda-interiors/oracle.md),
a perfect correction shared by a whole year and chosen after seeing
every answer still lost in the Pacific and Dominica. A separate
correction per date could beat repetition in the Pacific, as it
could in the Mediterranean. In Dominica it still lost .06152 to
.02076. There, even different slopes on each date cannot rescue
the rule if all carry forward at least .348 of the preceding change
in log gap. Corrections based on the individual call are outside
that bound.

## An open test

Can short calls distinguish a stretched rhythm from overlapping
contributions of the two ends? Obtain independent years with
separately verified calls of three and four gaps. Predict both
outer bends at four gaps by stretching the three-gap profile.
Any nonzero harmonic contribution in the exact overlap predicts
some discrepancy there even when the longer interiors agree. Before
seeing the new data, fix precision limits, balance dates and decide
how large a discrepancy would matter compared with uncertainty in
click marking. Also require the interior identity itself to fit
on those new records. The edge check alone cannot establish
separability. Different mixtures of call types, missing clicks and
catalogue boundaries can all mimic a change in mean shape.

The result concerns timing in listed records. It makes no claim
about a speaker, listener, intention or translation.
