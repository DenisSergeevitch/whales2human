# T-228 · Does a feeding buzz predict a brief dip in another whale's strokes?

**The forecast failed.** Adding a recent burst of feeding clicks from
one whale made predictions slightly worse on average. Error fell in
two of four pairs. On these data, even choosing the strength of the
positive adjustment with hindsight could not beat leaving it out.

A whale might interrupt its swimming rhythm briefly and then resume.
That would be easy to miss in a long average. We asked about a specific
shape in another tag's **detected strokes per minute**. For example,
6 → 3 → 5 counts as a dip. A continuing fall of 6 → 3 → 2 does not.

We saw 235 dips in 2,603 eligible forecasts. Following a minute with
a feeding buzz start on the other tag there were **78 dips in 889**
forecasts (8.8%). With no marked start there were **157 in 1,714**
(9.2%). These are raw proportions. Dive stage, prey and the whales'
recent activity could influence both.

## What the forecast knew

[Wensveen and colleagues](../../SOURCES.md#s160w-norway-2019-paired-tags)
recorded different individually tagged sperm whales in Norway in 2019.
We used their minute measurements and within-tag judgments of feeding
buzz starts. The field teams identified the wearers independently of
our timing comparison. The tags do not establish the direct sound path,
distance between animals or reception. We cannot recheck echoes or
other callers from these tables. A zero means no annotated start in
a measured minute. Clicking could continue across the boundary.

At a minute boundary on B, at least 100 m deep and after at least two
strokes, forecast the next two minutes. The first count must be at
least two below both neighbors. The second must recover to within one
stroke of the previous count or higher. A's cue minute ended 66.2 to
113.8 seconds before the forecast. We joined on recorded times at
60 s spacing, treating timestamps as bin starts. This is a delayed
forecast. A response could already have begun.

- **B alone** uses B's current depth, recent vertical movement, stroke
  counts and variability, buzz history and exposure indicators.
- **Context** also includes A's earlier depth, movement, strokes, buzz
  history before the cue, exposure indicators, relative depth and timing.
- **Buzz** raises the forecast if A started a buzz, most when it was
  unexpected. Otherwise it lowers the forecast. If context predicts
  a dip with probability p and a buzz with probability q, add
  log(1.5) × (observed flag − q) to the log odds of p. We fixed this
  weight [before scoring](https://github.com/ildarshidullin-png/whales2human/blob/c1d68caea5f33999e8dcf973777ddf7daa5c04f3/experiments/stroke-dip-plan.md).

The [development check](../../experiments/stroke-dip-plan.md) used
three other experiments. For the paired test we held out each complete
experiment in turn, fitting on the other three only. We kept all tags,
both directions and midnight crossings together. The paired data
also appear in [#160](https://github.com/DenisSergeevitch/whales2human/pull/160),
[#170](https://github.com/DenisSergeevitch/whales2human/pull/170) and
[#194](https://github.com/DenisSergeevitch/whales2human/pull/194).
The new target requires a drop **and** recovery. This is exploratory
reuse of four encounters.

## Results by tag pair

Mean squared probability error (Brier). Lower is better. Average
within each recipient, then equally over recipients and experiments.

| Experiment · tags | Dips / forecasts | A start | B alone | Context | Buzz |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 · 241a/b | 119 / 1,191 | 428 | .089089 | .089097 | .088960 |
| 3 · 244a, 245a | 29 / 366 | 67 | .074528 | .075955 | .076434 |
| 8 · 255b/c | 50 / 682 | 197 | .067881 | .069870 | .070320 |
| 9 · 259a/b | 37 / 364 | 197 | .090793 | .091287 | .091247 |
| **All** | **235 / 2,603** | **889** | **.080573** | **.081552** | **.081740** |

The training prevalence scored .081268 and the B model trained only
on the separate development tags scored .081093. The paired B model
beat the buzz forecast on three pairs. Experiment 9 nearly canceled
opposite effects on 259a and 259b. All groups met the support floor.
The rule failed both the required positive pooled saving and the
minimum of three improving pairs. Dropping any experiment from the
average still left an increase in error (.000091 to .000296).

### Why more individual wins were misleading

The buzz forecast moved closer **1,635** times and farther away 968
times. Of the wins, **1,557** simply lowered a probability when neither
a start nor a dip occurred. For a rare dip a small decrease in
probability can be costly when the event does occur. The weighted
error rose both after marked starts (.072842 → .073735) and without
one (.085258 → .085272).

Three examples use one-based positions in the released table.

| B row / A row | A start | B counts before, during, after | Dip | Context → buzz |
| --- | --- | --- | --- | --- |
| 590 / 1924 | Yes | 9, 7, 10 | Yes | .1093 → .1332 |
| 392 / 1726 | Yes | 9, 7, 3 | No | .0643 → .0786 |
| 337 / 1671 | No | 6, 2, 5 | Yes | .0740 → .0639 |

At row 392, B had already fallen from 10 to 9. Of the 811 non-dips
after a start, 292 began with a fall, 170 stayed level and 349 rose.
Among the other 1,557 non-dips the counts were 626, 317 and 614.

## Attempts to disprove the result

| Comparison | Forecasts | Dips | Context | Buzz |
| --- | ---: | ---: | ---: | ---: |
| B had not been slowing | 1,517 | 174 | .101033 | .101247 |
| Last three counts within one stroke | 619 | 57 | .075939 | .076490 |
| Even B minutes only | 1,303 | 128 | .086395 | .086377 |
| Odd B minutes only | 1,300 | 107 | .076695 | .077091 |
| A clock −60 s | 2,611 | 235 | .081254 | .081367 |
| A clock +60 s | 2,595 | 235 | .081745 | .081778 |

The 2,603 A rows were distinct, but 2,475 B forecasts overlapped the
previous forecast's second minute. Selecting alternating minutes
removes this overlap within B. The small gain on even minutes reversed
on odd minutes. Clock checks reselected cases and refitted each model.
Both directions still share one encounter.

We rotated the unexpected part of the buzz flag within each direction
and recording, leaving movement forecasts fixed. **445 of 999** rotations
did at least as well (plus-one tail .446). The middle 95% of rotated
savings ran from −.000541 to +.000117. This checks alignment in the
eligible sequence, which has gaps. Four groups give little information
about uncertainty across new encounters.

### Was the positive adjustment too large?

The diagnostic added before paired scoring allowed a small benefit
near zero for a different score, log loss (initial saving slope +.000325). We then checked **Brier** directly, after
seeing the results. Keep every fitted probability fixed. Change only
the single common nonnegative multiplier k of the residual r = flag − q.

1. Each adjusted probability moves monotonically with k. Since each
   target is zero or one, its squared loss also moves monotonically.
   On any interval give each row its better endpoint separately. The
   resulting average is a lower bound for every common weight there.
   At infinity the prediction tends to the observed A flag.
2. Subdividing intervals bounded the largest possible saving between
   zero and **0.000123%**, far below the planned 1%. The best weight
   tried was zero.
3. To check the remaining neighborhood, the derivative of weighted
   Brier loss at zero was +.000011805. The absolute second derivative
   is bounded by the weighted mean of 5r²/8, or .093699 rounded up.
   This follows from the logistic probability derivatives bounded by
   |r|/4 and r²/4. Loss therefore increases up to k ≈ .000126.
   Beyond that point, the endpoint bound exceeded the zero-weight
   loss on all 1,769 final intervals in the numerical check.

This rules out rescuing the fixed forecast simply by turning down its
positive weight on these rows. The script uses floating point.
An independent check bounded the slope directly. For the assigned
probability of the wrong outcome s, the loss is s² and its derivative
is 2a s²(1−s), with a = (1−2y)r for outcome y. Bound s by its endpoint
values on each interval from 0 to 1/256 then doubling to 4. Using
the lower bound for s² and for (1−s) when a is positive, and both
upper bounds otherwise, still gives a positive weighted derivative
on all 11 intervals. Above 4, increasing terms alone contribute at
least .1012. Other directions, timings and models remain open.

## Coverage and interpretation

Of 8,774 paired tag minutes, sequentially exclude 1,669 outside the
published baseline, 127 with incomplete B history or boundary depth,
2,568 shallow or with too few previous strokes, 1,795 without suitable
A coverage and 12 lacking follow-up. Of 4,271 development minutes,
the corresponding exclusions were 652, 60, 1,182, zero and 9, leaving
2,368 forecasts and 201 dips. We excluded the other deployments
[before scoring](../../experiments/stroke-dip-plan.md#recordings-and-clock).

The baseline mask allows some time after experimental exposures.
Pitch-based stroke detections can be imperfect. B could change depth
during follow-up, and a minute summary can hide a short interruption.
A shared prey layer could make both animals change activity.

@ildarshidullin-png used OpenAI Codex to choose the question, freeze
the tests, implement the analysis and check it against a separate
reconstruction. [Replay details](../../experiments/README.md#brief-stroke-dip).

**Next test.** On new pairs, time the first incoming buzz on B's
recorder, verify A independently and measure individual strokes
before and after arrival. Compare with nearby periods matched on
prior stroke timing, prey depth and dive phase. This would test
whether an interruption starts after the sound arrives.

[Replay and independent check](../../experiments/README.md#brief-stroke-dip)
· [Plan and decisions](../../experiments/stroke-dip-plan.md)
· [PR #228](https://github.com/DenisSergeevitch/whales2human/pull/228)
