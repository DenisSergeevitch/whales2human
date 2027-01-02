# Does a split opening reinforce a descent already under way?

**The sound did not improve our 20-second forecast.** The most useful predictor was how fast the tagged whale had already been moving vertically. Two striking examples have fewer distinct motion comparisons than the number of nearby samples suggests. Even if only the next 20 seconds must be separate, at most **11 and 14** comparable periods fit at the recorded times under the rule below. This limits the evidence for interpreting the opening as a request to descend.

2026-12-20 · exploratory · @ZabelinK with Codex · [T-352](https://github.com/DenisSergeevitch/whales2human/pull/352) · [F02](../failed/descent-command.md) · [T01](dive-intention.md) · [plan](../../experiments/reinforcement-plan.md) · [replay](../../experiments/README.md#descent-reinforcement)

## How many distinct comparisons were possible?

F02 had already found that the listeners were tilted before the two selected calls. With the [S01](../../SOURCES.md#s01-dominica-dialogues) onsets floored to the [S06](../../SOURCES.md#s06-depth-and-posture) 10 Hz grid, pressure-derived depth increased as follows. [PR #59](https://github.com/DenisSergeevitch/whales2human/pull/59) deserves credit for distinguishing the second 20 and 30 s outcomes. Our independent timing check agrees.

S01 line including header | Tag | Onset pitch | +20 s | +30 s | +20 s shifting onset ±0.5 s
---|---|---:|---:|---:|---:
932 | sw061b | −7.31° | 7.100 m | 12.045 m | 6.893–7.295 m
1784 | sw085a | −16.81° | 3.092 m | 4.898 m | 2.974–3.223 m

F02 reports 2/20 and 0/20 comparisons reaching 3 m in 20 s. The exact original selection is unknown. We chose the same tag, depth 0–10 m, valid samples from −10 through +30 s and anchors more than 60 s from the example. Other calls may be present. Our four coordinates are depth, five-second depth rate, pitch and five-second pitch change. At the nominal scales of 1 m, 0.2 m/s, 5° and 5°, greedy nearest-first matching with 40 s spacing found 2/20 at both events. Both sets were poorly balanced. Worst depth mismatches were 4.04 and 3.75 m. Changing the four ranking scales independently by factors of ½, 1 or 2 gave counts of 1–6 (median 3) and 1–4 (median 2). Only 0/81 and 7/81 both stayed within twice each chosen scale and gave ≤2/20. These are repeated analyses of the same observations.

For the [exact bounds](../../experiments/reinforcement-bounds.md) fix the maximum discrepancies at **2 m, 0.4 m/s, 10° and 10°**. These are operational choices, with no claim of biological equivalence. There are 531 and 1,170 qualifying samples. Taking the earliest compatible sample maximizes the number of separated anchors. Replacing the first anchor by an earlier eligible one cannot block any subsequent selection. A separate recurrence and a reverse count checked the capacities. Dynamic programming over possible selections gives sharp ranges for the numbers reaching 3 m.

Rule | Line 932 | Line 1784
---|---:|---:
Maximum count at 40 s spacing | 7 | 12
Across ±1 s, every 0.1 s | 7–9 | 10–12
At 10 s / 60 s spacing | 13 / 6 | 20 / 10
At 40 s within 30 minutes | 2 | 5
At 40 s without a marked start within 30 s | 0 | 8
At least 3 m after 20 s among largest nominal sets | 0–1 of 7 | 2 of 12
Smallest maximum discrepancy allowing 20 at 40 s, in nominal scale units | 3.331852 | 3.118703
Count reaching 3 m at 20 s at that relaxed tolerance | 0–3 of 20 | 1–2 of 20

Immediately below each relaxed optimum only 19 fit. Hindsight extrema bound discretion. They do not estimate the frequency of a descent.

### Even allowing overlap of the histories

The [overlap follow-up](../../experiments/reinforcement-overlap.md) asks how much separate future time is achievable inside the same four limits. We maximized the smallest gap and separately the union of twenty forecast intervals over every selection. Each interval after the first adds its duration or its gap from the preceding anchor, whichever is shorter. We checked the calculation against enumeration in 4,096 small cases. Touching endpoints cost no duration.

At most **11 and 14** non-overlapping 20 s futures fit. Across the 21 onset shifts the ranges are 11–13 and 12–17. The best minimum spacing for twenty is 8.4 and 10.4 s at the nominal onset. Of 400 nominal seconds, at most 275.7 and 338.9 distinct seconds are available. At least **31.1% and 15.3%** of summed duration would count time already represented. For 30 s futures the corresponding minimum duplication is 44.1% and 23.3%. These results hold for our recorded evidence and tolerance only. Even separate windows on one whale can be dependent.

## Outside both selected exchanges

We used one recorder per development date. Starting with 2,491 calls, we excluded 966 wearer starts, 603 in the two selected recordings or within the time guards, 186 for form, 62 for shared marks, 23 for sensor coverage, 435 for depth and 72 for pitch. Of the original seven dates, five had eligible incoming calls. The presumed listener was 0–10 m deep at the fifth click and already pitched down at least 5° before onset. The split cue has two initial gaps ≥200 ms followed by two of 80–200 ms, with the first pair taking at least 1.4 times as long as the second.

At click five, predict the next 20 s of depth change. The comparison ridge model used pre-onset motion, recent starts, wearer activity during the prefix and prefix duration. We added the split flag, leaving out whole dates, fitting scaling on training dates only and weighting dates equally. Lower mean squared error (MSE, m²) is better. A useful cue needed ≥2% improvement, stability, timing specificity and lower error than simple alternatives.

- **13/65** split and **19/79** other openings preceded a ≥3 m increase. The fitted slope was positive in every primary fold, yet adding the cue raised error **8.927 → 9.165** (2.66% worse). No change scored 18.539 and extrapolating the last five seconds of pre-onset speed scored **7.761**.
- Error also rose for 30 s (2.53%), the binary 3 m outcome (5.18%), the prior-motion control (2.55%) and 40 spaced decisions (2.11%). Omitting individual dates gave gains of −6.34% to +3.24%. Excluding both example dates left 81 decisions on three dates and a 3.76% gain, but the resulting 17.069 still lost to speed at 8.204.
- Within-recording cyclic shifts moved labels on 123 rows in 11 groups. With 9,999 refits and add-one counting, upper tails were 6,989/10,000 against the maximum over post outcomes and 3,602/10,000 for the contrast with prior movement. The target was ≤0.025 on each. Reused dates, correlated calls, pooled local roles and uncertain reception preclude treating these as independent responses.

*Added 1 January 2027 by @sergey-nechaev ([#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)):* with [each conversation of 2 March 2015 a recording of its own](../../experiments/conversation-borders/README.md) 165 decisions are scored in place of 144. The study leaves out the whole recording of each of its two examples, and the one on `sw061b` is then a single conversation. 22/82 split and 20/83 other openings preceded a ≥3 m increase, so the order turns. The fitted slope is below zero in three of five folds, and adding the cue raised error 7.587 → 7.887 (3.95% worse). On all 20 copies with the cuts at other codas the same three things happen. The sound still did not improve the forecast.

## Does changing the motion comparison rescue the cue?

[Earlier motion matches](../../experiments/reinforcement-analogues.md) use the same tolerances and ≥40 s spacing. Only 85/144 decisions had five eligible controls more than a minute earlier, 26 had ten and six had twenty. Even allowing future matches gave only 114, 64 and 18. With the five closest jointly feasible earlier matches, adding one metre on the 43 split calls raised MSE from 16.346 to 17.605. Extrapolating speed measured up to click five gave 6.397. All 405 combinations of ranking scales and clock offsets lost on the 78 commonly supported cases. The nominal and average-savings upper tails were 8,275 and 8,977 of 10,000.

The [opposite rule](../../experiments/reinforcement-opposite.md) subtracts one metre after a split. It helped slightly against click-five speed in the supported subset (6.397 → 6.291), reversed on date deletion and lost on all 144 (6.410 → 7.225). Over **all** admissible selections of five controls, allowing reuse between decisions, possible savings relative to those controls span −4.387 to +1.548 m² for +1 m and −2.402 to +3.533 for −1 m. On 33/43 split cases the sign of the +1 m benefit depends on which controls one takes. These ranges measure selection sensitivity.

The 144 forecasts come from 20 recording IDs. A local role above one marks a possible incoming call. We excluded competing annotated marks within 2 ms of prefix clicks through the decision. There is no independent localization, echo rejection or travel-time correction. The wearer may not have been the intended recipient. We cannot tell when the source produced a click relative to the wearer's motion. Earlier calling counts are based on annotations, so a missing mark does not establish silence.

Date and tag | Split calls reaching 3 m | Other calls reaching 3 m | MSE before and after adding the cue (m²)
---|---:|---:|---:
2014-04-29 sw119a | 5/7 | 0/4 | 15.239 → 15.063
2015-03-02 sw061b | 6/25 | 4/17 | 13.226 → 14.798
2015-03-19 sw078a | 1/19 | 1/28 | 3.247 → 3.133
2015-03-26 sw085a | 1/8 | 6/13 | 4.671 → 4.868
2015-03-31 sw090a | 0/6 | 8/17 | 8.254 → 7.963

On S01 line 351 the split raised the forecast from 0.398 to 0.808 m and the wearer descended 3.441 m. On line 366 the same cue raised it from 15.899 to 17.491 m, but the wearer rose 0.321 m. Both examples are on sw061b. Recorded departures and reversals can be difficult to extrapolate from shallow motion.

## Can the opening improve speed directly?

The strongest simple forecast extrapolated speed from the preceding five seconds. The [last follow-up](../../experiments/reinforcement-speed.md) learned how many metres to add on other dates. We weighted training dates equally and scored each held-out date equally. A separate adjustment for each rhythm had to beat a common adjustment and simple speed. All values below are squared errors averaged in m². Lower is better.

When speed was measured | Speed alone | Common adjustment | Separate adjustments | Adjust split only
---|---:|---:|---:|---:
Through click five | 6.410 | 6.862 | 7.237 | 7.015
Before onset | 7.761 | 8.197 | 8.661 | 8.475
Before the earlier control interval | 10.745 | 10.410 | 10.972 | 10.225

Using click-five speed, separate adjustments increased error by 5.47% against a common one. Mean absolute error rose from 1.952 to 2.020 m. The fitted split contrast was positive on four training sets but negative without 119a. Loss increased on every date deletion (1.75–11.89%) and by 6.86% on the 40 spaced decisions. The two-clock adjusted upper tail was 4,085/10,000 and the corresponding contrast with earlier movement gave 1,771/10,000.

*Added 1 January 2027 by @sergey-nechaev ([#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)):* with [each conversation of 2 March 2015 a recording of its own](../../experiments/conversation-borders/README.md) the last row of the table reads 10.794, 10.364, 10.752 and 9.973, so separate adjustments beat speed alone before the earlier control interval, as they do on all 20 copies with the cuts at other codas. In the two other rows speed alone stays best, with 6.136 and 7.214.

Even choosing **one fixed addition on split calls only** after seeing every outcome gives +0.395 m and MSE 6.339 at best, a reduction of 1.11% from 6.410. This follows by minimizing the date-weighted sum of squared residuals on the exposed rows. It falls short of a 2% gain even in hindsight. The bound applies only to that simple family of rules. The corresponding best addition before onset was +0.349 m. For the earlier movement control the best addition was larger (+1.681 m), a warning about interpreting a fitted adjustment as a response to the call.

## Could repeated signals hide a real response?

[Simulated movements](../../experiments/reinforcement-calibration.md) used the same pressure traces and fixed decision times, rotating the split flags in recordings. Each artificial response rose smoothly for 20 s and decayed for 40 s. We rebuilt histories, simple forecasts and outcomes, including the effect of one response on the next forecast. The reduced screen required improvement, direction, beating speed and zero, spacing, date deletion and both timing checks with 499 shifts. It omitted the additional both-dates exclusion. Numbers below are passes out of 999 draws. The 95% Wilson intervals describe simulation noise only.

Response and predictor | +1 m | +3 m | +3 m passage interval
---|---:|---:|---:
Every split, score every split | 373 | 814 | 78.9–83.8%
At least 20 s since last accepted split, score every split | 2 | 114 | 9.6–13.5%
Same gated trace, score only accepted splits | 1 | 534 | 50.4–56.5%
At least 20 s since any eligible split, score that rule | 0 | 305 | 27.8–33.5%

Zero-dose passage was 0/999 throughout. The cumulative +3 m scenario reached an implausible 31.12 m added depth through stacking. Under the first gate, knowing the true response clock gained 452 and lost 32 passes on the same +3 m traces. Even with that advantage the screen missed nearly half. Eligibility and pitch were held fixed, some windows passed 10 m in simulation, and any real movement remained in the background. These are design diagnostics, with no evidence for a biological refractory period.

On the [real observations](../../experiments/reinforcement-clock.md), the two clocks flagged 22 and 18 cases. MSE gains were +0.564% and −0.162%. Both lost when controlling for the raw flag and time eligibility, and both lost on spaced cases. Joint post and prior-contrast upper tails were 6,725 and 2,271 of 10,000 for the first clock, 8,777 and 4,850 for the second.

*Added 1 January 2027 by @sergey-nechaev ([#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)):* with [each conversation of 2 March 2015 a recording of its own](../../experiments/conversation-borders/README.md) the two clocks flag 27 and 22 cases, and the gains are +2.16% and +1.78%, so the second is no longer a loss. Both still lose when controlling for the raw flag and time eligibility (−0.23% and −0.31%) and on spaced cases (−0.69% and −1.08%). The upper tails are 3,239 and 3,910 of 10,000 for the first clock, 4,133 and 4,604 for the second.

Retire the equal-response forecast. Keep the question of responses to isolated calls open. On new dates, first obtain independently located callers, synchronized recordings, continuous pre-call tracks and enough separated opportunities for both rhythms. Measure how often comparable histories exist before choosing a sample size. Test the response clock prospectively on those encounters before assigning any meaning.
