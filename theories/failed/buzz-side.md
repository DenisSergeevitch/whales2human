# Which whale will start a feeding buzz?

## Exploratory training sensitivity · 27 December 2026

**The third win depends on which training minutes we keep.**
With the same 556 single starts, omitting the first 132 eligible windows
on the 2005 pair kept three wins against shared context. Each of the
156 later blocks of 132 left only two wins when omitted. On 244a/245a
the gain of .001089 nats became a loss in every later deletion.
The blocks overlap. With full training, the repaired forecast is a fragile
candidate (+0.111 nats total on 245). Excluding affected dives retains
three wins across the same deletions on fewer cases.
[Training comparison and limits](../../experiments/buzz-side/training.md).

## Update · 26 December 2026

**Keep the conditional forecast as a candidate on the same four pairs.**
We predict which tag records a start given that exactly one does.
This result does not establish a gain in predicting whether a given
whale will start.

The [original minute table](../../SOURCES.md#s160w-norway-2019-paired-tags)
missed starts on two tags. [The chart audit](../../experiments/buzz-marks/README.md)
restored 257 minutes. We rebuilt the flags from the
[archived start times](../../SOURCES.md#s2648r-norwegian-sound-intervals)
and reran the original test. Of 1,121 windows, 556 now have a start
on one tag only, up from 510. The forecast improves on both baselines
on average. It beats shared context on three pairs, up from two.

**Only 241a/b and 259a/b beat both baselines.** On 244a/245a the
update beats shared context but loses to own history alone. On
255b/c it beats own history but loses to shared context. The
[original rule](../../experiments/buzz-side/plan.md#what-would-defeat-it)
counts pair wins against shared context and requires an average
gain against each baseline.

**Can a second change the decision?** It depends on which times move.
With a fixed offset of up to a second on each tag, all four pairs
keep the same outcome against each baseline. Moving just seven
individual starts in different directions on 241a/b costs the third
win over shared context. All seven lie outside the
restored minutes. [Replay, exact examples and limits](../../experiments/buzz-side/clock.md).

The same side probabilities can still be obtained by discounting each
whale's own last mark. We cannot establish that either whale heard the
other. The [next test](#what-would-settle-it) needs new close pairs
and an absolute forecast for a named recipient.

[Absolute forecasts on these same pairs](buzz-recipient.md) separated
the two rules. Updating shared context beat discounting the recipient's
own mark but lost to the recipient's history alone on three pairs.

## Original result · 22 December 2026

The rest of this page uses the flags as originally published.

**Retire this prediction.** We raised each whale's predicted odds of
starting a feeding buzz after a start on the other tag and lowered
them after a recorded zero. When just one tag had a start in the
forecast window, the update picked the right whale **407 times
out of 510**, up from **400**.
But it sometimes made a wrong guess much more confident. On the planned
probability score it lost to each whale's own history. Only two of
four pairs improved over a forecast using both whales' movements.

[T-1286 · #1286](https://github.com/DenisSergeevitch/whales2human/pull/1286)
· @storozhukkk with OpenAI Codex · exploratory
· [plan](../../experiments/buzz-side/plan.md)
· [decisions](../../experiments/buzz-side/decisions.md)
· [replay and exclusions](../../experiments/buzz-side/README.md)

## Two forecasts made at the same time

A feeding buzz is a rapid series of clicks associated with a [possible
prey capture attempt](../../SOURCES.md#s160w-norway-2019-paired-tags). [T-547](../current/buzz-within.md) and
[T-1230](../current/buzz-history.md) found small, uncertain gains
when using the other tag to predict a new buzz. Both whales might
simply be working a productive patch. Can we tell **which animal**
will have a start, separately from how many of them will?

We paired the nearest minute boundaries on two tags. We used five
completed minutes per animal, left the next minute on each tag hidden
apart from its initial depth, then forecast the following 60 seconds
on each. Both predictions were fixed 35–53.8 seconds before the earlier
target began. The two target minutes overlap but start 6.2–25 seconds
apart. They cannot tell us which whale clicked first. A positive flag
means at least one marked start. A zero allows ongoing clicks.

| Latest known start flags | Neither next | Left only | Right only | Both |
| --- | ---: | ---: | ---: | ---: |
| Neither | 234 | 50 | 81 | 21 |
| Left only | 63 | 99 | 31 | 47 |
| Right only | 66 | 34 | 123 | 50 |
| Both | 24 | 60 | 32 | 106 |

Left and right follow tag order below. Of **287** windows with a
single marked tag at both times, **222** kept the same tag and
**65** switched. Those are raw counts. A useful increase in the
other whale's odds could still leave the same whale more likely.

## What did the update add?

- **H** estimates each whale's chance from its own recent starts,
  depth, vertical movement and detected strokes.
- **C** adds the other whale's movement and earlier starts, depth
  difference and timing offset. Each C forecast withholds the other
  animal's latest flag X. Estimate the probability q of X from those
  same inputs.
- **F** adds log(1.5) × (X − q) to C's log odds. The less expected a
  start, the bigger the increase. **D** applies the same change to H.

Combine the two forecasts by multiplication, a working assumption
that can miss shared activity. For example, with start probabilities
p and r the chance assigned to left alone is p(1 − r). Divide by
p(1 − r) + r(1 − p) for the conditional chance of left given one
positive tag. Issue all four probabilities before seeing the total.
Score the negative log probability of the observed outcome. It splits
into loss for the number of positive tags plus, for singles, loss for
which one. Lower is better.

| 2019 tags | Windows | Left / right alone | H | C | F | D | C → F misses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 503 | 115 / 103 | .465802 | .446763 | .437370 | .457178 | 52 → 45 |
| 244a/245a | 181 | 37 / 39 | .413118 | .504036 | .532749 | .433618 | 22 → 20 |
| 255b/c | 259 | 56 / 85 | .214194 | .185995 | .193539 | .222472 | 10 → 12 |
| 259a/b | 178 | 35 / 40 | .644928 | .638098 | .608710 | .614640 | 26 → 26 |
| **Side loss per single** | **1,121** | **243 / 267** | **.434510** | **.443723** | **.443092** | **.431977** | **110 → 103** |
| Count loss per window | | | .824161 | .842190 | .834965 | .817888 | |
| Full loss per window | | | 1.015083 | 1.036036 | 1.028738 | 1.007964 | |

Counts pool windows. Losses average within each deployment then give
all four equal weight. Within each pair multiply side loss by the
fraction of singles before adding it to count loss. F needed to save
.002 nats per single over **both** H and C and beat C on three pairs.
It saved .000631 over C and cost .008582 against H. D scored better
on average but lost to H on two pairs. Dropping 259 reverses its gain.

**What if just one whale supplied the cue?** In 223 of 510 singles
the latest flags were equal. Only differences in q could shift the
side prediction. On the other 287, a post hoc split gave H .403511,
C .413486, F .407360 and D .396466. Without 259 both updates
lost to their respective baselines.

**How fewer mistakes can cost more.** At a 50% cutoff F corrected 14
of C's misses and introduced seven. On 244a/245a rows 32884/33517,
only 245a was marked in both the cue and target. C gave that tag
11.6% conditional probability. F cut it to 6.9%. Both missed, but F
paid more. On 255b/255c rows 42167/43175 the same pattern took the
correct tag from 50.4% to 41.8%, turning a hit into a miss.

## Could the gain over C be specific to the other whale?

**An exact alternative, checked after scoring.** A pair of C forecasts
already uses both recent flags, each on its own side. In each update,
replace the other tag's X by **one minus the recipient's own flag**,
holding q fixed. This removes the other tag's latest flag from that
recipient's calculation. Both logits shift by the same amount,
log(1.5) × (1 − X_left − X_right). The conditional left log odds are
the difference of the logits, so **all 1,121 side probabilities stay
the same**. The identity holds for D too. The count and full forecasts
can change. Both histories still enter q. The side score alone cannot
separate using the partner's latest start from discounting one's own.

- **Strength.** The side-loss derivative at zero adjustment was
  positive on 244a/245a (+.06035) and 255b/c (+.01418). Logistic loss
  is convex, so no positive weight can improve either pair over C.
  Even choosing one common weight with the answers in hand gave a
  minimum of .442204 at .229422, still worse than H.
- **Timing.** Only 8 of 999 rotations of the paired adjustments
  within consecutive runs tied or beat F. These rotations also break
  links to the animals' own recent activity. Moving the right tag by
  −15, 0 or +15 seconds per deployment erased the advantage over C
  in 42 of 81 combinations. Savings ranged from −.006523 to +.001503.
  At +15 seconds three pairs changed every match. These stress tests
  change which bins align and carry no measured clock probabilities.
- **Before the cue.** The opposite tag was marked in 64/290 comparable
  singles before and 65/287 after. This apparent symmetry is mostly
  mechanical. The same transition can enter the earlier comparison
  two minutes later. The shared 263 transitions account for 64 switches
  on each side. The remaining counts are 0/27 and 1/24. The hidden
  minutes gave 50/284, but staggered bins can overlap the partner's
  cue or target. None of these counts establishes response onset.
- **Dependence.** Omitting each deployment in table order gave
  C minus F of −.002290, +.010412, +.003356 and −.008955. The middle
  95% of 256 ordered resamples of four pairs ran from −.019187 to
  +.020155. This describes sensitivity to four groups. Neighboring
  windows share histories.

## What would settle it?

We fitted on [Isojunno and the 2005 and 3S teams' records](../../SOURCES.md#s148m-norwegian-minute-records)
and evaluated on [Wensveen et al. and 3S-2019-OPS](../../SOURCES.md#s160w-norway-2019-paired-tags).
All seven deployments were previously studied. Only [241 has strong
field evidence of sustained proximity](norway-pair-separation.md).
The summaries cannot show that one whale heard the other.

On new close pairs, verify direct arrivals, measure prey and observe
both animals before the cue. Forecast one designated recipient's
absolute start probability against its own recent behavior, with
a matched earlier window and no overlapping control. That comparison
can distinguish the two updates that give identical side predictions.
