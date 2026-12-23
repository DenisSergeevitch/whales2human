# Plan · Do wrong labels explain the silence after another whale's coda?

T-1232 · Frozen before the real recordings are compared with the simulated ones · Scorer: [miscredit.py](miscredit.py) · Parents: [T-465](../theories/current/own-cycle.md), [T-516](../theories/current/may-own-cycle.md), [T-929](../theories/current/catch-up.md), [T-1132](../theories/current/own-cycle-recount.md)

## Question

After another whale's coda ends, a whale with a tag starts fewer codas for two seconds than its own rhythm predicts. This possible sign of a reaction has been tested often and is not settled. T-465 calls its own result not robust: the hazard ratio goes from 0.78 to 0.946 without codas near the wearer's pulse interval.

One explanation would be trivial. **Some codas labelled "another whale" may be the wearer's own.** A whale pauses after its own coda, so every such mistake fakes a silence. Two things are missing:

1. How many mistakes would it take?
2. What does the measure give if no whale responds? The earlier pages compare it with 1. But whales call more in the same minutes, so 1 may be the wrong reference.

This is exploratory. It reuses recordings that have been used many times, and it moves no progress-bar check.

## Idea

Nine in ten of the wearer's own codas have a pulse interval within 0.10 ms of its usual one ([#71](https://github.com/DenisSergeevitch/whales2human/pull/71)'s rule). A coda of another whale is **near** if its interval is that close, and **far** if not. So a wrong label is nearly always near.

- **If wrong labels are the reason,** the silence follows near codas, and hardly any follows far ones.
- **If the whale holds back after every coda,** it follows both alike.

## Recordings and measure

The two sets of tags of T-929, loaded with its unchanged code and read separately:

| Set | Silences | Starts | Near codas | Far codas | Wearer's own codas that look far |
| --- | ---: | ---: | ---: | ---: | ---: |
| S19A, 2014–2016 | 1,002 | 959 | 843 | 1,498 | 136 of 1,423 |
| S04, 2018 | 244 | 234 | 99 | 142 | 34 of 274 |

One model gives three hazard ratios for the wearer's next start, at equal time since its own last coda: within 2 s after the end of a **near** coda, within 2 s after the end of a **far** coda, and **joining**, within 1 s after any other coda begins. It is T-465's model with the silence split in two and joining added. A coda without a pulse interval counts as near. The usual interval leaves out the coda's own bout (S19A) or clip (S04).

## Simulated recordings

Every coda of the wearer stays where it is. The other voices of each bout move together by 3 to 10 s, either way. So rhythms and bouts stay real, but nobody responds. Then:

1. **Joining.** Before 0, 15, 30 or 45% of the wearer's codas, the closest coda of another whale is made to begin, by less than 1 s.
2. **Either wrong labels.** 0 to 30% of the labels "another whale", in 11 steps, go to random codas that are really the wearer's. Each keeps its own pulse interval and takes the place of a near or far coda like itself, so both numbers stay. At most half of a tag's wearer codas. 400 recordings per combination.
3. **Or holding back.** The wearer makes only 100 to 40% of its starts within 2 s of an end, in 7 steps, after near and far codas alike. The other starts are lost, or come back 2 to 4 s after that end. 200 recordings per combination.

## Readings, fixed now

**Primary, for each set.** Compare the real recordings with the simulated ones that resemble them.

- **p of wrong labels.** Of all recordings with wrong labels, take the one in forty most like the real ones after near codas and in joining. p is how often their silence after *far* codas is as deep as the real one.
- **p of holding back.** Of all recordings with holding back, take the one in forty most like the real ones after far codas and in joining. p is how often their silence after *near* codas is as deep as the real one.

| p of wrong labels | p of holding back | Reading |
| ---: | ---: | --- |
| > 0.05 | > 0.05 | not separable |
| > 0.05 | ≤ 0.05 | only wrong labels fit |
| ≤ 0.05 | > 0.05 | only holding back fits |
| ≤ 0.05 | ≤ 0.05 | neither fits |

"Only wrong labels fit" does not prove wrong labels. A whale that holds back only after whales of its own size would leave the same trace. Fisher's combination tells whether one explanation can hold in both sets. If the two sets give opposite readings, we say so and draw no joint conclusion.

**How many would it take?** The share of wrong labels at which half of the simulated recordings, and one in twenty, reach the published silence. Also with mistakes in runs of three. Two numbers, no reading.

**Can there be so many?** Two codas of the wearer never overlap. So wrong labels lower the overlap of near codas with the wearer more than that of far ones. If real near and far companions overlap it equally often, the two rates give the share of wrong labels, with a 97.5% limit (bouts redrawn). At that limit, how often do simulated recordings reach the published silence? At most 2.5%: **too few**. At least 10%: **enough**. Between: **near tie**.

**Without a reading:** the primary p if 25, 50 or 75% of the wrong labels looked far, and everything again with 0.30 ms instead of 0.10 (T-1132's distance).

## Error rates

From the [gate](miscredit-checks.md), 200 simulated recordings each, with 15 and 30% joining:

| True in the simulated recordings | Reading | S19A | S04 | Together |
| --- | --- | ---: | ---: | ---: |
| 10 or 20% wrong labels | only wrong labels fit | 85–98% | 17–48% | 77–97% |
| 10 or 20% wrong labels | only holding back fits | 0–3% | 4–5% | 0–3% |
| 10 or 20% wrong labels | not separable | 0–9% | 47–80% | 0–19% |
| 10 or 20% wrong labels | neither fits | 2–7% | 0–1% | 1–3% |
| Holding back, 60 or 70% of the starts made | only holding back fits | 85–96% | 34–69% | 88–98% |
| Holding back, 60 or 70% of the starts made | only wrong labels fit | 0–3% | 3–6% | 0–3% |
| Holding back, 60 or 70% of the starts made | not separable | 0–10% | 24–63% | 0–9% |
| Holding back, 60 or 70% of the starts made | neither fits | 1–6% | 0–1% | 1–5% |

So S19A can settle the question and S04 alone hardly can.

## What we already knew

- **Published silences.** S19A 0.776 and S04 0.676 ([#929](https://github.com/DenisSergeevitch/whales2human/pull/929)). With near codas removed or alone: T-465 has 0.946 and 0.546 on S19A, T-516 has 0.551 and 1.032 on S04. So the sets point in opposite directions. The primary readings are partly predictable from this. New is the comparison with recordings in which nobody responds.
- **Published overlaps.** On S19A 250 of 791 near and 418 of 1,507 far codas overlap a wearer coda. On S04 93 of 241 codas do.
- **From review.** @DenisSergeevitch's own estimate for S19A: half of the recordings reach the silence at about 13% wrong labels, one in twenty at about 5.9%, and the cap is about 5.9% too.
- **Not computed before this plan:** the three hazard ratios of the real recordings in this model, and their place among the simulated ones.

## Limits known in advance

- **Mistakes are random here.** Real ones may cluster in loud or crowded moments.
- **Pulse intervals of wrong labels may be worse measured** than those of the wearer's other codas. Then more of them look far. That is why we vary their share.
- **The opposite mistake,** another whale's coda credited to the wearer, is not simulated.
- **Not who adjusts.** Another whale that times its codas to the wearer's rhythm would leave the same trace as a wearer that holds back.

## Changed since the first version

The [first version](https://github.com/lemonleks/whales2human/blob/22f196905/experiments/miscredit-plan.md) (10:12 UTC, 22 December 2026) compared the silence and the excess at 2 to 4 s. @DenisSergeevitch [reviewed it](https://github.com/DenisSergeevitch/whales2human/pull/1232#pullrequestreview-6457909807) before anything real was scored. This version answers his three points:

1. **The old comparison hardly separated the accounts.** He read "can fake it" in 72 of 100 recordings with lost starts and in 100 of 100 with returning ones. Our own [trial with the wearer's clock](https://github.com/lemonleks/whales2human/blob/345138fee/experiments/miscredit.py) did little better. We replaced it with near against far codas, added the returning starts, and print the error rates. Its outcome is called "not separable".
2. **The cap assumed that every wrong label is near.** It now uses the wearer's own share of far-looking codas, and a near tie is defined.
3. **"The best supported sign so far"** is gone. T-465's own doubt stands at the top.

## Checks

`--gate` reproduces the two published hazard ratios and prints the simulated recordings. A separate agent recounts from this plan without reading the scorer. The scored run happens once, on GitHub's machine, from the pushed commit.

## Later addition: direction of the near codas

*Written on 22 December 2026 after the scored run had given "only wrong labels fit" for S19A, and before the direction of any near coda was looked at. It changes no reading above.*

Two explanations are left for S19A: wrong labels, or a whale that holds back only after whales of its own size. One tag can tell them apart. sw061b (2 March 2015) supplies 378 of the 959 starts and shows the same pattern alone (0.63 after near codas, 0.96 after far ones). The first 218 of its codas have public stereo audio. [T-914](../theories/current/stereo-caller-label.md) measured the direction of each from the delay between the tag's two hydrophones. [miscredit_direction.py](miscredit_direction.py) uses its code unchanged.

- **Which codas.** 43 of the 218 are near codas. 28 of them overlap a coda of the wearer, so they cannot be its own. Only those at least 1 s away from any wearer coda can be. The wearer's own codas are closer than that in 0.5% of cases.
- **Same direction:** the delay differs by at most 4 µs (T-914's cut) from the closest wearer coda in time.
- **How sharp is it?** Looked at beforehand: consecutive codas of the wearer agree this well in 96% of cases up to 5 s apart and in 92% from 5 to 10 s. Far codas 2 s or more from the wearer do in 2 of 27.
- **Estimate.** From the matches among the near codas, and the rates of the wearer's codas and of far codas at least 1 s away, with 95% limits for the number of wrong labels among the 43.
- **Needed.** 11% wrong labels among all codas (half of the simulated recordings reach the published silence) are 28% of the near ones, here 11.9 of 43. 5% (one in twenty) are 12.6%, here 5.4.
- **Reading.** Upper limit below 5.4: **too few wrong labels here**. Lower limit at least 5.4: **enough wrong labels here**. Otherwise **undecided**.

It is one whale in two hours, with more overlapping codas than usual. So it can tell what the near codas are there, not on the other tags.

**Correction to the plan above.** "The earlier pages compare it with 1" is not true of all. [T-1132](../theories/current/own-cycle-recount.md) and [T-1059](../theories/failed/audio-caller-check.md) had printed medians from 1.06 to 1.16 without a response.

**Correction to the scorer after the scored run.** It compared exact pulse intervals with 0.10 and 0.30 as floating-point numbers. 0.30 is then slightly too small, and codas exactly 0.30 ms away counted as far. The limits are now exact. Nothing changes for 0.10 ms.
