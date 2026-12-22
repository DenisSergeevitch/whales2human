# Can one whale's feeding clicks tell us when another will start buzzing?

**Inconclusive.** With the reported tag times, an earlier feeding buzz
helped locate another whale's buzzes within a dive on three of four
Norwegian pairs. The improvement was small. Moving the first whale's
clock 15 seconds later made the forecast worse than the second whale's
own history. We do not know that the clocks were off by 15 seconds.

[T-1208](https://github.com/DenisSergeevitch/whales2human/pull/1208)
· @SeiOkami with OpenAI Codex · 22 December 2026 · exploratory
· [Frozen plan](../../experiments/buzz-placement/plan.md)
· [Decisions](../../experiments/buzz-placement/decisions.md)
· [Replay](../../experiments/README.md#placing-buzzes-within-a-dive)

## What did the forecast get right?

A feeding buzz is a rapid series of clicks associated with an attempt
to catch prey. On these same recordings, [T-547](buzz-within.md) found
a small improvement after trying a second way of using whale A's buzz
to forecast a start by whale B. Two whales could spend the same dive
hunting in a productive layer. Does A help predict **which minutes**
B will start buzzing, even holding the number of such minutes fixed?

At the start of a minute, predict whether B will start at least one
buzz in the next 60 seconds. **H** uses B's depth, movement, strokes
and earlier buzz starts. **D** takes H and raises or lowers the odds
according to how unexpected A's latest start or zero was, given both
whales' histories. A's minute ended 35–85 seconds before the decision.
A zero means no marked start and can include ongoing clicks.

We reproduced the post hoc forecast in [#547](https://github.com/DenisSergeevitch/whales2human/pull/547).
Its original planned model with both whales' histories still lost to
H. [#1180](https://github.com/DenisSergeevitch/whales2human/pull/1180)
varied the order of **A's** past marks. Here we split the forecast
error according to **B's** later activity.

| Mean loss in nats per minute ↓ | B history H | Updated D | Saving |
| --- | ---: | ---: | ---: |
| Ordinary next-minute forecast | .474051 | .472404 | +.001646 |
| Number of positive minutes in each stretch | .093848 | .093542 | +.000306 |
| Which minutes were positive, given that number | .380203 | .378862 | **+.001341** |

About **81% of the small overall saving** came from placing the starts.
Totals use unrounded scores. A yes/no decision at 50% tells a different
story. D fixed 32 errors and introduced 40, giving 705 misses against
697 for H. Probabilities can improve without crossing the cutoff.

For example, B started in the first of two consecutive minutes on 245a
(rows 33623–24). H gave them 50.3% and 45.4%. A start in the second
of the corresponding minutes on 244a (32988–89) led D to give them
49.3% and 53.5%, getting both decisions wrong. On 241b (29200–01),
B started only in the second minute. With the marks on 241a (27860–61),
D put the two in the right order, 33.7% then 41.3%, while H gave
39.5% then 35.4%. Both still missed the start.

## Which pairs supported timing?

Each stretch is an uninterrupted set of scored minutes at least 20 m
deep on one B tag. It can be part of a dive. Only stretches with both
outcomes can change the placement score. Divide by all scored minutes
in the pair, then average the four pairs equally.

| 2019 tags | B positive / scored | Mixed / all stretches | H placement | D placement | H − D without this pair |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 535/1,291 | 39/44 | .431938 | .430015 | +.001146 |
| 244a/245a | 121/471 | 14/16 | .348538 | .351050 | +.002625 |
| 255b/c | 314/727 | 15/17 | .300701 | .299507 | +.001390 |
| 259a/b | 204/385 | 8/8 | .439635 | .434877 | +.000201 |
| Total | 1,174/2,874 | 76/85 | | | |

On the largest pair, 241, the 47-minute stretch starting at 241b row
29601 alone cost .804 nats in placement, despite the pair's net gain.
The central 95% of the 256 ordered resamples of four pairs ranged
from −.001403 to +.003867 nats per minute saved. This describes
sensitivity to these encounters. Both directions and overlapping
histories share observations.

**How the split works.** First freeze every issued probability. If B
started in two of five minutes, compare the observed pair of minutes
with all ten possible pairs, each weighted by the product of its two
forecast odds. Placement loss is the negative log of the observed
pair's share of that weight. The same calculation works for any total.
A common multiplier on all odds in a stretch cancels. The remaining
ordinary loss measures error for that total under the fixed probabilities.
This is a retrospective breakdown. Later forecasts use earlier outcomes,
so we cannot treat alternative placements as simulated whale histories
or use B's eventual total to make a live forecast.

## Attempts to disprove it

- **Activity was already elevated.** B started in 468/956 minutes
  after an A start and 706/1,918 after a zero. In B's last complete
  minute *before* A's cue minute the counts were 471/956 and 688/1,918.
  Splitting stretches whenever B's previous start flag changed still
  saved .001106. Scoring only minutes after two B zeros saved .001714
  over 1,284 minutes, but lost .001330 without 259.
- **Movement and timing.** Adding the same cue to the two-whale
  context forecast lowered placement loss from .378418 to .376899.
  Reversing A's flags inside each stretch while keeping their expected
  probabilities fixed gave .383586 against D's .378862. Reversal
  preserves runs of starts but can break their link with A's motion.
- **Clock sensitivity defeated the planned test.** Shifting A by −15 s
  gave +.001700 saving. At +15 s it was **−.000615**. Pair 259 went
  from +.004758 to −.002052. For B = 259a, a 36 s lead becomes 21 s,
  short of the 30 s guard, so A moves one whole minute back. At B row
  43838 this replaces 259b row 44137 with 44136, raising D from 73.7%
  to 80.5% despite no B start. This is also a clock-sensitive example
  in [#1180](https://github.com/DenisSergeevitch/whales2human/pull/1180).
- **One clock per device, post hoc.** Keeping the same 2,871 B targets
  left the reversal (+.001341 to −.000603). Moving whichever tag plays
  A later is a stress test. For a fixed relative offset the sign must
  flip when roles swap. Trying −15, 0 and +15 s independently per pair
  erased the gain in 9/81 combinations, exactly those shifting both
  241a and 259a 15 s earlier than their partners. Savings ranged from
  −.000225 to +.001360. These settings have no assigned probabilities.
- **Local feeding phase, post hoc.** Holding B's total fixed in
  five-minute blocks gave +.000860 to +.002310 across five boundary
  choices. Only 1,672–1,711 minutes fell in mixed blocks. One boundary
  choice lost without 259. Local prey conditions are still a rival.

## What would settle it?

[Isojunno and the 2005 and 3S teams](../../SOURCES.md#s148m-norwegian-minute-records)
supplied the training records. [Wensveen et al. and 3S-2019-OPS](../../SOURCES.md#s160w-norway-2019-paired-tags)
supplied the four evaluation pairs. We used field assignments and
team annotations. [Only 241 has strong field support for sustained
proximity](../failed/norway-pair-separation.md). The minute tables
cannot verify that B received A's clicks, distinguish echoes or time a
response relative to the direct arrival. These reused encounters give
no independent confirmation, evidence of intent or translation.

On new nearby pairs, measure clock drift and direct arrivals on B's
tag, verify source assignments and track prey layers. Freeze the
same next-minute comparison. Require a gain over B's own history
throughout the measured alignment uncertainty, including before B
has begun a feeding bout.
