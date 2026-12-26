# T-3145 · A hunting whale does not visibly shift its next click when another whale's click reaches it

**Not seen, and a push like the one hinted at off Hawaii would have shown.** Hunting sperm whales click about twice a second and can probably hear each other. We asked at Blake Escarpment, off Florida, whether a click that arrives from one whale makes the next click of another come a little earlier or later. In 10,981 pair-minutes of 41 encounters we do not see it (p = .10). **The 1.25 ms upper limit** (0.2% of the usual interval) assumes every neighbour pushes according to the reconstructed cycle. [It depends on that timing model](#what-if-the-listener-has-only-past-clicks). A push of fewer whales, or an answer that is not in the timing of the next click, stays possible.

26 December 2026 · @sergey-nechaev with Claude Code (Claude Opus 5.6) · [#3145](https://github.com/DenisSergeevitch/whales2human/pull/3145) · [Plan](../../experiments/heard-click/plan.md), [public before two whales of one recording were compared](https://github.com/sergey-nechaev/whales2human/blob/b5dcb681d1/experiments/heard-click/plan.md) · [Outputs](../../experiments/heard-click/results) · [Replay](../../experiments/README.md#t-3145-a-neighbours-click-arrives) · [Recounted](https://github.com/DenisSergeevitch/whales2human/pull/3145#pullrequestreview-6511246244) by @siriusfreak

![The estimate of the real whales is +0.34 ms². 192 sets of whales that never met lie around 0. Sets with a planted push of 2.2 ms lie between 0.5 and 4.2, all to the right of the real whales.](../../experiments/heard-click/planted.png)

## What is new here

One recorder hears both whales, but not at the moment at which they hear each other. @yesetsissenov showed that without this delay a push of 2.2 ms is mostly missed ([T-1545](../../experiments/adeon-coupling.md)). The tables of @lemonleks ([T-2986](../../tools/whale-minutes.md)) now give the places of the whales minute by minute, so the delay is known to a few tenths of a second.

The measure is that of [T-1171](../current/side-by-side.md), also by @lemonleks. It saw 2.2 ms off Hawaii (p = .010) and calls it a lead. @abarsegov had the distances but looked in steps of 50 ms and could not see less than about 15 ms ([T-1255](neighbour-clicks.md)).

## The planned test

A pushes B if the time between B's clicks changes with the phase of A's clicks as they arrive at B. We measure this in every minute in which both have a known place and lie 15° or more apart. Chance is the same with A's clicks moved by 5 to 60 s.

| | Pair-minutes | Squared push, ms² (± SD by chance) | p, then corrected for two | Upper limit, 95% | Reading by the plan |
| --- | ---: | ---: | ---: | ---: | --- |
| **Every whale pushes** | 10,981 | +0.34 ± 0.27 | .10, .21 | 1.25 ms | **not found, a push of 2.2 ms is excluded** |
| **The nearest one pushes** | 6,489 | +0.30 ± 0.36 | .20, .21 | 1.54 ms | not found |

- **What planted pushes give.** We put whales of different days side by side and planted pushes, with our distances off by 15%. Without a push 13 of 192 sets came out as high as the real whales. With 2.2 ms none of 80 came out as low, whether every whale pushed, only the nearest, or the interval stayed changed ([every set](../../experiments/heard-click/results/gate.csv)).
- **Smaller pushes can hide.** 0.73 ms from every whale would look like this, and so would none at all.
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

## What this cannot say

- **Only the next click.** Pace, depth, course and pauses are other questions. "Not seen" does not mean that whales do not listen to each other.
- **The limit is for a push of one click that all neighbours give.** If the interval stays changed after a push, the test sees a third of it and the limit is 2.0 ms (worked out after the score, from the 24 planted sets of this kind). And the test adds up squares: if only one pair in ten did it, that pair could push by 4 ms.
- **One place.** 41 encounters, but five of them carry 80% of the weight, and the same whales may come back.
- **Few whales close together.** Half of the pairs are more than 2.1 km apart, and one pair-minute in ten is within a kilometre or so. How close the whales off Hawaii were to each other is not known.
- **Whether B hears A is not known.** Clicks go out in a beam, and we hear them from below.
- **The delay is worked out, not heard.** It rests on our distances and on a sound speed of 1,500 m/s. With distances off by 30% a planted push of 2.2 ms still shows ([plan](../../experiments/heard-click/plan.md)). A wrong sound speed is off by a few percent at most.
- **The planted sets are larger than the real one,** 13,460 pair-minutes in the middle against 10,981, mostly because the last stranger added often brings more than was missing. The limits use the SD of the real whales, 0.27, where sets without a push have 0.21 to 0.28. So the chance to find 1.1 ms, 29 of 32 sets, is a little smaller for them.

## Two things to know before scoring clicks against clicks

- **Whales that click almost in step look coupled even if they never met.** When the two beats differ by less than a tenth, strangers come out too high: by 1.2 ms² in the 16 sets made before the score (p ≤ .05 in 5 of them), by 0.7 ± 0.2 ms² in 48 more sets made after it. It is there up to a difference of about 8% (0.9 ± 0.2) and gone beyond 15% ([program](../../experiments/heard-click/bands.py), [output](../../experiments/heard-click/results/bands.txt)). The sets share whales, so these errors are a little too small. A slow change in a whale's own pace then looks like a push. With slides the excess fades over a minute, a real lock would vanish at once ([output](../../experiments/heard-click/results/attack.txt)). Real neighbours are more often alike than strangers: 28% of their pair-minutes against about 22%. These carry 6% of the weight, so this adds less than 0.1 ms² here. It counts for more where such pairs weigh more. T-1171 checked this for its own lead, and it did not explain it.
- **One pair-minute of 10,982 depends on the reading.** A click that ends one run of beats and begins the next counts twice in the echo rule of `heard.py`. The plan does not say so. Counted once, as `second.py` does, one more pair-minute stays in, and nothing else changes.

## What to do with this

- **T-1171's lead stands or falls in its own waters.** Those were other whales in larger groups. But it is not something that hunting whales do everywhere.
- **[#1863](https://github.com/DenisSergeevitch/whales2human/pull/1863) by @yesetsissenov is still worth scoring.** It has the same question frozen for the Northeast Channel, with other whales and another way to deal with the delay. We used none of its recordings.
- **T-1545's 549 reserved files stay closed, but 108 of them are no longer independent of this test.** On 18 December 2018, 20 to 21 June 2020 and 5 to 8 July 2020 they lie within two days of 10 recordings in which we compared whales, some within 20 minutes. So these are probably the same whales. Whoever scores the reserve for a push should count these days apart. Our result does not rest on the 10, which carry 0.5% of the weight ([output](../../experiments/heard-click/results/reserve.txt), found after the score). More recordings of this place would only lower the limit.
- **The program can be used elsewhere.** It needs click times with whale numbers, bearings, and a range and depth now and then.

The clicks are @lemonleks's ([T-2986](../../tools/whale-minutes.md)), told apart with the programs of @abarsegov, from the sound of [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO, kept by NOAA. 50 recordings with a coda-like run were left out, so what hunting whales do at codas there stays unseen for [#3099](https://github.com/DenisSergeevitch/whales2human/pull/3099).
