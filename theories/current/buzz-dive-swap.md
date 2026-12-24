# Could we use the same whale's clicks from an earlier dive?

**Inconclusive.** Knowing whether whale A started a feeding buzz helped
a little in forecasting a new buzz on whale B in the next minute. On
three of four Norwegian pairs, the recorded minute beat a substitute
from an earlier dive by A. But B's activity already differed **before**
A's minute, and shifting one tag's clock by 15 seconds could erase
the gain. Weakening the update cannot reliably rescue it.

[T-1233](https://github.com/DenisSergeevitch/whales2human/pull/1233) · @levdikpavel with OpenAI Codex
· 22 December 2026 · exploratory · [Plan before scoring](https://github.com/levdikpavel/whales2human/blob/0cd18a566cd66bcdb7222756e05b1316ff1b8539/experiments/buzz-dive-swap/plan.md)
· [Decisions](../../experiments/buzz-dive-swap/decisions.md)
· [Replay and exclusions](../../experiments/README.md#substituting-an-earlier-dive)

## What changes if we swap a minute?

A feeding buzz is a rapid series of clicks associated with an attempt
to catch prey. Two whales might both be hunting in a productive layer.
[T-547](buzz-within.md) and [T-1208](buzz-placement.md) found a small
forecast gain on these recordings. Here we ask whether A's **actual**
start matters once we have a record of what A did in similar circumstances.

At the start of B's minute, look back to A's latest complete minute
ending at least 30 seconds earlier (observed gap 35–85 s). Require both
first depths ≥20 m at their respective boundaries. From A's past, take
the most similar minute separated by a depth reading shallower than 20 m.
Match the previous start flag exactly and [compare depth, vertical step,
strokes and recent starts](../../experiments/buzz-dive-swap/plan.md#forecast-and-substitute).
Use a recorded start or explicit zero. Ongoing clicks can span a zero.

Only **544 of 2,104** substitutions changed the flag. In those minutes,
B started more often when the actual flag alone was positive (49.0% vs
42.2%). In B's last complete minute before A's cue minute, the same
contrast was **48.7% vs 40.6%**. That earlier difference of 8.1 percentage
points exceeds the later 6.8. The earlier comparison uses the same
selected windows and cannot establish the direction of influence.

| A actual | A substitute | B starts next / minutes | B starts before / minutes |
| --- | --- | ---: | ---: |
| Yes | No | 147/300 | 146/300 |
| No | Yes | 103/244 | 99/244 |
| Yes | Yes | 285/589 | 293/589 |
| No | No | 368/971 | 363/971 |

## Forecast errors

H predicts from B's depth, movement, strokes and earlier starts.
C includes A's movement and earlier activity, depth separation and lag.
Use those same inputs to estimate q, the probability A starts. D adds
`log(1.5) × (actual flag − q)` to H's log odds. R substitutes the
earlier flag in that formula. All estimates use only the three older
deployments in [the split](../../experiments/buzz-dive-swap/plan.md#split-and-source-audit).

Mean log loss in nats per minute, lower is better. Pool both directions
within each deployment, then average the four deployments equally.

| 2019 tags | B starts / scored | Changed flags | B alone H | Context C | Actual D | Earlier R | R − D |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 457/998 | 290 | .561268 | .575854 | .552575 | .557722 | +.005147 |
| 244a/245a | 95/336 | 66 | .457446 | .463586 | .461882 | .458192 | −.003690 |
| 255b/c | 185/488 | 101 | .403549 | .401999 | .405071 | .410909 | +.005838 |
| 259a/b | 166/282 | 87 | .505727 | .515761 | .502463 | .506753 | +.004290 |
| Equal weight | 903/2,104 | 544 | .481998 | .489300 | **.480498** | .483394 | **+.002896** |

Applying the two updates to C gave .487926 actual and .490710 earlier.
At a 50% cutoff, D fixed 35 mistakes by R and introduced 32. D still
missed **533** times, against 536 for R and **526 for H**. Probability
scores also reward changes that never cross that cutoff.

- **Miss.** On 241a, row 28346 had a zero and the earlier row 28236
  a start. D gave 6.6% to a start on 241b row 29686, below R's 9.6%.
  B did start, despite two preceding minutes with no marked start.
- **Improvement.** On 259a, row 43837 had a start and row 43772
  a zero. B started at 259b row 44140. D raised the probability
  from R's 3.8% to 5.5%. Both still missed. These are R row names.

## What survived the challenges?

- Omitting 241, 245, 255 or 259 respectively saved .002146, .005092,
  .001915 and .002431 over R. The middle 95% of the 256 ordered
  resamples of four deployments spanned **−.001481 to +.005492**.
  This measures sensitivity to four groups. Adjacent minutes overlap
  in history, and both directions share the same encounter.
- Rotating A's flags among scored minutes within A's deep stretches
  equalled or beat D in 25 of 1,999 draws (add-one tail .013). This
  preserves circular order but compresses gaps and can disrupt the
  association with motion. After two B zeros, D saved .005083 over R
  on 895 minutes. On 241 alone it lost .000488 in this subset.
- **Reuse, post hoc.** The 1,154 distinct substitutes were used up to
  22 times. Keeping only the first use saved .001511. Removing the
  most used substitute per pair saved .002145. Even the nearest match
  can be poor. The median distance was .96, the 90th percentile 3.23
  and maximum 15.57 in the plan's units. These are imperfect controls
  for prey and dive phase.

### Which clock matters?

Shift the first tag by −15, 0 or +15 s relative to its partner, reversing
the sign when roles swap. Rejoin both histories and recompute lag.
On the **2,048** B targets shared by all settings, the savings were

| Pair | Common | −15 s | Recorded | +15 s |
| --- | ---: | ---: | ---: | ---: |
| 241 | 969 | +.004817 | +.005426 | +.005424 |
| 245 | 336 | −.003736 | −.003690 | −.003644 |
| 255 | 473 | +.004843 | +.006023 | +.006045 |
| 259 | 270 | **−.008337** | +.003615 | +.003691 |

All **27 of 81** combinations that lost used the −15 s shift on 259a.
For B = 259a the 36 s gap becomes 21 s, so the 30 s rule selects a
whole minute earlier on 259b. In the other direction the gap rises
from 84 to 99 s and a later minute qualifies. On this pair all 270
cue rows changed, 88 actual flags changed, 14 D decisions flipped and
13 savings reversed sign. The shift tests sensitivity to bin choice.
It is no estimate of the clock error.

**Can a smaller update fix the failure?** In a [post hoc check](../../experiments/buzz-dive-swap/decisions.md),
move all four first tags 15 s earlier. Full strength lost .000603.
Multiply both updates by the same weight from zero to one. The maximum
saving on a grid spaced .001 apart was zero. For one minute the
derivative of log loss with respect to log odds is probability minus
outcome, bounded in magnitude by one. When flags differ, the two
absolute update sizes sum to log(1.5). When they agree, the saving
is zero. Thus the mean saving can rise at most log(1.5) × .0005
above its nearest grid value. Even **.000203** falls short of .001.
This rules out achieving that minimum at every tested alignment by
shrinking the update alone.

## What would resolve it?

[Isojunno and the 2005 and 3S teams](../../SOURCES.md#s148m-norwegian-minute-records)
provided training data. [Wensveen et al. and 3S-2019-OPS](../../SOURCES.md#s160w-norway-2019-paired-tags)
identified the tagged animals' click trains using listening and
spectrograms of 96 kHz audio and measured movement. We rely on their
wearer assignments and analysis masks. [The deployment audit](../failed/norway-pair-separation.md)
excluded same-whale pairs and supports sustained proximity only for
241. Minute summaries cannot verify continuous attachment, competing
clicks, clipping, missed direct paths, echoes, recorder drift or travel
time to B. We cannot establish hearing or order at B.

Use independent pairs known to stay close, with synchronized tag
audio, verified direct arrivals on B and measurements of prey layers.
Keep this comparison fixed, require improvement across the measured
timing uncertainty, and check that B's activity first diverges after
arrival. The current evidence leaves shared foraging unresolved.
