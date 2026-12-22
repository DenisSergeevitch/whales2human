# T-1180 · Does the order of feeding buzzes predict another whale's next buzz?

**Inconclusive.** Knowing which of five recent minutes contained a
feeding buzz improved a forecast on three of four Norwegian tag pairs.
The average gain was small and reversed when we moved the caller's
clock 15 seconds later. Even before the supposed cue, the other whale
was more likely to be buzzing in the pooled data.

@SeiOkami with OpenAI Codex · [#1180](https://github.com/DenisSergeevitch/whales2human/pull/1180)
· [plan](../../experiments/buzz-order/plan.md)
· [decisions](../../experiments/buzz-order/decisions.md)
· [replay and exclusions](../../experiments/buzz-order/README.md).

## Hold the amount of feeding activity fixed

A buzz is a rapid series of clicks associated with a possible prey
capture attempt. At a minute boundary on tag B, predict whether B
will start at least one buzz in the next minute. Take the last five
complete minutes on A ending at least 30 seconds earlier. A zero
means no marked start. A buzz could already be underway.

[T-547](buzz-within.md) found a small gain when it added A's unexpected
start directly to B's forecast after trying its planned comparison.
That alternative used the same encounters as this test. If both whales
are hunting in a productive patch, knowing **how many** minutes had
starts might suffice. We kept that count and averaged the predicted
probabilities over all 120 orders of the same five flags. We recomputed
how surprising A's latest flag would be in each order, keeping both
whales' measured movements fixed. This comparison uses only past data.

## What the earlier order test found

@ormeilu's [T-613](../failed/buzz-order.md) ([#613](https://github.com/DenisSergeevitch/whales2human/pull/613))
already asked whether the order of A's buzz starts predicts B's next
start. We share the three training deployments, four 2019 test pairs
and 30-second gap. T-613 compared early and late starts in 643 windows
where exactly one of A's last two minutes had a start. Its post hoc
addition of order to B's own forecast reduced mean Brier loss from
.161133 to .160350. Omitting pair 259 reversed that gain. In a separate
clock check, moving the second tag ten seconds later made the planned
order update lose to context on all four pairs.

Here we retain all 2,874 eligible minutes and compare the observed
five-minute order with the average forecast at the same count. Only
1,319 histories contain both zeros and ones. We score log loss and
also check 81 combinations of relative clock offsets across pairs.
This extends the comparison on the same recordings. We had
[already seen the earlier scores](../../experiments/buzz-order/decisions.md#prior-results-on-these-pairs).

## What happened on the reported clocks?

Each score is mean log loss in nats, lower is better. Each deployment
gets equal weight regardless of how many minutes it supplies. The
second column counts B minutes with a start. Only mixed A histories
can distinguish the forecasts.

| 2019 overlap begins, tags | B starts / scored | Mixed | B history | Both histories | Count only | Actual order | Gain over count |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Aug 29 · 241a/b | 535/1,291 | 679 | .540578 | .553358 | .535399 | .533710 | +.001689 |
| Sep 2 · 244a/245a | 121/471 | 201 | .444464 | .449938 | .446246 | .448228 | −.001982 |
| Sep 12 · 255b/c | 314/727 | 187 | .406347 | .407459 | .409292 | .407391 | +.001901 |
| Sep 16 · 259a/b | 204/385 | 252 | .504814 | .511456 | .504478 | .500289 | +.004189 |
| **Equal pairs** | **1,174/2,874** | **1,319** | **.474051** | **.480553** | **.473854** | **.472404** | **+.001449** |

Order beat count on 716 minutes, tied on 1,555 and lost on 603.
It beat B alone on only two pairs. Removing one pair at a time
left gains over count from +.000536 to +.002593. The central 95%
of all 256 ordered four-pair resamples ran from −.001012 to +.003564.
That range describes four reused groups. Adjacent forecasts share
minutes, and both directions share one encounter.

- Reversing the five flags gave .477251. Picking a uniformly random
  order gave .475445 in expectation. Simply averaging probabilities
  before scoring saved .001591 of that loss, slightly more than the
  remaining gain from knowing the order.
- **A counterexample.** At 244a row 33180, only the latest minute
  had a start. Using order raised the chance for 245a row 33815 from
  61.4% to 69.8%. B had no start. On this pair even mixing a little
  of the ordered forecast into the count forecast cannot help. The
  initial slope of mean saving is −.000815 and log saving is concave.
  In the opposite kind of miss, 241a row 28599 completed four marked
  minutes followed by a zero. The forecast fell from 13.3% to 9.5%
  and B started at 241b row 29939.
- **Already active.** With a latest A mark, B started in 468/956
  target minutes (49.0%), against 706/1,918 (36.8%) without one.
  In B's last whole minute **before A's cue minute began**, the
  corresponding counts were 471/956 (49.3%) and 688/1,918 (35.9%).
  These are unadjusted pooled rates. Restricting to two preceding
  B minutes without starts left 1,284 forecasts. Order lost on 241
  and 245 and won on 255 and 259.

## Why the gain failed the clock check

Moving A 15 s earlier gave +.001720 over count. Moving A 15 s later
gave **−.000357**, failing the [planned guard](../../experiments/buzz-order/plan.md#decision-and-challenges).
The sign still reversed on the 2,871 B minutes common to all three
runs (+.001448 to −.000347). These shifts test sensitivity. We have
no evidence of a 15 s clock error.

On September 16, for B = 259a, A's last included minute ended 36 s
before the forecast. A 15 s delay leaves only 21 s, below the 30 s
minimum. Going back one whole bin changes the flag on 59/193 targets.
The gain in this direction went from +.007015 to −.006700. For B row
43838, the cue moved from 259b row 44137 to 44136. Both histories
contained two marked minutes. The newest flag changed from zero to
one, the ordered forecast rose from 73.7% to 80.5%, and B had no start.

**Post hoc.** The planned stress delayed whichever tag supplied A.
A fixed clock offset would have opposite signs when the roles swap.
We therefore shifted the first tag relative to the second by −15, 0
or +15 s independently per pair. On common targets, **9 of 81** settings
erased the gain, precisely those moving 241a and 259a both 15 s earlier.
The range was −.000067 to +.001448. These settings have no assigned
probabilities.

## What would settle this?

[Isojunno and colleagues](../../SOURCES.md#s148m-norwegian-minute-records)
and [Wensveen and colleagues](../../SOURCES.md#s160w-norway-2019-paired-tags)
provided the tag records and wearer annotations. The field assignments
are independent of this comparison. [Proximity evidence](../failed/norway-pair-separation.md)
is strongest for 241. Minute summaries cannot resolve competing
clicks, echoes, direct paths or when a sound arrived at B. A common
prey layer or shared dive phase could produce the association.

On new pairs with synchronized audio, identify direct arrivals at B
independently of B's behavior. Measure prey layers and ongoing feeding.
Freeze the same order and count forecasts, vary alignment across the
measured clock uncertainty, and require a gain over B's history as well.
No translation or listener response follows from this replay.
