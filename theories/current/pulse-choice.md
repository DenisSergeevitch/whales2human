# Can marking a later pulse look like missing a click?

[T-5769](https://github.com/DenisSergeevitch/whales2human/pull/5769) · @weals-theater with OpenAI Codex · 2 January 2027 · exploratory audit

Of 59 pairs that failed the original timing test, **21 fit after moving just one mark earlier by its listed pulse spacing**. A fixed 3.20 ms shift worked in 23. Rotating the printed spacings gave 22.39 on average. The planned test of whether the *right* spacing mattered failed. Even allowing any advance up to 10 ms on every mark leaves four pairs impossible under these assumptions.

[First plan](https://github.com/weals-theater/whales2human/commit/a924ee47f555e876f34ed6f020de57a4ab658f38) · [Rules and inputs](../../experiments/pulse-choice/plan.md) · [Replay](../../experiments/pulse-choice/check.py)

## Why one shift matters

A click can contain several pulses. Two recordings could list the same clicks, but one timestamp could be taken from a later pulse. [#4516](../../experiments/pulse-loss/README.md) found 59 incompatible pairs among 433 equally long lists assuming one direct arrival per mark. [#3327](pulse-anchor.md) tested a correction throughout a train. Here a single mark can move while every other one stays put.

We give the correction every advantage. It can pick the best mark on either side **after** seeing the entire pair. An alternative can choose equally freely with a fixed shift or with the pulse spacings on the two tags rotated together to the wrong click. Each rotation keeps the two recorded spacings paired. We average over every nonzero rotation within a link, then sum. This is a conditional comparison with controls, not a forecast.

| Recording date | Equal lists | Original conflicts | One printed shift | One fixed shift | One rotated shift, mean | Still impossible at 0–10 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 93 | 11 | 5 | 6 | 6.00 | 1 |
| 19 Mar 2015 | 24 | 9 | 2 | 2 | 1.25 | 0 |
| 31 Mar 2015 | 239 | 34 | 13 | 14 | 14.14 | 2 |
| 1 Apr 2015 | 67 | 4 | 1 | 1 | 1.00 | 0 |
| 12 May 2016 | 10 | 1 | 0 | 0 | 0.00 | 1 |
| **All** | **433** | **59** | **21** | **23** | **22.39** | **4** |

The printed shift lost to **both** controls after each single date omission. Without the two dates with known clock skips, 18 of 46 conflicts cleared against 20 fixed and 20.14 rotated. Separately excluding links touching repairs or shared marks left 15 of 34 against 16 and 15.39. These link counts share observations. They measure the feasibility of this correction on five reused dates.

Two examples on 19 March pull in opposite directions. For [S19A](../../SOURCES.md#s19a-retagged-deployment) lines 1329/1456 a single printed shift suffices but the constant requires four. For 1330/1457 the constant needs one against two printed. Neither example tells us the intended peak.

## How far can that explanation go?

Permit multiple changes, at most one per mark. Each has the option of its printed spacing when available and in (0,10] ms. The minimum is one mark in 21 links, two in seven and three or more in eight. **23 still fail** with any combination. The fixed shift leaves 24 failures and the mean across rotations is 23.64. Being able to fit 36 pairs therefore offers little evidence that the measurements locate the late pulses.

Now let each advance vary freely from zero to 10 ms. The four outstanding cases are 2034/2319, 2100/2385, 3508/3603 and 3693/3888. The first two touch the fault screen. The latter two survive it, with violations 57.31 and 57.04 ms beyond the original allowance. The [caller guide](caller-label-summary.md) lists remaining explanations. A false link, a second source, an echo, an omitted click or a different timing error can all matter. No identity or actual loss is established.

## Check the bound

Follow [#4516's model and proof](../../experiments/pulse-loss/proof.md). Each pair has its own freely moving point source and two freely moving receivers at up to 4.5 m/s, direct sound at 1500 m/s, free clock origins with a common rate and 0.5 ms error per arrival. No distance bound. For elapsed times X and Y between any two indexed marks on the two lists in ms, a full match requires and admits

    abs(Y−X) ≤ k(X+Y) + 2,    k = 6000/1000009.

For discrete choices set u=(1−k)x−(1+k)y and v=(1−k)y−(1+k)x at a position with corrected times x,y. Each new u must be at most 2 above the smallest earlier u, likewise v. For each pair of running minima retain only the least cost. A separate search assigns the position with fewest remaining options first and tests the original inequalities directly. Both give the same minimum for every variant.

**Continuous advances.** Each side of the absolute value inequality can improve by at most 10(1−k)+10(1+k)=20 ms. That exclusion was planned. A converse noticed after scoring makes the test exact. A mark x advanced by any amount in [0,10] ms with ±0.5 ms error has the possible arrival interval [x−10.5,x+0.5]. That is the symmetric interval centred on x−5 with ±5.5 ms error. Shift all marks by that same 5 ms. The gaps stay unchanged and #4516 now allows 4×5.5=22 ms. Its construction supplies actual arrival times for all passing lists. Clamp each listed time minus its constructed arrival to [0,10] to get an allowed advance. All original gaps are at least 15 ms, so no advance reverses a list. The program constructs and retests the witnesses for all 429 passing pairs.

## Replay and credit

Obtain the original [S19A table](../../SOURCES.md#s19a-retagged-deployment) from Assayag, Gero, Paradise and Diamant at aab40e2, field observations by the Dominica Sperm Whale Project. Separate table rights unclear. Keep it outside the repository. Use [@lemonleks's #3074 links](../../tools/coda-pairs.md), [#4592 repairs](../../experiments/s19a-rows/README.md) and [#2524 shared marks](second-voice.md). The script checks all four digests. No audio was examined and there are no new encounters.

From the root, standard library Python 3.12.16, run

```sh
python3 -IB experiments/pulse-choice/check.py S19A.csv --details
```

Expect 433 links and 59 conflicts, with 21, 7, 8 and 23 in the four printed-spacing categories. Details show each failed original link by line, its costs under all rotations and the largest initial violation. The synthetic tests include equality and perturbation beyond it. A direct check needs independently resolved first and later pulses on both tags, especially for the two unflagged violations above. That could separate a bad mark from a bad match.
