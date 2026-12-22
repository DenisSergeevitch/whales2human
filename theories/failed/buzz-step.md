# T-522 · Would the next feeding minute end deeper?

**Retire this forecast.** Across four Norwegian tag pairs, replacing A's
ordinary depth with its most recent feeding depth raised average squared
probability error from .194595 to .197047. It helped on just one pair.
This tests movement between successive feeding minutes, extending
[T01](../current/dive-intention.md) beyond [first feeding depth](https://github.com/DenisSergeevitch/whales2human/pull/326).
It differs from [staying near a layer](https://github.com/DenisSergeevitch/whales2human/pull/481)
and [predicting starts or ascent](https://github.com/DenisSergeevitch/whales2human/pull/498).
The recordings overlap previous work. This is exploratory.

## Forecast and rival

A feeding buzz is a rapid series of clicks. The [Wensveen team and
3S crews, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
provide a flag for minutes containing a wearer buzz start. At the end
of such a minute on B, predict a deeper endpoint at B's next marked
minute within ten minutes of the same deep segment. Several buzzes
can share a minute. We cannot resolve the depth of an individual buzz.

B's own recent motion and the prey layer both whales may be tracking
could explain the direction. Start with B's one-minute, five-minute and
recent feeding-to-feeding changes. Add a pull toward A's mean depth
over five completed minutes. Replace that mean by depth at the start
of A's latest marked minute, or by depth two slots later wrapping in
the same five. All three comparisons use identical opportunities with
an A mark, isolating layer choice given recent feeding. The decoy can
also contain a buzz. It preserves local movement but changes recency.

[Plan 777b9804](../../experiments/buzz-step/plan.md) fixed the weights
and gates before scoring. No fitting or tuning. Both directions and
overnight records stay together. Lower Brier loss is better.

| 2019 group and dates | B segments | Deeper / scored | B alone | Mean depth | Buzz depth | Decoy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b Aug 29 | 35 | 153/330 | .243727 | .240700 | .241850 | .241462 |
| 244a/245a Sep 1–2 | 7 | 28/41 | .233513 | .245439 | .252766 | .250598 |
| 255b/c Sep 12 | 11 | 57/110 | .082256 | .072983 | .076413 | .074438 |
| 259a/b Sep 16 | 8 | 87/177 | .215878 | .219257 | .217159 | .218826 |
| Equal deployment weight | 61 | 325/658 | .193844 | .194595 | .197047 | .196331 |

All four cleared support. The planned .005 improvement over both
baselines failed. Leaving out each deployment gave gains over mean
depth from −.003969 to −.000827 (−.002887 without the largest).
Giving B segments equal weight within deployment still favored mean
depth .195689 over buzz depth .198078. Four groups are too few for
precise population estimates. The 658 transitions can share endpoints,
A marks and dive conditions.

Two checks favor the cue in part. When it shifted odds against B's last
minute of motion (285 pooled), loss improved from .213465 to .211928
but B alone scored .209799. At a .5 cutoff the cue missed 207 times
against 209 for mean depth, 208 for B alone and 214 for the decoy.
This pooled count ignores confidence and overweights 241. On 241a at
boundary 431, using 241b minute 359 raised the probability of going
deeper from .313 to .536. B rose 33.91 m by 432. On 241b at 1022,
241a minute 1088 moved .458 to .533 and B rose 18.43 m by 1024.

## Coverage and interpretation

Of 2,164 marked minutes on the eight tags, 328 lacked eligible B
history, 988 lacked aligned A history and 146 had no eligible A mark.
Require known flags and baseline samples at least 30 m deep throughout
each window. For 36 forecasts coverage or the segment ended before
the next endpoint, eight timed out and none tied. No silence inferred.
The depth cutoff approximates a dive and can split one trip. This
conditional test says nothing about whether another buzz will occur.

As in [T-179](repeated-buzz.md), omit duplicate deployments 248 and
250. Use field identities and the team's listening and spectrogram
assignments. The latest A window ends 60 to under 120 seconds before
forecasting. Minute clocks and that buffer separate the predictors
from follow-up but cannot verify clock drift, travel time, competing
clicks, echoes or direct arrival. B could already be reacting before
the forecast. No hearing or causal inference follows. A decisive new
test needs other pairs with synchronized audio, independently verified
arrival, depth at each buzz and prey measurements.

[Replay and all misses](../../experiments/README.md#feeding-minute-depth-direction).
A fresh download reproduced the output byte for byte. A second calculation
paired adjacent marks directly and checked all 658 targets and cue
probabilities on the same data. No thresholds changed.
