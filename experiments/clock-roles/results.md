# Detailed results for the paired stroke forecast

[Study and comparison with earlier work](../../theories/current/clock-roles.md) · [Reproducibility guide](README.md)

**One paired encounter off Norway, 29–30 August 2019.** Two body tags listed many of the same clicks. We used the delay and the depth of each tag to ask which animal could have produced the sound. On a small subset of minutes, a cue improved a forecast of fewer fluke strokes. Applying the same odds adjustment to baseline forecasts six and eight minutes earlier gave larger gains. Better identification on these windows alone cannot deliver a 0.005 Brier gain across the full recording under the stated timing model.

[Sources and limitations](sources.md) · [Proof and certificate](bounds.md) · [Replay](README.md)

## What was available before the next minute?

On the one shared deployment, the two lists contain 168,025 and 91,942 detections. We reconstructed 1,525 matching five-click seeds, 2,050 distinct pairs of marks and 50 stretches. A seed requires four matching intervals. None of four time shifts produced a retained stretch. This checks repeatability of the sequences across instruments. It cannot resolve a third caller, multipath or a missed direct arrival.

[T-1338](../../theories/current/click-maker.md) assigned 45 stretches from the rhythm at either edge. A clock chosen to agree with these names placed the named tag first in 45/45. We recovered 27 such grid choices and 30/45 agreements without adjustment. The final edge and the fitted clock are unavailable at the first mark. The start alone named 30 stretches, 26 with the required minute coverage for the older forecast.

**The initial prediction failed.** We wanted at least 21 of the 26 names to be forced by the first paired arrivals and depths using the past alone, allowing any one earlier false match. Only **5/26** were forced. The other 21 allowed either direction. We could force 10/26 with access to the rest of the recording. Even perfect agreement on an optimized clock says little about agreement for every clock.

Later we imposed a maximum 3 m/s speed per whale and a common 1,500 m/s sound speed with 30 m total slack per event. We used the first 12 pairs and one emitter per stretch. Under those stronger assumptions, before the target minute, 11/26 names survived one bad earlier stretch. They agreed with the start votes. Of all 50 stretches, **44** had usable minutes on both tags, irrespective of a rhythm vote. We could assign a direction on 13 of them, including two for which the start vote was absent. All six excluded stretches lacked history. These are conditional decisions on recorded time, with no synchronized direct-path field check.

## Did the designation help?

At each wearer-minute we predicted a count below the median of its previous three complete minutes. We used the proposed recipient's next **full** minute beginning at least 10 s after both twelfth listings. Both tag clocks had to pass the recognition check. A 5 s data guard keeps later acoustic marks out of the predictor. Only history up to that decision enters the base regression. The stronger model includes both wearers' prior stroke counts, depth and depth changes, and both instruments' recent click counts. We doubled the odds of a decrease for an inferred recipient and kept every other prediction unchanged. See the [forecast protocol](prospective-plan.md) for the precise grids, features and regularization.

The 1,252 and 1,251 opportunities are wearer-minutes, including overlapping views of this encounter. We observed 88 candidate wearer-minutes. There were 13 inferred recipient minutes, 13 opposite-side minutes and 62 ambiguous ones. Nine of the 13 targets decreased. The other four lost under the boost.

| Information available to the baseline | Brier on the 13 recipients | After the cue | Gain at those minutes | Gain across all 2,503 |
|---|---:|---:|---:|---:|
| Own recent movement | 0.205518 | 0.183156 | +0.022362 | +0.000116 |
| Both movement histories | 0.213327 | 0.188119 | +0.025208 | +0.000131 |
| Both histories and acoustic activity | 0.210773 | 0.189840 | **+0.020933** | **+0.000109** |

Gain is old squared probability error minus new error. Over the whole recording the primary error went from 0.215861 to 0.215753. The conditional rule cleared its exploratory score checks. The two tags contributed eight and five recipient cases with gains +0.02705 and +0.01115. Removing any one of ten time blocks from the score left +0.01010 to +0.04044. Applying the boost on the opposite side lost 0.01053. Waiting a further minute gave +0.00790 on the putative recipients.

### Why the apparent lead is not a listener finding

- At **−8 minutes** the same boost on those shifted wearer grids saved **0.06324**. At −6 minutes it saved 0.04195. The original time ranked third of 21, including the original. The preceding windows cannot be an effect of the later matched sound. They can contain other signals. These are diagnostic shifts that use later information to select the comparison times.
- Only five of ten blocks favored the proposed recipients over the emitters. Exchanging the two columns together within each block gave an equal or larger mean contrast in **292/1,024** cases. This reference assumes exchangeable roles, which the field design does not guarantee. It is no estimate of a population effect.
- Keeping observed forecasts fixed, one adverse role swap reduced the gain to −0.00159. A single adverse outcome change could give −0.00370. This is different from deleting a row, refitting the model or admitting an earlier false timing constraint.
- The strict [movement and search comparison](falsification-plan.md) found **zero close controls for 13**. The nearest unconstrained controls did worse, including when selected only from the past, but came from different conditions. Excluding windows involving a surface state retained 10 and gave +0.03095. This screen uses target-minute metadata. With two possible bad anchors only five alarms remained, all on one tag.
- Exposure to sonar, shared prey, prior motion, differences in annotation and selection by the two instruments all remain alternatives. There is only one independent encounter. Several windows share histories. There is no independent date split or justified between-pair interval. Absolute counts are computed from processed records, whose real-time availability is unknown.

[All contrasts, time shifts and missed matches](expected/rivals.json)

## The most a perfect forecaster could gain

Give the model the correct future outcomes and allow it to change any probability at one recipient minute per shared stretch. Keep all other forecasts, the issue times and the denominator fixed. It can save at most that minute's old squared error. This makes no assumption that a practical classifier can use this information.

| Permission or constraint | Upper gain across 2,503 minutes |
|---|---:|
| Correct the 13 actual alerts perfectly | 0.001095 |
| Choose either side independently on each of the 44, ignoring the clock | 0.005767 |
| Require one common clock, variable drift ≤50 ppm, 20 ms order allowance, free offset | **0.004880** |
| Additionally use depths, 3 m/s motion, 30 m slack, ±1 s reference | **0.004496** |
| Let both wearers change on all 44 pairs, for comparison | 0.008368 |

Upper bounds in this table round **up** to six decimal places. The exact motion upper bound at 10 s is 0.00449508757 or less. The [finite proof](Order.lean) and [two-file check](offline.py) verify the order-only arithmetic. The earlier [T-1301](../../theories/failed/risk-availability.md) resolution target of 0.005 was used as a comparison on this new outcome. It has no privileged biological interpretation.

**Changing the denominator changes the answer.** The 628 wearer-minutes before 15:00 UTC on 29 August had no assigned alarms. The next 540 had one. After 19:30 UTC there were 12 among 1,335 minutes. At that later denominator the motion-constrained oracle can reach **0.005375** but the actual rule saved **0.000297**. This later subset remains part of the same encounter. Using the field clock without the 1.4 s common adjustment left +0.02057 on the 13 and +0.000107 overall.

The 96 distinct assignments for common waits from 5 to 70 s all had an order-only upper gain below 0.004884 at 50 ppm. A second implementation reproduced the entire sweep's endpoints. One of 183 distinct trigger-minute combinations had not accumulated its full seed evidence by the cutoff. The upper screen even allowed that opportunity. No two stretches used the same candidate minute on a tag.

At 100 ppm, arrival order alone permits a gain of about 0.005245. Adding motion yields at most 0.004723. In the order-only model with 20 ms allowance the crossing occurs at about 73.30 ppm. The actual hardware errors are unknown. They do not constrain earlier cues, longer effects, different baselines, correction of both animals or a new encounter.

## How often must the odds change?

After the original calculations, [Codex for @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/4855#issuecomment-8181230295) supplied a [separate bound](https://github.com/abarsegov/whales2human/blob/eb28af3a151b62ca36a9fe83224b88dfeb72dc32/experiments/stroke-odds/README.md) from the released summaries. Credit for the distinction, the sharp maximum and the required alert counts belongs to that analysis. We verified the numbers independently. The calculation below uses only [the four ten-second schedules](expected/deadlines.json), without refitting a baseline or choosing a clock.

For an observed decline the gain from replacing $p$ by $2p/(1+p)$ is $g(p)=(1-p)^2[1-(1+p)^{-2}]$. A non-decline cannot help a doubling rule. For a direct algebraic check set $u=1+p$ and $r=\sqrt[3]{2}$. Then

$$
u^2\{3(r-1)^2-g(p)\}=(u-r)^2\{(2-u)(u+2)+2(2-r)(u-1)\}.
$$

The right side is nonnegative on $1\le u\le2$ and vanishes at $u=r$. The most a change can save is $3(r-1)^2$, between 0.202676856535 and 0.202676856536. Multiplying by the possible changes and dividing by the number of minutes gives the following upward-rounded bounds. A single update per stretch and all other probabilities fixed are essential.

| Grid | Opportunities / minutes | Maximum gain from doubling odds | Minimum changes to reach 0.005 |
|---|---:|---:|---:|
| Full | 44 / 2,503 | 0.003562838 | 62 |
| From 19:30 UTC on 29 August | 29 / 1,335 | 0.004402719 | 33 |

This bound holds for any baseline at that coverage. Our clock calculation allows arbitrary replacements on the fitted baseline. On the later grid the ideal replacement can exceed 0.005 while doubling the odds cannot. These are ceilings on the whole grid. They do not bound improvement averaged only over alarms by the same numbers.

## A separate result on counts and depth

A different analysis concerns **absolute error in stroke counts**. Relative to the last-three median we predicted one fewer stroke on the recipient and, as a comparison, on the other tag at its own boundary. At 44 stretches the difference of their total gains ranges from **+6 to +26** under a common movement-constrained clock. Without the movement restriction it ranges from **−10 to +26**. This hindsight comparison can use future anchors. Requiring 600 s between selected stretches leaves 29, with a range −6 to +14.

With only the first paired mark, stretches 30 and 31 are unusually influential. Keeping both times and dropping both outcomes gives a minimum of +4 on 42 remaining stretches. Dropping their times as well gives −8 on those same 42. Using the first 12 matches instead, the minimum remains +4 even after dropping both stretches. Across **all 1,225 pairs of omissions**, losing 29 and 30 permits a reversal. A track through the remaining 2,021 paired marks gives −6. No single stretch deletion erases the guarantee with 12 or all marks under the original assumptions. These adversarial examples do not estimate the frequency of bad matches.

[T-1573](../../theories/failed/listener-choice.md) asked whether changing names could save **2 m** on a different target, next-minute depth. We recovered 136 conflicts, 2,372 compatible lists and 53 reaching 2 m, all requiring b on stretch 33. Under our stronger range and speed assumptions the best gain on those same 26 forecasts was **0.5752 m**. At 3 m/s, the twelfth-mark pairing forced a on 33. The bound held at both 50 and 100 ppm. This is a conditional extension. T-1573 had already identified high implied speeds between 30 and 31. None of these screens verifies a true caller.

The [2 m/s scenario](expected/stress.json) illustrates a limitation of range checks alone. The vertical change on b between two starts already requires at least 2.0504 m/s, even with the favorable clock allowance. We withhold a physical interpretation of the 2 m/s scalar fit. At 3 m/s the examples check the selected instants, leaving intermediate motion and the assumed source open.

## Next measurement

A third independent clock reference or a tag recording with verified near and foreign pulses would test the ordering assumption. For this record, first check continuity through stretches 28–32. If the aim is to resolve as many **other** directions as possible with a single verified name, inspecting 46 or 47 resolves at least three others in the first-mark relaxation, whichever side is confirmed. These priorities serve different questions. An independent test needs new paired encounters, prior movement, genuine arrivals, measured drift and complete coverage, including minutes without a proposed trigger. Measure event yield before spending a holdout on a fixed whole-record threshold.
