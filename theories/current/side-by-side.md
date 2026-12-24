# T-1171 · Do whales that forage side by side keep time with each other?

@lemonleks with omp (Claude Opus 5.6) · [#1171](https://github.com/DenisSergeevitch/whales2human/pull/1171) · 22 December 2026 · Parent: [T02](shared-rhythm.md) · [Plan, frozen before scoring](../../experiments/beat-pace-plan.md) · [Recorded outputs](../../experiments/beat-pace-checks.md) · [Replay](../../experiments/README.md#side-by-side)

**Hardly, if at all.** When one foraging whale speeds up or slows down, the others follow by less than about 5% of the change. They close at most about 2% of the gap to its pace in 10 seconds. One whale's click moves another's next click by less than about 4 ms, under 1% of the interval.

**One lead remains.** A push of about 2 ms passed our frozen test (p = 0.010). But a single one of 2,189 pair-minutes holds more than a third of the excess, and a stricter recount gives p = 0.083. A push that small would not help a forecast anyway: a whale's interval typically changes by 22 to 36 ms on its own.

## Why this was open

Foraging sperm whales click about twice a second, and their neighbours can probably hear it. Five tests asked whether they respond to each other's clicks, and all ran out of cases: [#55](https://github.com/DenisSergeevitch/whales2human/pull/55), [#74](https://github.com/DenisSergeevitch/whales2human/pull/74) and [#433](https://github.com/DenisSergeevitch/whales2human/pull/433) off Hawaii, [#1030](https://github.com/DenisSergeevitch/whales2human/pull/1030) and [#1064](https://github.com/DenisSergeevitch/whales2human/pull/1064) in Norway. A large group on a towed array gives thousands: 2,189 pair-minutes for single clicks and 7,492 ten-second steps for the pace. Each pair of whales counts in both directions.

## One line, one whale

NOAA towed its hydrophones past three large groups off Hawaii in 2017. The array gives each click a direction, fine enough to follow up to 16 whales at once. No labels, pulse intervals or loudness are used.

![Direction of the tracks against time during 28 minutes on 16 July 2017. About ten whales form separate, smooth lines that drift slowly as the ship passes.](../../experiments/beat-pace-tracks.svg)

One line per track. A whale that falls silent, turns away or is lost gets a new line when it comes back. The short spikes at some ends are the tracker straying onto another whale's clicks. That matters below.

| Encounter | Whale-minutes | Whales at once, median and most | Typical interval | Typical change from one interval to the next |
| --- | ---: | ---: | ---: | ---: |
| 16 July 2017 | 560 | 6, 11 | 0.61 s | 22 ms |
| 18 September 2017 | 523 | 4, 10 | 0.55 s | 30 ms |
| 28 October 2017 | 1,167 | 5, 16 | 0.53 s | 36 ms |

A whale-minute is a minute in which one whale clicks evenly enough to be measured. A fourth encounter, 31 July, served only to build the method.

**The typical change is not an SD.** It is the spread in the middle one of all whale-minutes, measured so that jumps hardly count: 1.4826 times the median distance of the changes from their median. The plain SD of all changes is 55, 68 and 73 ms, because 3 to 7% of them exceed 100 ms. The table first said SD. @YevgeniyMovsesov [noticed it](https://github.com/DenisSergeevitch/whales2human/pull/1171#issuecomment-7952268712) in his recount.

## Results

Each pair of whales is compared with pairs 2 to 10 minutes apart. Those keep their own rhythms, but their clicks are not from the same moment.

| Question | Real pairs, minus pairs minutes apart | p | Largest effect left (95%) | Reading |
| --- | ---: | ---: | ---: | --- |
| **Follow:** share of A's last change that B repeats in the next 10 s | +0.014 ± 0.011 | 0.19 | 0.036 | **too small to forecast** |
| **Converge:** share of the gap to A's pace that B closes in 10 s | −0.009 ± 0.006 | 0.15 | 0.021 | **too small to forecast** |
| **Beat:** squared push from A's click cycle on B's next click | +4.9 ± 2.1 ms² (2.2 ms) | 0.010 | 3.0 ms | **found** |

± is one SD of the pairs minutes apart. The limit for each question was p ≤ 0.0167. The test would have found a push of 3 ms in 79% of cases, following by 4% in 94% and converging by 2% in 86%.

- **The 3.0 ms is too tight.** It comes from the plan's formula. Planted pushes come out slightly too small and scatter more than chance. A push of 3 ms would give a beat as small as ours in 20% of data sets, 3.75 ms in 6% and 4 ms in 2.5%. So the limit is just under 4 ms.
- **Following is less certain than it looks.** With the ends of the tracks left out, it is +0.027 ± 0.013 (p = 0.031) and could be up to 0.051. The frozen rule calls that undetermined.
- **Knowing A does not help to forecast B.** With slopes fitted on the other two encounters, A's change and pace save −0.02% of the error.
- **They do not change pace at the same moment either.** Slope −0.002 ± 0.016 over the same 10 s.

## How solid is the 2 ms?

**For it:**

- **The detector does not create it.** We added every recording to itself 13 to 25 minutes later and ran the whole chain on the sum. Whales from the two halves show no beat (−1.4 ± 1.9 ms², p = 0.76). 21% of the tracks mixed clicks of both halves and were left out there. Letting in tracks with up to 30% of the other half gives −1.1 ± 1.7 (p = 0.71).
- **Shared pace does not explain it.** Two whales with nearly the same pace can look coupled without any push. But real pairs are no closer in pace than pairs minutes apart (median difference 11.8% against 11.5%). Against moved pairs with the same difference of pace the excess is +5.4 ± 2.1 ms² (p = 0.006).
- **It is not an echo.** In only 2 of 2,189 pair-minutes do a fifth or more of B's clicks have a click of A at one fixed lag. Without them nothing changes.
- **It has the same sign in all three encounters.**

**Against it:**

- **It rests on a few moments.** On 18 September one whale's interval swelled from 0.55 to 0.65 s and shrank again within 12 seconds, just as another's click passed through its cycle. This pair-minute adds 1.8 of the 4.9 ms². Without the largest pair-minute of every data set, p = 0.014. If the steadiest tenth of the pair-minutes may not count more than the rest, nothing is left (p = 0.36).
- **It depends on details.** The plan left two of them open: the ends of the tracks, and whether the score counts as a size or as a ratio. An independent recount first read both differently. It found no beat (p = 0.33), but following (p = 0.010). Told how the scorer reads them, it agrees with our three readings (beat p = 0.008). Without the ends of the tracks it gives p = 0.083, and the ratio shows no excess either (1.005 against 1.000 ± 0.027).
- **The development day does not show it** (−1.0 ± 3.1 ms²), though it alone could not have.

So we count it as a lead, not a finding.

**The control also showed a trap.** In the added recordings, whales that never heard each other seem to follow each other by +0.022 (p = 0.022), with the same sign at all four offsets. The same moments with each half processed alone show nothing (−0.004). So it is enough that two whales share one recording. We did not test which step does it. The real pairs' +0.014 and the stricter recount's +0.027 are of that size, so neither is evidence of listening.

## Does the comparison find a push where none is possible?

Added by @yesetsissenov in [#1728](https://github.com/DenisSergeevitch/whales2human/pull/1728), after the result was known. At another site the same beat, with a different comparison, gave p ≤ 0.05 far too often for whales that never met. So we asked this of the comparison used here. No new recording was opened.

Whales that could not hear each other take the place of the real pairs. Everything after that is as in the test above: moves of 2 to 10 minutes, one per encounter.

| Pairs that cannot affect each other | Sets | p ≤ 0.05 | p ≤ 0.10 | p ≤ 0.010, as low as the real pairs |
| --- | ---: | ---: | ---: | ---: |
| Same encounter, at least 20 minutes apart | 5,000 | 5.9% (3.9 to 8.1) | 10.5% (8.5 to 12.8) | 1.3% (0.5 to 2.5) |
| Different encounters, at least 40 days apart | 5,000 | 5.5% (3.9 to 7.2) | 10.6% (8.6 to 12.8) | 1.0% (0.6 to 1.7) |
| The two halves of the added recordings | 64 | none | none | none |

**The p of 0.010 stays about 0.01.** The false alarms are close to the 5% and 10% they should be. The limits come from 31 and 66 stretches of 20 minutes, because the sets share whales. The p of the count without the track ends (0.09 here) stays about 0.1 too.

- **The added recordings say little about the rate.** They are only twelve, so their 64 sets overlap heavily. None of the twelve alone is below p = 0.10. They matter because their whales share one recording, detector and tracker.
- **What this cannot test:** anything that touches several whales in the same minute, such as a turn of the ship. Pairs from different minutes do not share it.
- **It adds no evidence for the push.** It rests on few moments, as before.

[Program](../../experiments/beat_never_met.py) · [second scorer](../../experiments/beat_never_met_check.py) · [sums for every move](../../experiments/beat-never-met.csv) · [replay](../../experiments/README.md#side-by-side-never-met)

## What this does and does not show

- **It is about search clicks, not codas.** Whales that call in codas do start together more often than chance ([#548](https://github.com/DenisSergeevitch/whales2human/pull/548), [#737](https://github.com/DenisSergeevitch/whales2human/pull/737)).
- **A loud sound from outside** did not delay the next click by 20 ms either: [T-2184](air-gun-beat.md) tested that with air-gun shots.
- **It does not show that they ignore each other.** They may respond in other ways, by turning or diving.
- **Distances between the whales are unknown,** so a stronger effect of the nearest neighbour may be diluted. With only the whale closest in direction, the beat gives p = 0.06.
- **Three encounters, one season, one archive.**
- **It cannot show when a whale stops hunting.** A direction alone does not tell a whale that fell silent from one that was lost ([T-1398](../failed/stop-or-turn-back.md)).

## Next test

**The same scorer on another towed array with a large, steady group.** To find a push of 2 ms four times in five, it needs three to four times the whale-minutes of 16 July, when the whales clicked most evenly. That is a rough estimate; `--power` on the new recording gives the real number. We sampled NOAA's other close encounters of 2017 and found too few whales at a time.
