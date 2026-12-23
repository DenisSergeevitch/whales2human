# Plan · Do near codas sit on the wearer's own beat?

T-1315 · Frozen before the near codas are looked at · Scorer: [hidden_beat.py](hidden_beat.py), on top of [miscredit.py](miscredit.py) · Parent: [T-1232](../theories/current/wrong-labels.md)

## Question

After another whale's coda, whales with a tag start fewer codas for two seconds. In the 2014–2016 recordings this silence follows only **near** codas: those labelled "another whale" whose pulse interval matches the wearer's own. [T-1232](../theories/current/wrong-labels.md) left two explanations. Either some near codas are really the wearer's, so the silence is its own pause. Or the wearer holds back after whales of its own size.

**The wearer's rhythm can tell them apart, without audio.** A tagged whale repeats its codas at a steady pace. If one of them carries the wrong label, it still sits on the wearer's beat: one usual interval after the wearer's last coda and one before its next. A coda of another whale has no reason to fall there.

Exploratory: the recordings have been used many times. No progress-bar check moves.

## Measure

- **Usual interval.** The median of the wearer's three intervals before and three after, from start to start, within the bout. At least three must exist. The interval in question is left out.
- **Clear coda.** Labelled another whale, begins after the end of one wearer coda and ends before the start of the next, where the usual interval is known.
- **On the beat.** Both the time since the wearer's last start and the time to its next start are between 3/4 and 4/3 of the usual interval.
- **Result.** The share of clear near codas on the beat.

We chose the window on hidden and far codas alone:

| | S19A, 2014–2016 | S04, 2018 |
| --- | ---: | ---: |
| The wearer's own codas, each hidden in turn, on the beat | 672 of 1,128 (60%) | 92 of 214 (43%) |
| Clear far codas on the beat | 15 of 525 (2.9%) | 3 of 41 (7.3%) |
| Clear near codas, not looked at | 207 | 38 |

**S19A decides.** S04 is reported by the same rules but is too small.

## Simulated recordings

T-1232's code, unchanged. The wearer's codas stay, the other voices of a bout move together by 3 to 10 s, and other codas are made to begin just before 0, 15, 30 or 45% of the wearer's. Then one of the two:

1. **Wrong labels.** 0 to 30% of the labels "another whale", in 11 steps, go to codas that are really the wearer's. 400 recordings per combination.
2. **Holding back after near codas only.** The wearer makes 100 to 20% of its starts within 2 s of the end of a near coda, in 6 steps. The other starts are lost, or come back 2 to 4 s after that end. 200 per combination.

A whale that skips its turn also leaves a double gap with that coda inside. That is why the second explanation is judged by the same measure.

## Reading, fixed now

As in T-1232, we compare the real recordings with the simulated ones most like them, one in forty.

- **p of wrong labels.** Among recordings with wrong labels that put as many near codas on the beat (and have as much joining), how often is the silence after near codas as deep as the real one?
- **p of holding back.** Among recordings with holding back after near codas that have as deep a silence (and as much joining), how often are as many near codas on the beat?

| p of wrong labels | p of holding back | Reading |
| ---: | ---: | --- |
| > 0.05 | > 0.05 | not separable |
| > 0.05 | ≤ 0.05 | only wrong labels fit |
| ≤ 0.05 | > 0.05 | only holding back fits |
| ≤ 0.05 | ≤ 0.05 | neither fits: both together, or something else |

Without a reading we also print which share of the 207 codas is the wearer's, if its hidden codas (60%) and far codas (2.9%) are the measure, and the share of wrong labels in the matching simulated recordings.

## Error rates

From the [gate](hidden-beat-checks.md), 200 new simulated recordings per case, with 31 and 39% joining (between the steps above):

| True in the simulated recordings | Reading | S19A | S04 |
| --- | --- | ---: | ---: |
| 5 to 20% wrong labels | only wrong labels fit | 93–100% | 38–65% |
| 5 to 20% wrong labels | only holding back fits | 0% | 1–5% |
| 5 to 20% wrong labels | not separable | 0% | 29–61% |
| 5 to 20% wrong labels | neither fits | 0–7% | 0–5% |
| Holding back after near codas, 35 to 65% of the starts made | only holding back fits | 89–99% | 28–89% |
| Holding back after near codas, 35 to 65% of the starts made | only wrong labels fit | 0–4% | 3–6% |
| Holding back after near codas, 35 to 65% of the starts made | not separable | 0–4% | 9–68% |
| Holding back after near codas, 35 to 65% of the starts made | neither fits | 1–9% | 0–5% |
| 5% wrong labels and 65% of the starts made | only wrong labels fit | 71–97% | 32–33% |
| 5% wrong labels and 65% of the starts made | only holding back fits | 0% | 18–27% |
| 5% wrong labels and 65% of the starts made | not separable | 0% | 39–48% |
| 5% wrong labels and 65% of the starts made | neither fits | 3–28% | 1% |

So S19A can decide between the two. But a mixture of both mostly reads as "only wrong labels fit". That reading does not exclude a response on top.

## What we already knew

- T-1232: hazard ratios 0.58 after near and 0.93 after far codas on S19A, 0.79 and 0.64 on S04.
- T-1232: on one tag of S19A (sw061b) 6 of 11 near codas come from the wearer's direction. Two of them, lines 105 and 106, stand where the wearer's next codas would be. That gave the idea for this test. They are among the 207.
- Not known: the timing of any other near coda.

## Limits known in advance

- **A companion that takes over the wearer's beat** would look like the wearer. Far codas do not do it (2.9%). *Added later: 2.9% is more than the simulated 1.4 to 1.6%, see the [amendment](#amendment-22-december-2026).*
- **It covers codas between two wearer codas with a known beat.** Those are 207 of 843 near codas on S19A. The simulated recordings treat the others alike.
- **Wrong labels are random in the simulated recordings.**

## Checks

A separate agent recounts from this plan without reading the scorer. The scored run happens once, on GitHub's machine, from the pushed commit.

## Amendment, 22 December 2026

*Written while the scored run was computing (started 12:32:27 UTC from the frozen commit), before its output was opened. The readings stay.*

@DenisSergeevitch [found in review](https://github.com/DenisSergeevitch/whales2human/pull/1315#pullrequestreview-6460032474) that the simulated recordings put too few other whales on the wearer's beat: about 1.4% of far codas, against 2.9% in the real ones. Real companions may fall into the wearer's double gaps more often than chance. Then a wearer that holds back is misread as "only wrong labels fit" more often than the table above says.

So we add simulated recordings with such companions. In a share of the wearer's double gaps (1.5 to 8/3 usual intervals), the closest coda of another whale, near or far alike, is moved onto the beat. The share is chosen so that 1.7 to 4.7% of far codas sit there, the range that 15 of 525 allows. The wearer then holds back after near codas, making 65, 50 or 35% of its starts. We print the simulated share of far codas on the beat and how often each reading comes out. These rates will stand next to the reading.

## Added after scoring, 22 December 2026

*These checks were chosen with the result known. They cannot change the frozen reading.*

- **Mistakes in a row.** The frozen count misses two hidden codas side by side. A second count takes the neighbours of a coda from the wearer's codas and the codas of its own kind together. The same rule is applied to it, with wrong labels in runs of one, two and three. (Code pushed at 13:12:29 and 13:13:46 UTC, before it was run.)
- **The ends of the wearer's bouts.** Is the first near coda beyond the wearer's last or first one just one beat away? (Pushed at 13:16:01 UTC, before it was run.)
- **Yardsticks.** An internal review found that both checks were shown without saying what wrong labels would do to them. So we simulate recordings without wrong labels, recordings with as many as the silence needs (8% on S19A, 4% on S04) in runs of one, two and three, and a wearer that holds back after near codas. For each we print near and far codas in line, their difference, the ends of the bouts, and the wearer's starts after only those near codas that the frozen count looks at. A check speaks against wrong labels only if recordings with them rarely look like the real ones. (Pushed before it was run.)
