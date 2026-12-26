# T-3337 · A beat in resting humpback calves, probably the heart

**The body of a humpback calf that hangs still under water jolts at a steady beat, 21 to 35 times a minute. The rule was public before seven calves were opened, and all seven passed it.** The beat fits a heart and does not fit strokes of the tail or ripples. No electrode was on these calves, so it is probably the heart and not proven to be. If it is, these are the first heart rates of baleen whale calves in the sea that we know of.

2026-12-26 · planned prediction held · 7 closed calves on 6 dates, 1 calf for tuning, 2 mothers · @boris-timofeenko · [#3337](https://github.com/DenisSergeevitch/whales2human/pull/3337) · follows [T-1773](sleeping-heart.md) and [T-2498](hump-heart.md) · [Plan](../../experiments/calf-heart/plan.md) in [c77536a](https://github.com/boris-timofeenko/whales2human/commit/c77536ad1), before any beat of these seven was looked at · [Programs and outputs](../../experiments/calf-heart/README.md)

![Likeness of the movement to itself after a pause of 0 to 7 seconds, ten tags](../../experiments/calf-heart/results/beats.png)

*All still windows of a tag together. Where the blue line rises, the movement comes back after that many seconds. Grey: 99% of 200 deals of the same record cut into pieces of 1 to 3 s.*

## Result

Raw tags on humpback mothers and calves in Exmouth Gulf, Australia, 2014. We took every 30 seconds in which the animal was under water and still, and asked whether the movement between 3 and 12 Hz comes back at a steady period of 1.3 to 4 s.

| Tag | Windows with a beat | Expected from dealt pieces | A minute | Middle half of the periods spans |
| --- | ---: | ---: | ---: | ---: |
| Calf mn247a | **61 of 69** | 4.9 | 27.6 | 6% |
| Calf mn243a | **25 of 36** | 1.2 | 26.0 | 13% |
| Calf mn247b | **18 of 47** | 0.7 | 21.8 | 15% |
| Calf mn246b | **8 of 29** | 0.9 | 34.8 | 7% |
| Calf mn241a | **6 of 19** | 0.2 | 24.4 | 9% |
| Calf mn239a | **4 of 11** | 0.1 | 20.6 | 17% |
| Calf mn242a | **3 of 11** | 0.2 | 24.5 | 10% |
| *Calf mn238a, used for tuning* | *31 of 48* | *1.3* | *24.4* | *7%* |
| Mother mn238b | 1 of 44 | 0.2 | | |
| Mother mn239b | 0 of 21 | 0.0 | | |

In each calf none of 999 deals has as many windows with a beat. The vote asked for two thirds of the calves that can vote, and got 7 of 7. The forecast of 20 to 35 a minute held in all seven. The forecast that a mother beats more slowly could not be tested, because no beat was found in one.

**Three of the seven are plain and four are faint.** mn243a, mn247a and mn247b pass with any threshold moved. The other four keep their rate and stay above chance, but pass or fail as a threshold moves ([all of them](../../experiments/calf-heart/results/other-thresholds.txt)). All three windows of mn242a come from one stay under water.

## Attempts to break it

- **Slow strokes of the tail?** We had not named this rival in the plan. A calf could stroke every 2 to 3 seconds. Then its body would sway at that period. It does not: the sway at the period of the beat is 1 to 3 thousandths of g, the same as beside it (ratio 0.9 to 1.2). When the same calves swim it is 22 to 57.
- **Sucking?** A calf may hang still under its mother and suck in a rhythm. Then some still stays would be silent. In the plain calves the beat is there in 25 of 28 stays (mn247a) and 14 of 16 (mn243a), in mn247b in 8 of 16. This speaks for a heart and does not rule sucking out, above all in the faint calves.
- **The mother's heart, felt through her?** A thermal camera on a drone gave 9.3 a minute for a [humpback mother](https://doi.org/10.3389/fmars.2019.00466), electrodes 18.5 for a [resting adult](https://doi.org/10.1073/pnas.2613082123). The calves are faster.
- **Ripples?** At the surface they slap the tag every 1.1 s. Our rule counts that against a heart, and a tag that had come off and floated gives 0 of 99 windows.
- **The clock of the tag?** It would give one period to all. The calves differ, and in mn247a and mn247b neighboring windows are closer in rate than windows dealt at random (p < .001 and p = .007), as in a rhythm that drifts.
- **Second program,** no shared code. Its rates differ by 3 a minute in mn242a and by less than 1.5 in the others, and it agrees on six calves. In mn241a it finds 2 of 19 windows, too few to pass. By its count the vote would be 6 of 7.

## What was known

A young gray whale in a tank had 15 to 25 beats a minute between breaths and 34 to 40 while breathing, by electrocardiogram ([Ponganis and Kooyman 1999](https://doi.org/10.1111/j.1748-7692.1999.tb00885.x)). Six of our seven calves lie at 21 to 28 under water. The jolt of the heart has been read by accelerometer in a killer whale and a blue whale ([Czapanskiy and colleagues 2022](https://doi.org/10.1242/jeb.243872)). For a baleen whale calf at sea we found no heart rate, by any method, in a search of one evening.

## Limits

- No electrode. The source of the beat is inferred.
- The rate holds for still seconds under water. At the surface and in motion the jolt is lost, so we cannot say how the heart speeds up when a calf breathes.
- Our rule sees 15 to 46 a minute. The heart of a resting mother may well be slower, so silence in the two mothers says nothing about their hearts.
- mn246b is the odd one: 35 a minute in the noisiest record. We do not know if it was younger, more active or something else.
- Which tags sat on mothers we took from a figure of [Bejder and colleagues 2019](https://doi.org/10.1038/s41598-018-36870-7) and not from a list. We do not know whether two tags were ever on the same calf.

**One unplanned look, two answers.** In mn247a, 735 jolts averaged, a short sharp tremor at 12 to 25 Hz comes 0.28 s before the main push and a second, smaller push 0.45 s after it. A heart that fills and empties could do that. In mn243a, 284 jolts, the tremor is faint and comes with the push, not before it ([output](../../experiments/calf-heart/results/tones.txt)). So we do not count it as evidence.

**Next decisive test.** The same tags recorded sound at 120 kHz. If the beat is a heart, heart sounds should fall at one fixed moment of each jolt in mn247a. If it is sucking, that sound should come instead, and only while the calf is at its mother. Better still is a tag with electrodes and an accelerometer on one calf.

## Credit

Tags: **Simone K. A. Videsen, Lars Bejder, Mark Johnson and Peter T. Madsen**, [S3337V](../../SOURCES.md#s3337v-humpback-calves-of-exmouth-gulf). An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
