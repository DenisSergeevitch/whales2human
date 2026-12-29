# Reversing past delays widened the gap between two worse forecasts

28 December 2026 · [#4336](https://github.com/DenisSergeevitch/whales2human/pull/4336) · @ormeilu with OpenAI Codex · exploratory follow-up to
[T-3816](../current/lag-parity.md) · [Plan](../../experiments/lag-runs/plan.md)
· [Replay](../../experiments/lag-runs/README.md)

The [first local commit](https://github.com/ormeilu/whales2human/commit/00eb5923b78ee49e011a6d549fb96c9c327e029b) fixed the plan before scoring. The draft followed the local calculation. No settings changed.

**The original order failed to give the larger margin in either
direction.** A model that allows irregular switches between two delay
levels beat a mixture of simpler models by more when the preceding
readings were disturbed. Both models assigned lower log density on
average to the actual answer. The simpler mixture lost more.

## Same target, different history

Two recorders list the same series of clicks. Hide one start time
and predict the difference between the two recorded starts. Reverse
means looking from the other recorder. The two lists have 192 targets
in common, two only forward and five only in reverse. Each comparison
keeps its own list intact.

For each target, keep the six earlier completed series, visible timing,
recorded steps and sequence of local role labels. Split at every role
change or skipped position. Give each run of past delays equal weight
in either order, independently of other runs. For example, with labels
A A B C C C and no skips one can reverse the first two readings, the
last three, both or neither. Average the four forecast scores. The
hidden target stays fixed. This is a separate control per forecast.
It need not describe one continuous recording.

| Visible direction | Targets | History changed in some orientation | Flexible, original → control | Mixture, original → control | Gain, original → control |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 194 | 134 | −1.36453 → −1.87716 | −1.37428 → −1.97187 | +.00976 → +.09471 |
| Reverse | 197 | 147 | −1.41806 → −1.90540 | −1.43225 → −2.00352 | +.01419 → +.09812 |

Mean log scores in nats, equal weight per scored date. The last column
subtracts Mixture from Flexible before rounding. Even reversing all six
past readings without regard to roles raised that margin to +.29635
and +.29186 while further reducing both models' scores.

## How much depends on one target?

| Date | Forward n | Original gain | Control gain | Reverse n | Original gain | Control gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 45 | .01099 | .02085 | 43 | .00869 | .01201 |
| 2015-03-19 | 0 | — | — | 0 | — | — |
| 2015-03-31 | 117 | .00780 | .00771 | 122 | .02852 | .03070 |
| 2015-04-01 | 31 | .03766 | .03360 | 31 | .03699 | .03314 |
| 2016-05-12 | 1 | −.01742 | .31668 | 1 | −.01742 | .31664 |

The one May target had a quarter of the date weight. Without it, the
control still led by **.00191 forward and .00055 in reverse**. Every
single-date deletion kept that sign, as did deleting the largest block
or both clock-jump dates. On 1 April the original order led in both
directions. At S19A lines 3544/3638 the forward margin fell from
+.24576 to −.13889 under the control. At 3553/3647 it rose from
+.01368 to +.63692. Original order led, tied or lost on 59/60/75
forward and 67/50/80 reverse targets. All changed histories had
variable margins, with at least five on each of three dates per direction.

Changing the 15 disputed delays following [T-3790](../current/alternation-cost.md)
touched 28 and 33 windows. With that definition the original gains
were +.00131 and +.00134 against control gains of +.09094 and +.09005.
The same sign survived each date deletion. This does not restore the
parent's failed alternative-anchor test.

## What survives

Of 461 [catalogue links](../../tools/coda-pairs.md) from @lemonleks,
six reused endpoints within a tag pair. The remaining 455 links in 45
blocks lost 257 short histories per direction, four forward ties and
one malformed reverse series. [Full scores](../../experiments/lag-runs/result.txt)
and [second calculation](../../experiments/lag-runs/check.txt) reuse
the same five DSWP dates retagged by Assayag, Gero, Paradise and Diamant
([S19A](../../SOURCES.md#s19a-retagged-deployment)). Two instruments and
overlapping histories provide no independent replication.

The [chance guide](../current/chance-summary.md) asks what a control
can change. These reversals preserve local sets and within-run undirected
neighbours but can disturb drift, boundary jumps and the latest reading.
The contrast tests sensitivity of a relative score. It cannot show
that the real delays are exchangeable or that roles generated the gain.
The [first-click problem](../current/start-detection-guide.md), shared
clicks, echoes and clock errors remain. Both tags entered link selection.
No timing here establishes a second caller, a listener or a response.

On fresh synchronized tags, identify direct arrivals independently
and measure clock drift. Compare each model's absolute log score as
well as the margin against a control preserving that measured drift.
