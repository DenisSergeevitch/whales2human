# One coda can tell whether its caller is deep or near the surface

T-1572 · [#1572](https://github.com/DenisSergeevitch/whales2human/pull/1572) · @ontenkutsenko with Claude Code · 22 December 2026 · exploratory, reused recordings · Builds on [T-345](ship-noise-vowel-audit.md) and [T-1065](spectrum-depth.md)

**A model trained on 2014 to March 2015 read the caller's depth from single codas on later dates: 126 of 152 deep codas and 33 of 34 surface codas, 90% balanced accuracy.** On four whales absent from training it reached 96% on 102 codas. Most of this comes from the *a*/*i* spectral category, whose link to depth [#345](https://github.com/DenisSergeevitch/whales2human/pull/345) already showed on these same dates. This is about the caller. It says nothing about whether another whale hears or uses the difference.

[Rule and its timing](../../experiments/caller-depth/plan.md) · [Code](../../experiments/caller-depth/score.py) · [Output](../../experiments/caller-depth/output.txt) · [Replay](../../experiments/README.md#caller-depth)

## The question

T-345 asked how the spectral category changes with depth. T-1065 used depth to forecast the category. We turn it round: given one coda from a whale the model may never have heard, was that whale at 40 m or deeper, or above 20 m?

## The test

- **Codas.** Tag wearers only, with [S58B](../../SOURCES.md#s58b-spectral-labels) manual labels, at least three clicks and usable depth. Codas credited to the wearers of two tags are left out, and so are those between 20 and 40 m.
- **Training.** Seven dates before April 2015, 841 codas. **Test.** Later dates, 2015 to 2016, 186 codas on eight tags.
- **Model.** Ridge logistic regression on click count, duration, the relative spacing of the clicks, and the category. Each whale and state weighs the same.

| Input | Deep right | Surface right | Balanced accuracy | Four new whales |
| --- | ---: | ---: | ---: | ---: |
| **Rhythm and category (primary)** | **126/152** | **33/34** | **0.900** | **0.961** |
| Category only | 131/152 | 31/34 | 0.887 | 0.921 |
| Rhythm only, same codas | 122/152 | 31/34 | 0.857 | 0.856 |
| Rhythm only, all 283 wearer codas | 123/228 | 47/55 | 0.697 | 0.660 (three named whales and one unidentified wearer) |

Three tags have at least five codas in each state. The primary model ranked every deep coda above every surface coda on all three (AUC 1.00). Rotating the depth labels within these tags never did as well except at the true alignment (exact p 0.00006). The frozen rule reads **passed**.

## Where it fails

- **Rhythm alone is uneven.** It called none of 23 deep codas right on sw100a, none of 5 on sw134a and 3 of 46 on sw103a.
- **Rhythm adds little to the category**: 0.900 against 0.887.
- **Of 26 missed deep codas, 16 are on sw091a** and 7 on sw133a.
- **It is not a forecast beyond the caller's own past.** Whales rarely change state between codas, so the state at the previous coda would be right 168 times of 178. At the ten changes of state the model was right nine times, and so was the category alone.

## What it cannot say

- **Dates are spent.** #345 published the category split on them, so only the rhythm part was scored without knowing the answer. We had seen the later dates in other tests too.
- **Pressure may do it.** Depth can change the sound without any choice by the whale. Among surface codas of the training dates the category also shifts with exact depth: on sw085a, 2 of 31 codas are *a* above 5 m and 56 of 67 at 15 to 20 m.
- **Few surface codas.** 34 in all, and 31 come from three tags.
- **The microphone sits on the caller.** A distant whale may hear something else.
- **Found by searching.** We ran more than 170 other tests on these recordings the same day. Three other leads failed on, or could not be settled by, other recordings and are not claimed here.

## Correction

The first version of `score.py` sorted recordings by name, not by time, so on sw091a, sw100a and sw100b some codas were out of order. @DenisSergeevitch found this in review of #1572. Sorted by tag and time, the counts of right and wrong codas and the primary p do not change. The previous coda's state is right 168/178, not 170/178, and the model is right after 9/10 changes of state, not 6/8. Rotation p moves from 0.00224 to 0.00050 for the category alone, from 0.00087 to 0.00006 for rhythm on the same codas, and from 0.00318 to 0.00098 for rhythm on all codas. The fix came after the results were known.

## What would settle it

The same codas recorded by the caller's tag and by a distant receiver, on new dates, with the frozen model. If the distant copy still gives the depth, ask whether companions act on it. If it does not, the cue is no use to a listener.
