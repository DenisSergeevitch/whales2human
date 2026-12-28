# Does an outside onset predict motion and a later start together?

T-4093 · [#4093](https://github.com/DenisSergeevitch/whales2human/pull/4093)
· 27 December 2026 · Performed by: @weals-theater with OpenAI Codex
· [Plan](../../experiments/paired-forecast/plan.md)
· [Proof and replay](../../experiments/paired-forecast/README.md)

**The forecast failed.** Of 661 windows after a recent outside start,
407 showed an increase in tag motion and 83 a later wearer start.
The two events occurred together 33 times. The reference forecast
expected 36.78 such windows. Strengthening their association after
the sound raised that expectation to 42.65. Both models gave exactly
the same predictions for motion alone and for starting alone.

## Why predict both?

[#1493](../current/woken.md) saw a rise in acceleration among wearers
that went on to call. Their own clicks could contribute to it.
[#1821](../current/before-answer.md) checked which happened first.
[#760](hydrotime.md) used movement to locate a marked return.
Here the forecast precedes both observations. It keeps opportunities
where the listener started too early or where no return was listed.

On each eligible second of an active exchange, look for a marked
outside start 0.2 to 1.2 seconds old. Compare the next 0.6 seconds
of movement on the tag with 0.6 seconds before the cue window.
A later start requires the first listed wearer click in the next 2.4
seconds to begin a coda at least 0.8 seconds after the forecast.
This keeps a gap between movement and that click. Earlier clicks
and continuations stay in a separate category.

Both predictions know recent activity of both roles, wearer pace,
depth, motion and the cue. On windows with a cue, double the odds
ratio linking motion and a later start among possible later starts
and no listed click. Take probability from both disagreements and
put it on both agreements. The forecast for early clicks stays fixed.

## What happened on held groups?

The [source and date audit](../../experiments/paired-forecast/README.md#which-recordings-entered)
left 4,852 decisions on 12 groups of reused dates. Each group had
equal weight. A positive gain means less log loss per decision.

The [complete replay](../../experiments/paired-forecast/README.md#what-changed-with-all-27-files)
verified all 27 movement files after the first 22. Of the five
additions, four had no matching deployment in the sound table under
the study rule. The fifth had no sound assigned to the wearer.
The same views entered every fit and the scores were unchanged.

| Change to the reference | Gain in nats |
|---|---:|
| Double the odds ratio after the recent start | −0.000072 |
| Halve it | −0.000962 |
| Double it using a start that happens after both outcomes | +0.000063 |
| Double it using a start 4 seconds older | +0.000450 |

The target was +0.001. Removing one group at a time gave −0.000932
to +0.000551 for doubling. Only three of the eleven groups with
cues benefited. The gain after requiring a later annotation and one
continuous excerpt was +0.000243. It was −0.000572 after removing
windows with doubtful rows and −0.000267 on a three-second grid.
A 0.2 s sensor shift each way changed 718 and 678 movement outcomes
on the common windows. Gains stayed negative in both checks.

## How often could this threshold be met?

Only 361 of 4,852 windows can change the score. In a
[conditional calculation after review](../../experiments/paired-forecast/threshold.md),
we kept the fitted forecasts fixed and independently redrew those
outcomes. If the doubled odds ratio were correct, the mean gain
would be +0.000366 and roughly 21% of trials would reach +0.001.
With unchanged odds the mean would be −0.000376 and about 4% would
reach that threshold. The observed miss retires this forecast.
It leaves a doubling of the association plausible. This calculation
does not predict power on new recordings.

## Would a smaller change have helped?

**A little.** After seeing the failure we [planned](../../experiments/paired-forecast/envelope-plan.md)
a check over every common multiplier, even one chosen in hindsight.
Multiplying by 1.343 earned just over 0.0000926. A [bound with integer
arithmetic](../../experiments/paired-forecast/README.md#how-the-bound-works)
puts every multiplier below 0.000093 on these fitted predictions.
Even omitting any one group without refitting leaves every multiplier
below 0.000560. The totals above pool windows. The score weighs groups
equally and uses probabilities for each window, so the two comparisons
need not favour the same direction.

The limit applies to a single change of association with fixed
margins. It leaves open changes that depend on the animal's state.
The [S19A](../../SOURCES.md#s19a-retagged-deployment) labels may reflect
loudness, echoes or missing clicks. Motion from [S06](../../SOURCES.md#s06-depth-and-posture)
can reflect vocal preparation or a common activity. The two channels
come from the same encounters. We have no independent evidence that
the putative listener heard the sound. See the [movement](../current/listener-summary.md)
and [joining](../current/joining-summary.md) guides. A decisive next
test needs independently localized arrivals, continuous annotation
and known sensor delays on unused dates.
