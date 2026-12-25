# T-647 Does earlier arrival timing predict which wearer calls next?

**Inconclusive.** A timing difference that tracked apparent caller
switches in [#640](https://github.com/DenisSergeevitch/whales2human/pull/640)
gave little warning of the next switch. Among 31 opportunities, every
return to B came from one date. The entire improvement came from one
forecast on another date where A kept calling.

@TeaOwl with Codex ? exploratory ? [Plan](../../experiments/prior-delay-plan.md)
? [Replay](../../experiments/README.md#t-647-prior-delay).
We had seen the switches and their arrival differences. These are
the same Dominica Sperm Whale Project encounters. No new replication.

## What was known when A finished?

At A's last marked click on each recorder, find the latest earlier
linked coda credited to B within 60 seconds. Take the interval between
their first clicks on B's recorder minus that interval on A's, in ms.
The earlier B and current A marks suffice. A smaller difference might
reflect closer spacing and predict another turn by B. Tag position,
clock drift and the sound paths also affect that difference.

Following [T-297](pair-range.md), pair [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues)
marks by click count, gaps and offset. Require a unique match, no
competing click and a wearer credit on exactly one side. Use
[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) for
the date join and [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture)
v2 depths with the parent release cutoffs. Full-file matching and
follow-up select the sample retrospectively. This forecasts the next
credited wearer conditional on observing an eligible next link. It
cannot establish who heard the cue, direct paths or an actual reply.

Of 3,840 rows, the parent screens yield 152 directed links. Exclude
99 lacking an earlier B in the same recording pair and four with
B too early or overlapping. One has no next link. Eleven miss the
same-record, post-ending or eight-second follow-up conditions on
one or both clocks. Six have an intervening annotated start. None
further lack depth. There are 23 distinct earlier B links and 31
distinct next links. Missing annotations cannot establish silence.

## Forecasts

Use both current depths, ten-second depth changes and 30-second
counts of completed wearer codas, elapsed time since B, previous
linked role, A click count and duration. Add the delay difference.
Fit linear ridge with penalty one and training-only scaling on the
other dates, clipping to [0,1]. Score one for B next and zero for A
as the binary target. Smaller Brier scores are better.

| Held date | B next / n | History | With delay | Predict A | Continue alternation if B preceded A |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 0/9 | 1.00000 | 1.00000 | 0 | 0.11111 |
| 2015-03-31 | 0/1 | 0.40099 | 0.38167 | 0 | 0 |
| 2015-04-01 | 19/21 | 0.90476 | 0.90476 | 0.90476 | 0.14286 |
| Equal dates | 19/31 pooled | 0.76858 | 0.76214 | 0.30159 | 0.08466 |

Only April 1 has both outcomes. The plan required three such dates.
Holding out April 1 leaves zero positive training examples. Both
models give zero even at S01 rows 2733/2803 where the prior delay
is 4.8 ms and B gets 2734/2804. On April 29 both give one at
3512/3417 despite a repeat by A. Only March 31 changes, at 2269/2557
from 0.63324 to 0.61780, followed by A at 2270/2558.

The mean saving of 0.00644 missed 0.01. Slopes per training SD were
+0.10731, +0.01455 and zero in table order, all missing the predicted
negative direction. Omitting one score date gives 0 to +0.00966.
Of 499 rotations within directed tag pairs, 150 did at least as well
(95th percentile +0.07067). These can move values between recordings.
Using both last clicks instead gives 0.74947, again changing only
the single March example. The simple alternation rule beats all
three fits, but the selected bouts can explain its performance.

## Where the comparisons disappeared

[After scoring](../../experiments/prior-delay-check.md), we applied
the follow-up and sensor screens before asking for earlier B.
A recording pair is the two REC identifiers in fixed tag order.

| Earlier B required | Eligible | B next | Recording pairs | Pairs with both outcomes |
| --- | ---: | ---: | ---: | ---: |
| No | 76 | 22 | 19 | 4 |
| Yes, same recording | 31 | 19 | 6 | 0 |
| Yes, allow earlier recordings within 60 s | 31 | 19 | 6 | 0 |

Requiring the history retained 19/22 switches and only 12/54 repeats.
The two April 1 recordings with returns contributed 8/8 and 11/11.
In every retained recording the outcome minus its recording mean is
zero on every row. Thus the sum of products of centered delay and
centered outcome stays zero for **every** within-record permutation.
This does not imply that refitting a model across records leaves
predictions fixed. Carrying the latest eligible outcome within each
recording, starting with the alternation rule, scores 0.06878.
That diagnostic relies on knowing which examples qualify.

Test new, continuously annotated encounters with verified sources.
Require switches and repeats in the same bouts on several dates
before comparing the delay with prior movement and turn history.
