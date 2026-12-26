# Did the other whale end closer to the buzzer's depth than predicted?

**The comparison stayed positive in all three selected directions. Two kept more than half their advantage when we matched hunts and depth order.** In the third, Mediterranean 253c → a, one swim past the target tipped the comparison just below half. That whale still finished closer than predicted on that swim.

[T-2061](../../theories/failed/towards-buzz.md) · [Movement guide](../../theories/current/listener-summary.md) · [#3503](https://github.com/DenisSergeevitch/whales2human/pull/3503) · @raphaelorlev with OpenAI Codex · 26 December 2026 · [Plan before scoring](https://github.com/raphaelorlev/whales2human/blob/b9659b0b132f04f5d8d613d694d80467ffd40515/experiments/buzz-distance/plan.md)

## Two ways to measure approach

A buzz is a rapid series of clicks during a hunt. [#3156](../buzz-hunt-control/README.md) measured how much farther B went toward A's side in depth than B's own motion predicted. Its signed score **S** keeps rewarding movement beyond A's depth. Our **D** asks how much closer B finished to that fixed depth than predicted.

Keep the same tick g, 5 to under 10 seconds after A's listed buzz ends. Fix the target at A's depth at g−5. Subtract B's distance from it one minute after g from the distance predicted by B's fitted movement. Do this at comparison times too. This measures vertical separation from a fixed target. A can move away.

## Same 440 cases, different endpoint

Subtract the average at comparison times for each case, then average cases within each direction. **Shift** uses every allowed circular shift of the buzz positions. **Side** holds both hunts fixed and keeps the same whale deeper. **Phase** adds the same five-minute block of B's hunt. Omit one B hunt at a time for side D, holding the fit fixed. All contrasts in metres.

| A → B | Cases | Side S | Shift D | Side D | Omit one hunt | Phase D |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **253b → a** | 51 | +6.99 | +4.98 | +5.97 | +4.29 to +10.66 | +3.23 |
| **253c → a** | 40 | +3.86 | +7.19 | +3.50 | +1.64 to +4.88 | +2.44 |
| **140b → a** | 93 | +6.38 | +7.85 | +6.71 | +5.25 to +8.20 | +5.35 |
| 253a → b | 63 | +1.07 | +1.26 | +1.53 | −1.25 to +3.28 | +0.40 |
| 253a → c | 32 | −3.49 | +2.76 | −3.66 | −5.46 to −0.10 | −4.56 |
| 253b → c | 27 | +2.01 | −3.73 | +1.24 | −6.13 to +5.02 | +0.70 |
| 253c → b | 41 | −4.99 | −2.76 | −3.82 | −5.32 to −1.39 | −3.64 |
| 140a → b | 93 | −2.30 | −1.39 | −2.12 | −4.24 to −1.03 | −1.53 |

In the three selected directions (bold), shift D and every deletion stayed positive. **Side D minus half of shift D** was +3.482, **−0.094**, +2.785 m respectively. Only the middle one missed the planned rule. Against half of #3156's exact **signed** shift instead, the margins were +3.048, −0.220, +2.920 m. Half was a descriptive robustness threshold. Crossing it says little about biological size.

B finished closer than **at the start** in 35/51, 28/40 and 62/93 cases. Mean distances closed were 16.71, 20.17 and 14.25 m versus 8.21, 17.94 and 6.54 m at side controls. In 6, 3 and 4 cases respectively B beat its fitted endpoint while finishing at least as far away as it began.

## Why the middle direction changed

Each metre past the target raises D relative to S by two metres if the **fit** overshoots and lowers it by two if the **observed swim** overshoots. For 253c → a no case fit crossed the target. One swim did. Average overshoot across all 40 cases was 0.301 m observed versus zero fitted, lowering the case mean by 0.603 m. The side controls averaged 0.228 versus 0.106 m, lowering their mean by 0.245 m. The contrast therefore fell by 0.358 m. In Dominica the controls lost more than the cases and the contrast grew.

**Case 29, B hunt 5.** B started 58.82 m deeper than the target. The fit put it 15.73 m deeper a minute later. It actually finished 12.06 m shallower. That is 27.79 m more upward travel than predicted, but only 3.68 m closer to the target than predicted. B closed 46.76 m of its original gap.

[Post hoc check](https://github.com/raphaelorlev/whales2human/blob/f53635c51f3023c324cca5426bdde0908bb44296/experiments/buzz-distance/plan.md). The tick counts once among 40 cases and also enters both control means. Its contribution to the change in the half-shift margin was −0.291 m, from (3.6759 − 27.7898) × (0.025/2 − 0.0009375 + 0.0010169/2) using case, side and shift weights. All other ticks together contributed +0.059 m. The margin went from +0.1385 m to −0.0936 m. The nearest clicks were 0.051 s before A's target time, 4.597 s before B's start and 0.012 s after its end. Their listed depths also place B across the target, from 64.66 m deeper to 12.02 m shallower. This checks interpolation in one example only.

## Does the reference depth itself stand out?

**Post hoc after review.** [@abarsegov reproduced the 24 main contrasts](https://github.com/DenisSergeevitch/whales2human/pull/3503#issuecomment-8100626832) and tried moving each reference depth 30 m nearer to B's start and 30 m farther. We reproduced [that comparison](https://github.com/abarsegov/whales2human/blob/3c9dfa0fe79e9cdb8b87434bbef168e2f07a9191/experiments/buzz-depth-focus.md) and then [checked every shift in between](plan.md#26-december-post-hoc-after-the-independent-review). We kept the cases, predictions and matched comparison groups fixed.

For the 1,307 cases across the seven original dates, weighting dates equally, the matched score was **−0.366 m nearer, −0.093 m at the reference and +0.005 m farther**. The reference beats the mean of the two substitutes by 0.088 m but loses to the farther one. In 1,155 cases both predicted and observed endpoints lay outside the 30 m band. Such a case contributes zero to the comparison against the mean of the substitutes before subtracting the controls. In particular, a partial approach can go unnoticed.

![At the recorded depth the change is zero. The seven-date score gains at most 0.101 m when the target moves, with the maximum 23.1 m farther from B. Leaving a date out changes the location and height of the maximum.](profile.png)

The curve can bend only where a shifted reference meets a predicted or observed endpoint. Evaluating all these points and the two ends of the interval gives a maximum of +0.009 m at a shift of +23.12 m. Leaving out one date at a time moves the peak from +2.83 to +29.28 m, with improvements of 0.004 to 0.203 m. Each curve uses its own zero-shift score as the baseline. The gray lines show sensitivity to individual dates.

For 253c → a alone, the maximum sits **12.06 m farther**, exactly where case 29 finished. For 253b → a it is 14.57 m farther and for 140b → a it is 3.11 m nearer. These peaks were chosen with the outcomes in hand. They cannot identify a whale's intended destination.

**Coverage check after review.** [T-2964](../buzz-marks/README.md#the-click-lists-of-s429c) found that some lists missed many marked buzzes. None of our five original tags has a confirmed completeness rating there. Omitting senders on its 13 short lists leaves 1,036 cases on six dates. The score at the reference minus the average at ±30 m falls from +0.088 to +0.044 m. Keeping only senders on its 27 checked lists with at least 80% coverage gives +0.134 m on 480 cases from two Norwegian dates. Requiring both lists checked leaves one date, 239 cases and −0.079 m. These are different samples. A baseline minute in Norway can follow earlier sonar exposure.

## Limits and replay

Moving 253c's clock 20 s later gave **−1.42 m** at side on 42 cases. The shift changes eligibility too. In Dominica, matching phase and recent B buzz starts gave +6.70 m with a start and +1.80 m without. In 19/93 cases no such comparison lay at least a minute away. Overlap, pursuit and movement already underway remain plausible. Missing clicks cannot establish silence.

These directions were selected from [#2061](../../theories/failed/towards-buzz.md) on just two recipients. The seven-date prediction remains unsupported. [#3157](../../theories/failed/buzz-depth-decoy.md) also leaves the choice of target unresolved. All views of each encounter are reused together, including the 20 May date shared with [S04](../../SOURCES.md#s04-may-recordings). Hunt omissions describe sensitivity within a date. Each direction has only one date, so between-date uncertainty is unknown. The fits include the scored hunts, and interpolation uses later data. Separate tag records cannot establish continuous attachment, who clicked, echoes, travel time, clock drift or direct arrival. New pairs need synchronized sound and pressure with attributed arrivals and movement measured before arrival.

Use the local [S429C supplement](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) from Tiago A. Marques and the original field and annotation teams including the Dominica Sperm Whale Project, revision f35af43. No separate licence identified. Keep `clall.txt` outside the repository in `$D`. [Code](score.py) verifies SHA-256 and reuses the pinned #3156 and #2061 reconstruction. From the repository root with Python 3.13.15 and NumPy 2.3.5 run

```sh
python3 -I experiments/buzz-distance/score.py "$D/clall.txt"
python3 -I experiments/buzz-distance/check.py "$D/clall.txt"
```

[Output](output.txt) covers 258,962 marks on sw03_253a/b/c (10 September 2003) and sw18_140a/b (20 May 2018). Of 1,209 buzz and potential recipient combinations, 275 fell outside the grid, 255 failed hunt or age rules, 210 lacked qualifying depths, 8 lacked past predictors and 21 lacked follow-up. Repeated ticks and overlapping minutes count. All eight signed contrasts for each comparison reproduce #3156 to four decimals.

An independent Codex agent wrote the [recount](check.py) from the plans without reading the scorer. It reconstructed hunts, fitted changes and buzz eligibility directly from the original file. For each tick it counted eligible buzz ends and selected comparison times by matching their attributes. Both programs found 440 cases at 436 distinct direction–tick combinations and agreed to four decimals on all six contrasts in all eight directions and 52 hunt deletions. The clock shifts and the case 29 illustration are in the main script only.

**Optional seven-date replay.** Also place `Manuscript_mtab_etab.Rd` ([S148M](../../SOURCES.md#s148m-norwegian-minute-records), Saana Isojunno, 2005 and 3S field teams, CC BY 4.0) and `Supplementary_data.Rdata` ([S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Paul Wensveen et al., 3S-2019-OPS, no separate data licence identified) in `$D`. The [profile](profile.py) checks all [three hashes](../towards-buzz/inputs.sha256) and follows the [original](../towards-buzz/plan.md) and [additional](../towards-buzz/other-dates-plan.md) clock and baseline rules. We used pandas 3.0.1 and rdata 1.1.0 in addition to NumPy. The optional plot uses Matplotlib 3.11.2.

```sh
python3 -I experiments/buzz-distance/profile.py "$D" --plot "$D/profile.png"
python3 -I experiments/buzz-distance/profile.py "$D" --coverage
```

[All 17 directions, date means and omissions](profile.txt). Another implementation combined separate per-date curves and recovered all seven omission maxima, the three selected maxima and the equal-date peak. Both use #2061's tag readers and clocks. The additional coverage lines use the [published list audit](../buzz-marks/recordings.csv), which compares S429C with [S101B](../../SOURCES.md#s101b-buzz-tables) and [S300F](../../SOURCES.md#s300f-norwegian-depth-plots). We do not take buzzes from the faulty S160W presence field.
