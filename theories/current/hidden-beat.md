# T-1315 · Are the codas that sound like the wearer really its own?

@lemonleks with omp (Claude Opus 5.6) · [#1315](https://github.com/DenisSergeevitch/whales2human/pull/1315) · 22 December 2026 · Exploratory, on reused recordings · Follows [T-1232](wrong-labels.md) · [Plan, frozen before scoring](../../experiments/hidden-beat-plan.md) · [Recorded outputs](../../experiments/hidden-beat-checks.md) · [Replay](../../experiments/README.md#hidden-beat)

*The whole question on one page: [The pause after another whale's coda](pause-summary.md).*

A **coda** is a short pattern of clicks. In the 2014–2016 recordings, a whale that carries a recorder (the **wearer**) starts fewer codas for two seconds after certain codas labelled "another whale". They are the ones whose pulse interval matches its own, and so probably its size. We call them **near** and the others **far**. [T-1232](wrong-labels.md) left two explanations. Near codas could often be the wearer's own, with a wrong label. Then the silence is just the pause it makes after any coda of its own. Or the wearer holds back after whales of its own size.

**Scattered wrong labels are not the main reason.** A whale repeats its codas at a steady pace. So a wrongly labelled one would sit on the wearer's beat. When we hide the wearer's own codas one by one, 60% do. Of the near codas only **5 of 207 (2.4%)** do, as few as of far codas (2.9%). With enough wrong labels for this silence it would be about 17%. Simulations with as few on the beat as here almost never show such a silence (p = 0.002, about 2 in 1,000).

**Mistakes in a row fit badly too.** Two hidden codas side by side escape that count. A second count, added after the result, finds them. It shows near codas as often as far ones (15.5 and 15.0%). With enough wrong labels, single or in a row, near codas would lead by about 8 points. Only 3 of 1,200 such simulations show so small a gap.

**So in 2014–2016 the silence probably follows real codas of other whales.** That does not make it a reply. The other whale could just as well time its codas to the wearer, or both could follow something else.

![Three panels. Each dot is a coda, placed by the time since the wearer's last coda and the time to its next, in beats. The wearer's own codas, hidden in turn, crowd where both times are about one beat. Codas of other whales, unlike or like the wearer, lie mostly on a diagonal inside a single beat and almost never on that spot.](../../experiments/hidden-beat.svg)

Each dot is one coda of 2014–2016. A beat is the wearer's usual interval at that moment. Yellow means on the beat. Dots on the border lie further out.

## How it works

- **The beat.** The median of the wearer's three intervals before and three after, without the one in question. Half of its intervals lie within 10% of it.
- **On the beat.** A coda counts if the wearer's last coda came 3/4 to 4/3 of a beat earlier and its next one comes as much later. We chose this window on hidden and far codas alone.
- **Simulations.** We moved the other whales by 3 to 10 s, so that nobody responds. Then we planted either wrong labels or a wearer that holds back after near codas only. The real recordings are compared with the simulated ones most like them. For 2014–2016 this names the planted cause in 89 to 100% of cases and the wrong one in at most 4%. With other whales on the beat as often as in reality, it still names holding back in 71 to 82%.
- **The reading.** We fixed beforehand which result means what. The table calls this the reading.

## Results

| | 2014–2016 ([S19A](../../SOURCES.md#s19a-retagged-deployment)) | 2018 ([S04](../../SOURCES.md#s04-may-recordings)) |
| --- | ---: | ---: |
| **Near codas on the beat,** of those between two codas of the wearer | **5 of 207 (2.4%)** | 1 of 38 (2.6%) |
| Far codas on the beat | 15 of 525 (2.9%) | 3 of 41 (7.3%) |
| The wearer's own codas, hidden in turn | 672 of 1,128 (60%) | 92 of 214 (43%) |
| Its starts within 2 s after near codas, as a share of what its own rhythm predicts | **0.58** | 0.79 |
| The same if labels are wrong and as few codas sit on the beat | 1.16 (0.90–1.46), **p = 0.002** | 0.90 (0.53–1.32), p = 0.31 |
| Near codas on the beat if the wearer holds back after them, with the same silence | 3.6% (1.9–5.4), p = 0.86 | 5.9% (2.0–11.6), p = 0.81 |
| **Reading by the frozen rule** | **only holding back fits** | not separable |
| *Added after scoring, for mistakes in a row* | | |
| Near and far codas one beat from both neighbours | 32 of 207 (15.5%) and 79 of 525 (15.0%) | 6 of 38 (15.8%) and 3 of 41 (7.3%) |
| Near minus far, in points | 0.4 | 8.5 |
| The same with enough wrong labels, single, in pairs or in threes | 8 (4 to 13) | 10 (−1 to 23) |

**The reading covers only scattered mistakes.** The simulated wrong labels fall at random, and the frozen count does not see two in a row. The rows below it do, but we added them after the result. The 2018 recordings have too few such codas to tell.

**These 207 codas carry the silence themselves.** After them alone the wearer's starts are at 0.70. Without any response it would be 1.36 (1.05–1.67), and none of 400 simulations goes as low. That value is above 1 because we only count codas that the wearer's next coda follows in the same bout.

## How solid is it?

**We looked for wrong labels wherever this count cannot see them.** These checks came after the result.

- **Mistakes in a row.** Two hidden codas side by side leave a gap of three beats, which our count misses. So we counted near codas that are one beat away from both neighbours, with the wearer's and the near codas taken together, and did the same for far codas.
  - By the frozen rule this count is borderline. It rejects wrong labels in pairs (p = 0.023) and in threes (0.018), but not single ones (0.14). @DenisSergeevitch gets about 0.03 and 0.18 with his own code.
  - The rule is weak here because real whales keep a more regular order than simulated ones. Without wrong labels, simulations put 11% of near and 12% of far codas in line. We see 15% of both.
  - So we compared near with far codas. With 8% wrong labels, which single mistakes need for this silence, near codas lead by 8 points. In a row they would need even more. We see 0.4 points. This takes for granted that real companions of both kinds stand in line equally often.
- **The ends of a bout.** The wearer's last coda has no next one to check. At 38 ends of its bouts we looked at the first near coda beyond. In 10 (26%) it is one beat away. Simulations give 23% without wrong labels and 37 to 38% with enough of them. Of these, 54 of 1,200 go as low. In 2018 it is 6 of 9, more than in almost all simulations with or without wrong labels (27 to 33%). Nine cases are too few to say why.
- **The rest.** Of all 843 near codas 262 overlap one of the wearer's, so they are other whales. 220 lie in bouts without the wearer and cannot touch this silence.
- **Other whales on the beat by habit.** Our simulations put 1.6% of far codas there, the recordings 2.9%. @DenisSergeevitch [pointed out](https://github.com/DenisSergeevitch/whales2human/pull/1315#pullrequestreview-6460032474) before the result was opened that a real response could then be misread. With 2.9% of far codas on the beat and a wearer that holds back, simulations read "only holding back fits" in 71 to 82% of cases, "neither fits" in 17 to 27%, "only wrong labels fit" in 0 to 8% and "not separable" in 0 to 2%. So "neither fits" would not have shown that both causes act together. We got the first reading.
- **One whale, other choices.** 133 of the 207 codas come from one tag, sw061b. Without it 1 of 74 is on the beat, and the reading stays (recount). It also stays with a narrower or a wider window. The least favourable choice takes only codas that are alone between two of the wearer's. Then 4 of 66 near codas are on the beat, and the reading stays, but less clearly (p = 0.02).

**What could still hide:**

- **Irregular codas.** 40% of the wearer's own codas do not sit on the beat when hidden. If only such codas had wrong labels, this test would miss them.
- **A few wrong labels are likely.** On sw061b, T-1232 found six near codas from the wearer's direction, in two or three runs. So mistakes in a row are a realistic case. Two of the six stand where two hidden codas in a row would. The other four do not lie between two of its codas, so this test cannot judge them. T-1232 left open whether so many could be enough.
- **Missing codas.** If annotators more often left out a coda of the wearer just after a similar one, we would see the same silence. This test cannot see that.

## What this changes

- **T-1232 leaned towards wrong labels for 2014–2016.** It could only exclude a wearer that holds back after *every* coda. This test looks at the codas themselves. It speaks against wrong labels as the main reason, scattered or in a row.
- **What remains is a silence after codas like the wearer's own.** Simulations without any response give 1.17 (0.90–1.49) where we see 0.58. Why only these whales? They could be its closest companions, or simply the nearest and loudest ones. The labels do not say who they are. And for sw061b [#748](https://github.com/DenisSergeevitch/whales2human/pull/748) finds 22.5% of other whales' intervals wrong. So these are codas that *look like* those of a whale of its own size.
- **It is not shown who adjusts.** Nor that the codas mean anything.
- **An independent recount** from the plan gives the same counts and the same readings ([outputs](../../experiments/hidden-beat-checks.md#independent-recount)).

## Next test

**Two tagged whales of similar size that call together.** Each one's codas are then known from its own tag, so nobody has to guess who called. If a wearer starts less often after the codas of such a partner than after those of other whales, the silence is real and belongs to a pair.
