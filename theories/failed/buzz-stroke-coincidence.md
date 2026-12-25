# Does one whale's feeding buzz predict when another buzzes and adds tail strokes?

**Retire this forecast.** When a marked feeding buzz on A replaced
a zero from a similar earlier dive, B started a buzz and made at
least two more strokes in **15 of 110** minutes. With the opposite
change, B did both in **8 of 98**. The first rate looks promising.
Yet using A's clicks to predict how the two actions would coincide
raised error on three of four pairs. B's own history did best on all four.

[T-1263](https://github.com/DenisSergeevitch/whales2human/pull/1263) · @levdikpavel with OpenAI Codex
· 22 December 2026 · exploratory · [Frozen plan](https://github.com/levdikpavel/whales2human/blob/c0bc809b9bdc70b81f1b6527e12ee0f94032e402/experiments/buzz-stroke-coincidence/plan.md)
· [Decisions](../../experiments/buzz-stroke-coincidence/decisions.md)
· [Inputs, exclusions and replay](../../experiments/README.md#feeding-clicks-and-extra-strokes)

## A close comparison from the same whale

A rapid feeding buzz marks a possible attempt to capture prey. Two
whales could both be hunting in a layer where pursuit takes more
strokes. Can A's latest clicks tell us when B will combine the two
actions, beyond each action's separate probability?

At the start of B's minute, forecast a marked buzz start and a rise of
at least two detected tail strokes over B's previous minute. No ordering
within the minute is known. A zero allows ongoing buzzing. A's latest
eligible minute ended 35–85 s before the forecast on the recorded clocks.
Compare its start flag with one from an earlier dive by the same A.
Both A and B started their respective minutes at least 20 m deep.

The [review of T-1233](https://github.com/DenisSergeevitch/whales2human/pull/1233#pullrequestreview-6458046475)
found that loose matches carried much of a gain for predicting B's
buzz alone. Here we fixed the maximum [match distance](../../experiments/buzz-dive-swap/plan.md#forecast-and-substitute)
at one before scoring. Match the preceding flag exactly and compare
depth, vertical step, strokes and earlier start counts. Require a
shallower reading between deep stretches. We used 789 substitute
minutes, at most five times each. These comparisons share history.

| Start on A | Earlier start | Neither | Rise alone | Buzz alone | Both | Minutes |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Yes | No | 43 | 16 | 36 | 15 | 110 |
| No | Yes | 47 | 13 | 30 | 8 | 98 |
| Yes | Yes | 101 | 38 | 104 | 21 | 264 |
| No | No | 298 | 72 | 192 | 50 | 612 |

Only the first two rows change the forecast. The difference in rates
for both events was 5.47 percentage points. Before A's cue minute,
the last complete B minute already showed 11/110 versus 6/98, a
3.88-point gap. This check uses the same selected windows.

## Where the prediction went wrong

H uses B's recent depth, travel, stroke counts, change in strokes and
buzz history. C adds A's movement and previous starts, depth separation
and lag. Both count the four outcomes in the 40 nearest training
minutes, adding one per outcome. As in [T-1197](buzz-slowdown.md), keep
each event's separate probability fixed. If only A's current minute
has a start, F moves a quarter of C's smallest probability from each
single event to each of **both** and **neither**. Reverse this change
when only the earlier minute has a start. Equal flags leave C unchanged.

Sum squared probability errors over four outcomes. Lower is better.
Average minutes within a deployment, then give each deployment equal weight.

| 2019 tags | Both / minutes | Flags differ | B alone H | Context C | With cue F | C − F |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 47/510 | 131 | .606820 | .634381 | .634892 | −.000512 |
| 244a/245a | 19/222 | 37 | .534528 | .548130 | .547881 | +.000249 |
| 255b/c | 20/268 | 24 | .438548 | .467289 | .467333 | −.000044 |
| 259a/b | 8/84 | 16 | .442173 | .483176 | .483248 | −.000072 |
| Equal weight | 94/1,084 | 208 | **.505518** | .533244 | .533339 | **−.000095** |

F helped 101 minutes, hurt 107 and tied 876. The opposite rule scored
.533559. Choosing the most probable outcome missed 445 times for H and
461 for both C and F. Two examples use source table row names.

- At 259b row 44055 there was no new start, unlike earlier row 43943.
  F cut the chance of both events from 15.9% to 13.1%. B did both
  at 259a row 43756. This was the largest increase in error.
- At 255c row 43118 there was a start, unlike row 43058. B did both
  at 255b row 42112. F raised that probability from 20.5% to 25.6%.
  The favourite switched from buzz alone to neither. This was the only
  switch and both choices missed.

## Could the apparent gain for both events survive?

**Post hoc breakdown.** The binary score for both improved from .073308
to .073217. The saving of .000091 was smaller than the loss of .000139
for neither. The single-event terms also lost .000015 and .000033.
The raw 15/110 versus 8/98 comparison pools whales and ignores that
the rule must move the chance of neither in the same direction.
In fact neither occurred *less* often in the first group (43/110 vs
47/98). Dropping 241 alone made the binary saving negative (−.000033).

- **Deployment uncertainty.** Omitting 241, 245, 255 and 259 in turn
  gave joint gains of +.000044, −.000209, −.000112 and −.000102.
  The central 95% of all 256 ordered resamples spanned −.000395 to
  +.000169. These four groups limit precision. Rotating the signs of
  differing flags within A's deep stretches gave add-one tails .6295
  for the joint score and .4085 for both alone (1,999 draws). The
  rotation preserves circular order among disagreements but skips gaps.
- **Matching and movement.** At distance ≤.5, 522 minutes remained.
  Joint gain fell to −.000240 and the binary gain to −.000002. In
  850 minutes without an earlier rise of two strokes in B's immediately
  preceding minute, joint gain was +.000105, below the .001 target.
- **Clock sensitivity.** Shift the first tag by −15, 0 or +15 s
  relative to its partner per deployment. On 828 common B targets,
  35/81 combinations lost or tied. Joint gains ranged from −.000325
  to +.000658. All 81 lost for both alone, including the original
  settings on this subset. Restricting the sample matters. These offsets
  are stress tests. With 259a shifted earlier, all 58 common cue rows
  on that pair changed, 13 contrasts changed and three favourites changed.
- **Could a different weight work?** Replace the quarter by any k in
  [0,1]. Expanding squared error gives mean gain
  `0.000440981 k − 0.003281292 k²`. Even with hindsight the maximum
  was .00001482 at k = .0672. Allowing a different weight per pair
  post hoc raised the ceiling to .00007456. Both fall short of .001.

## Scope

Fit on [Isojunno and the 2005 and 3S teams' S148M](../../SOURCES.md#s148m-norwegian-minute-records)
and score on [Wensveen et al. and 3S-2019-OPS S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).
All [seven deployments](../../experiments/buzz-stroke-coincidence/plan.md#prior-evidence-and-split)
were studied before. The teams attributed click trains to tag wearers
independently of timing. The 2019 team inspected 96 kHz audio and
spectrograms. [Field assignments](norway-pair-separation.md) exclude
same-whale pairs and support sustained proximity only for 241. The
minute tables cannot verify attachment throughout, competing peaks,
echoes, masking, clock drift or direct arrival at B. More detected
strokes do not by themselves establish increased speed or effort.

On new nearby pairs, time individual strokes and buzz arrivals on
synchronized tags. Measure prey layers and check whether B's stroke
increase starts after the sound arrives. This test leaves both prior
activity and shared prey as explanations.
