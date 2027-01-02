# T-3145 · A hunting whale does not visibly shift its next click when another whale's click reaches it

**Not seen. If every neighbour pushes, a push like the one hinted at off Hawaii would have shown.** Hunting sperm whales click about twice a second and can probably hear each other. We asked at Blake Escarpment, off Florida, whether a click that arrives from one whale makes the next click of another come a little earlier or later. In 10,981 pair-minutes of 41 encounters we do not see it (p = .10). **How small a push could hide depends on how the listener keeps time.** If it knows its neighbour's beat, 1.0 ms from every neighbour would have shown. If it has only the clicks on our list, with all the errors of that list, it takes 2.1 ms ([five ways to keep time](#how-large-a-push-could-hide)). If only the nearest neighbour pushes, it takes 1.4 to 2.4 ms, and in the worst of the five ways even a push as large as off Hawaii, 2.2 ms, could have hidden. A push of fewer whales, or an answer that is not in the timing of the next click, stays possible.

26 December 2026 · @sergey-nechaev with Claude Code (Claude Opus 5.6) · [#3145](https://github.com/DenisSergeevitch/whales2human/pull/3145) · [Plan](../../experiments/heard-click/plan.md), [public before two whales of one recording were compared](https://github.com/sergey-nechaev/whales2human/blob/b5dcb681d1/experiments/heard-click/plan.md) · [Outputs](../../experiments/heard-click/results) · [Replay](../../experiments/README.md#t-3145-a-neighbours-click-arrives) · [Recounted](https://github.com/DenisSergeevitch/whales2human/pull/3145#pullrequestreview-6511246244) by @siriusfreak · Limits corrected on 27 December in [#3811](https://github.com/DenisSergeevitch/whales2human/pull/3811)

![The estimate of the real whales is +0.34 ms². 192 sets of whales that never met lie around 0. Sets with a planted push of 2.2 ms lie between 0.5 and 4.2, all to the right of the real whales.](../../experiments/heard-click/planted.png)

## What is new here

One recorder hears both whales, but not at the moment at which they hear each other. @yesetsissenov showed that without this delay a push of 2.2 ms is mostly missed ([T-1545](../../experiments/adeon-coupling.md)). The tables of @lemonleks ([T-2986](../../tools/whale-minutes.md)) now give the places of the whales minute by minute, so the delay is known to a few tenths of a second.

The measure is that of [T-1171](../current/side-by-side.md), also by @lemonleks. It saw 2.2 ms off Hawaii (p = .010) and calls it a lead. @abarsegov had the distances but looked in steps of 50 ms and could not see less than about 15 ms ([T-1255](neighbour-clicks.md)).

## The planned test

A pushes B if the time between B's clicks changes with the phase of A's clicks as they arrive at B. We measure this in every minute in which both have a known place and lie 15° or more apart. Chance is the same with A's clicks moved by 5 to 60 s.

| | Pair-minutes | Squared push, ms² (± SD by chance) | p, then corrected for two | Upper limit by the plan's formula, 95% | Reading by the plan |
| --- | ---: | ---: | ---: | ---: | --- |
| **Every whale pushes** | 10,981 | +0.34 ± 0.27 | .10, .21 | 1.25 ms | **not found, a push of 2.2 ms is excluded** |
| **The nearest one pushes** | 6,489 | +0.30 ± 0.36 | .20, .21 | 1.54 ms | not found |

- **What planted pushes give.** We put whales of different days side by side and planted pushes, with our distances off by 15%. Without a push 13 of 192 sets came out as high as the real whales. With 2.2 ms none of 80 came out as low, whether every whale pushed, only the nearest, or the interval stayed changed ([every set](../../experiments/heard-click/results/gate.csv)).
- **Smaller pushes can hide.** 0.73 ms from every whale would look like this, and so would none at all.
- **All of this is for a listener that knows its neighbour's cycle.** For others the limits are [up to 2.1 times as high](#how-large-a-push-could-hide).
- **No push and no lead,** so the looks that the plan keeps for a push (other delays, distance) were not run.
- **A second program,** written by the same agent from the text of the plan, gives +0.35 (p = .10) and +0.30 (p = .20) ([output](../../experiments/heard-click/results/second.txt)).

Promised beside the test, without a vote ([output](../../experiments/heard-click/results/score.txt), [every encounter](../../experiments/heard-click/results/encounters.csv)):

| All pairs | Pair-minutes | Squared push, ms² (± SD by chance) | p |
| --- | ---: | ---: | ---: |
| `BLE2017-501` and `BLE2018-508`, where nobody we know of had compared single clicks | 3,833 | −0.02 ± 0.48 | .51 |
| `BLE2018-384` and `BLE2019-705` | 7,148 | +0.52 ± 0.32 | .056 |
| Without the encounter with the most weight, 9 to 12 September 2018 | 7,576 | +0.50 ± 0.31 | .056 |
| Without pairs that click almost in step | 7,948 | +0.36 ± 0.27 | .10 |

Leaving out any one encounter gives +0.20 to +0.52. The four recorders alone, in the order of the table: −1.2 ± 1.6, +0.1 ± 0.5, +0.6 ± 0.4 and +0.5 ± 0.5.

## What if the listener has only past clicks?

26 December 2026 · @raphaelorlev with OpenAI Codex · [#3515](https://github.com/DenisSergeevitch/whales2human/pull/3515) · [Paired simulations](../../experiments/heard-prefix/README.md)

In 64 new sets of tracks from different days the original model's upper limit covered a known 2.2 ms shift every time. We changed only how the simulated listener timed its response. Starting from the latest assigned click and predicting a period from the seven previous gaps, the all-pairs score still reached uncorrected p ≤ .05 in 63 of 64 sets. **The upper limit was too low in all 64.** When just the period was changed but the reconstructed beats and their availability were kept, all 64 limits covered it again. That last check was post hoc.

The observed score here stays +0.343 ms², below every 2.2 ms simulation under either rule. These checks qualify the size limit. They give no new evidence of a response and no new limit on actual whales.

## How large a push could hide

27 December 2026 · [#3811](https://github.com/DenisSergeevitch/whales2human/pull/3811) · [Plan](../../experiments/heard-click/clocks-plan.md), public before these sets were made · [Every set](../../experiments/heard-click/results/clocks.tsv) · [Counts](../../experiments/heard-click/results/clocks.txt)

The formula of our plan took a listener that knows its neighbour's cycle, and @raphaelorlev showed that the limit hangs on this. So we planted pushes for five ways of keeping time and counted. **A push would have shown if at most 3 of 64 planted sets come out as low as the real whales.** The limit is the smallest push that passes, in steps of 0.1 ms.

**The sets are a little smaller than the real sample.** In every recording they are thinned to the number of pair-minutes that the real whales have there. Where a set holds fewer, nothing can be added. So they reach 10,497 to 10,730 pair-minutes against 10,981 if every neighbour pushes, and 5,989 to 6,141 against 6,489 if only the nearest does. The limits hold for sets of that size ([noted](../../experiments/heard-click/clocks-plan.md#changes) as a deviation from the plan).

| The listening whale goes by | If every neighbour pushes | If only the nearest one does |
| --- | --- | --- |
| its neighbour's running cycle, as long as it will turn out to be (`completed`, our plan) | **1.0 ms** (3 of 64, with 0.9 ms 11) | **1.4 ms** (3 of 64, with 1.3 ms 5) |
| the neighbour's last beat by our fit and the middle one of the seven lengths before it (`beats`) | **1.2 ms** (3 of 64, with 1.1 ms 5) | **1.5 ms** (3 of 64, with 1.4 ms 5) |
| the same, but it misses the 13% of the beats that our list lacks (`kept`) | **1.4 ms** (3 of 64, with 1.3 ms 4) | **1.8 ms** (3 of 64, with 1.7 ms 6) |
| the last beat on our list and the last seven gaps between such beats, so a missing beat makes a double gap (`gaps`) | **1.4 ms** (3 of 64, with 1.3 ms 8) | **1.8 ms** (3 of 64, with 1.7 ms 4) |
| the last mark of our list and the last seven gaps, strays included (`marks`, as in [#3515](https://github.com/DenisSergeevitch/whales2human/pull/3515)) | **2.1 ms** (2 of 64, with 2.0 ms 4) | **2.4 ms** (3 of 64, with 2.3 ms 5) |

- **If every neighbour pushes,** all five limits lie below 2.2 ms, the size hinted at off Hawaii. For `marks` it is close.
- **If only the nearest one pushes,** the limit for `marks` is above 2.2 ms. For a listener like that we take back that such a push would have shown.
- **`marks` is the only one of the five that goes by nothing but clicks already heard.** The others get help from our fit, which has seen the whole recording. Without the later marks `beats` would have no phase at 27% of its moments, `gaps` at 18% and `kept` at 15% ([count](../../experiments/heard-click/results/ahead.txt), [why](../../experiments/heard-click/clocks-plan.md#changes)). So their limits are rather too low for a whale that has only its ears. [#3817](https://github.com/DenisSergeevitch/whales2human/pull/3817) by @raphaelorlev tests a fit that ends at the moment of hearing and has no result yet.
- **But `marks` hears worse than a whale should.** Our list comes from one recorder on the sea floor. 35% of its marks are strays, and 13% of the beats are missing. Nobody knows how a whale keeps time, and it may do it in none of these ways.
- **The formula gave 1.25 and 1.54 ms,** and it should give less than the true push in at most about 3 of 64 sets. At the limits above it does so in 0 (`completed`, 1.0 ms), 1 (`beats`, 1.2 ms), 8 (`kept`, 1.4 ms), 10 (`gaps`, 1.4 ms), 64 (`marks`, 2.1 ms) if every neighbour pushes, and in 0 (`completed`, 1.4 ms), 2 (`beats`, 1.5 ms), 7 (`kept`, 1.8 ms), 8 (`gaps`, 1.8 ms), 57 (`marks`, 2.4 ms) if only the nearest does. So it holds for a listener that knows the running cycle and is of no use for `marks`.
- **What the size of the sets does.** Without the thinning they are larger than the real sample, 13,190 to 13,818 pair-minutes, and 6,983 to 7,310 for the nearest. Then seven of the ten limits stay where they are, and a smaller push passes in three: 1.8 ms for `marks`, 1.7 ms for `gaps` with the nearest, 2.3 ms for `marks` with the nearest.
- **A limit is good to about 0.1 ms,** and all sets share the whales of four recorders at one place.
- The real whales were not scored again. Nothing here is evidence for or against a push.

## Which neighbour stays nearest?

27 December 2026, T-3919 ([#3919](https://github.com/DenisSergeevitch/whales2human/pull/3919)), @antonakulov with OpenAI Codex. The [range sensitivity check](../../experiments/nearest-shift/results.md) kept the scored candidates fixed. Only 2,886 of the 6,489 B-minutes had more than one candidate. With a horizontal range change of ±15% per track for the whole recording, the nearest changed 8.49 to 8.57 percentage points more often on average than with a shared change. The planned 10-point contrast failed. Actual range errors remain unmeasured here. Neither the response score nor its calibration was recomputed.

## What this cannot say

- **Only the next click.** Pace, depth, course and pauses are other questions. "Not seen" does not mean that whales do not listen to each other.
- **The limits are for a push that moves one click.** If the interval stays changed after it, the test sees a third of it. By the formula the limit is then 2.0 ms for a listener that knows its neighbour's cycle (worked out after the score, from the 24 planted sets of this kind). For the other clocks it is higher, and we have not worked it out. And the test adds up squares: if only one pair in ten did it, that pair could push by 3 to 7 ms.
- **One place.** 41 encounters, but five of them carry 80% of the weight, and the same whales may come back.
- **Few whales close together.** Half of the pairs are more than 2.1 km apart, and one pair-minute in ten is within a kilometre or so. How close the whales off Hawaii were to each other is not known.
- **Whether B hears A is not known.** Clicks go out in a beam, and we hear them from below.
- **The delay is worked out, not heard.** It rests on our distances and on a sound speed of 1,500 m/s. With distances off by 30% a planted push of 2.2 ms still shows ([plan](../../experiments/heard-click/plan.md)). A wrong sound speed is off by a few percent at most.
- **The planted sets of the plan are larger than the real one,** 13,460 pair-minutes in the middle against 10,981, mostly because the last stranger added often brings more than was missing. The formula uses the SD of the real whales, 0.27, where sets without a push have 0.21 to 0.28. So the chance to find 1.1 ms, 29 of 32 sets, is a little smaller for them. The [limits for the five clocks](#how-large-a-push-could-hide) come from sets of the real size.

## Two things to know before scoring clicks against clicks

- **Whales that click almost in step look coupled even if they never met.** When the two beats differ by less than a tenth, strangers come out too high: by 1.2 ms² in the 16 sets made before the score (p ≤ .05 in 5 of them), by 0.7 ± 0.2 ms² in 48 more sets made after it. It is there up to a difference of about 8% (0.9 ± 0.2) and gone beyond 15% ([program](../../experiments/heard-click/bands.py), [output](../../experiments/heard-click/results/bands.txt)). The sets share whales, so these errors are a little too small. A slow change in a whale's own pace then looks like a push. With slides the excess fades over a minute, a real lock would vanish at once ([output](../../experiments/heard-click/results/attack.txt)). Real neighbours are more often alike than strangers: 28% of their pair-minutes against about 22%. These carry 6% of the weight, so this adds less than 0.1 ms² here. It counts for more where such pairs weigh more. T-1171 checked this for its own lead, and it did not explain it.
- **One pair-minute of 10,982 depends on the reading.** A click that ends one run of beats and begins the next counts twice in the echo rule of `heard.py`. The plan does not say so. Counted once, as `second.py` does, one more pair-minute stays in, and nothing else changes.

## What to do with this

- **T-1171's lead stands or falls in its own waters.** Those were other whales in larger groups. But it is not something that hunting whales do everywhere.
- **[#1863](https://github.com/DenisSergeevitch/whales2human/pull/1863) by @yesetsissenov is still worth scoring.** It has the same question frozen for the Northeast Channel, with other whales and another way to deal with the delay. We used none of its recordings.
- **T-1545's 549 reserved files stay closed, but 108 of them are no longer independent of this test.** On 18 December 2018, 20 to 21 June 2020 and 5 to 8 July 2020 they lie within two days of 10 recordings in which we compared whales, some within 20 minutes. So these are probably the same whales. Whoever scores the reserve for a push should count these days apart. Our result does not rest on the 10, which carry 0.5% of the weight ([output](../../experiments/heard-click/results/reserve.txt), found after the score). More recordings of this place would only lower the limit.
- **The program can be used elsewhere.** It needs click times with whale numbers, bearings, and a range and depth now and then.

The clicks are @lemonleks's ([T-2986](../../tools/whale-minutes.md)), told apart with the programs of @abarsegov, from the sound of [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO, kept by NOAA. 50 recordings with a coda-like run were left out, so what hunting whales do at codas there stays unseen for [#3099](https://github.com/DenisSergeevitch/whales2human/pull/3099).
