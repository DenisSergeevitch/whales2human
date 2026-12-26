# Does estimating the last click give advance warning of a new start?

Exploratory replay plan · 26 December 2026 · @astandrik with OpenAI Codex · [shared rhythm](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question) · [endings](../../theories/current/endings.md)

Closest is [#3388](https://github.com/DenisSergeevitch/whales2human/pull/3388). On its **same 14 older training dates and two May 2018 test dates**, an estimate that recovers its return score **and** reduces Brier loss against [#2015](../../theories/failed/early-arrival.md) on each day before knowing whether a new start occurs would separate useful advance warning from better ranking of known returns.

**All results were seen locally before this public plan.** This is an English reconstruction of six local protocols for a public replay. We first audited #3388 against possible missed rows, then tested a probability of ending. The fixed-clock transfer, local recalibration, challenges to grouping and fifth-click comparison came later. We keep the failed tests. The first local sketch called #2015's grid 0.5 s in passing. Its code and the fixed-clock plan use **0.2 s** throughout. Half a second is the tolerance of one history feature.

## Which prediction could fail?

A is the set of other-labelled codas (short click series) on one recorder. B is the wearer label there. Test whether estimating the end of A from clicks already available improves prediction of a **marked B start**. B's own cycle and shared activity may suffice. A second rival is that knowing which intervals will end, or seeing the completed A row, makes the problem easier. We do not reopen the [two-second biological pause](../../theories/current/pause-summary.md#where-we-stop).

1. Test the component. Does the running click number beat even the best probability based on elapsed silence alone in **all five** original panels?
2. Test the ranking from [#949](../catch-up-forecast-plan.md) and [#3388's protocol](https://github.com/ormeilu/whales2human/blob/9937f32aaaa43fa83727065e10ed48d03ab8eb6b/experiments/pause-prefix/plan.md). On **each** May date require positive mean log gain over the model's own baseline, its shifted control, and the full models using a 250 ms rule or a probability without rank.
3. Test the practical claim. On **each** May date require lower mean squared probability error (Brier) on the fixed ticks than **each of five** alternatives below. Any tie or loss fails that rule. Keep the two days separate. Show log loss as a diagnostic. No new threshold search.

### What could this study detect?

No unused encounters in this audit. A positive gain on both days has one-sided sign probability at best 1/4 under independent fair signs, 1/2 after deleting either day. They are three days apart and may belong to one encounter. That design cannot pass a 5% sign test even with arbitrarily large gains. We can tell whether these fixed comparisons change sign, whether omissions can explain a failed forecast and what time information it needs. A miss will not rule out a response. No reservation, new playback or contact. [Data exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062) and [overlap rules](../../SOURCES.md#which-recordings-overlap) checked.

## What stays together

- [S19A](../../SOURCES.md#s19a-retagged-deployment), training. Join [S01](../../SOURCES.md#s01-dominica-dialogues) by codaNUM2018 for dates. Use the modal dated match per tag, first encountered on ties. Keep 16, 24, 29 April 2014, 2, 19, 26, 31 March and 1, 7, 10 April 2015, 12, 24 April and 12, 13 May 2016. S01 overlaps S19A. No extra encounters from the join or from another microphone. Read TsTo plus successive positive ICI through nClicks−1 or the first 40 gaps. For the ranking, complete means at most 40 clicks and all present. Focal 0 gives A, Focal 1 gives B. Fit the end estimator on all complete A rows, including flagged ones as in #3388's features. For each training date exclude that date when estimating the feature. Use all training dates for May.
- [S04](../../SOURCES.md#s04-may-recordings), transfer. On 20 May use sw140a clips 2, 3, 15, 16 and sw140b 11–14, 25, 27. On 23 May use sw143a 1–9. Other sheets enter only duplicate checks in the ranking. For ticks follow the original 17-clip restriction below. No assumed independence within a day. The same whales and social units can return.
- No acoustic source is resolved anew. Retrospective grouping and roles may use later information. A can pool several whales, marked clicks can be shared, echoes can be mistaken for calls, and a tag label does not verify attachment, a direct path or receipt at B. No correction for unknown acoustic paths. Compare times on the **same recorder**. Never use a gap in these labels to infer actual silence.

## Estimate the end before seeing the rest

Each click generates a prefix. Let k be its one-based rank capped at 9, the decision rank in [W01](../../discoveries/closing.md). Let d be the time since that click with no later click yet visible in the same row. In training, L_k counts final clicks at rank k. C_k(d) counts nonfinal clicks at that rank whose next gap exceeds d. Set

```text
q(d) = sum L_k / sum (L_k + C_k(d))
p(k,d) = (L_k + q(d)) / (L_k + C_k(d) + 1).
```

One pooled pseudo-observation smooths rare ranks. At a new click reset the age and advance the rank. Compare p with q and the indicator d > 0.25 s. No final length or type is an input at prediction time.

For the component, from click three on, integrate squared error against final status until the next click or 1 s, whichever is first. The last click gets a full second. Sum over prefixes, divide by eligible codas. Integrate at all changes of the empirical functions. Compare with the empirical minimum over *any* function of d on each evaluation table, using L/(L+C) among the evaluated prefixes still waiting at d. This comparison alone uses the test answers to set a lower bound. Also score from click one, at a 0.5 s horizon, and including possible column truncation, one change at a time.

Original panels are the two S04 days separately (complete A), [S05](../../SOURCES.md#s05-birth-encounter) on 8 July 2023 (17 segments, one encounter), [S02](../../SOURCES.md#s02-pacific-codas) and [S03](../../SOURCES.md#s03-galapagos-codas). Use ordered ICI fields, strip zero or empty padding at the end, exclude missing/nonpositive interior gaps, fewer than three clicks and rows reaching the last available gap column. Keep S02 text identifiers, require full dates, matching year and declared count. No coda-type filter. For S04 read worksheet role in B, seconds from E on, round to 12 decimal places. The S19A model is fixed before transfer, not historically earlier than every Pacific recording.

## Conditional return ranking

Use the [#465](../own-cycle-plan.md), [#738](../own-cycle-2018-plan.md) and [#929](../catch-up-plan.md) revisions pinned by #949. Use one tick = 10⁻²² seconds and separate clips by 10,000 s times their number. Flag rows on different tags on a date if one is B and click counts and every gap agree within 2 ms. Split when a start is more than 30 s past the furthest click so far.

From each complete B end E follow to the earliest of E+60 s, the cluster's last click or the next B start. A start wins ties with these two limits. Drop nonpositive waits, overlaps with the next B at E, flags touching [E−60,E], or E in [last,last+7 s) of incomplete A. Censor at the first later flag start through follow-up inclusive or at an incomplete A last click strictly inside follow-up. For every event of duration e compare all waits at least that long on that tag at their respective E+e. They can come from **later** clips. Ties each contribute against the same risk set.

Reproduce the inclusive annotated #949 scores first, then #3388. For prefix scores use time t one tick before E+e. In each A row take only the latest visible click, with age under 60 s. Assign mass p, q or the 250 ms indicator. The baseline uses four features.

- One minus the product of these masses as the chance some row is still running.
- log(1 + sum of masses aged at least 2 s), log(1 + number of complete unflagged B ends in (t−60,t]), and any A onset in (t−1,t].

Add four features for the latest A end strictly after E, in age bands [0,.25], (.25,2], (2,4], (4,8] s. In each band take one minus the product of (1−mass), multiplied by the product of (1−mass) in all younger eligible bands. Add the chance of any end in (t−2,min(t,E)] using the same complement product. Empty products equal one. This is a feature convention. It does not establish independent actions. In the control move only these five features back 10 s, including E, without wrapping.

Fit each conditional logit separately from zero, subtract half the squared norm of the coefficients from total log likelihood, no intercept. Use Newton steps, limit 100, stop below 10⁻¹⁰ maximum absolute step. Score unpenalized event log probability against the sum of exponentiated scores over all competing waits. Recheck with another reader and BFGS. Challenge cutoff features by adding or removing future clicks with membership fixed.

## A forecast before any return is known

Follow [#2015's clock and tag limits](../early-arrival/forward-plan.md) and its [code](../early-arrival/clock.py). Use multiples of 0.2 s in S19A from estimated attachment +90 s to detachment −30 s inclusive, skipping sw078c, sw091a and sw133a. The remaining 12 May 2016 tag has no eligible B. In S04 omit sw140b 27 and sw143a 8. Start at 3 s, require the entire next tick within that clip, 12,000 frames per tick at 60 kHz. Use the published last indices. Keep each tick t with the most recent prior B start aged 1 through 8 s. Target any marked B start in [t,t+.2). Zero means no such annotation.

Use #2015's unscaled H. Include an intercept, age of last B start, its log and square, indicators for its integer part 2 through 7, log(1 + B starts in [t−12,t)), B starts in [t−3,t), log(1 + visible clicks of the latest B row), age of its latest click capped at 3 s, and whether the last two starts 1.5–8 s apart predict a repeat within ±0.5 s. The forward-only check uses time to predicted repeat in [0,.5) s. G marks any A start in [t−.8,t−.02) reaching a third click strictly before t−.02. E here means at least one such start **in that onset window** but none reaching three.

Take A strictly before t−.02, measuring ages at that cutoff. For training probabilities exclude the entire current group (31 March and 1 April 2015, 7 and 10 April 2015, 12 and 13 May 2016, otherwise one day). Add running and older activity as above to H+G+E. Then add four bands over all A without a B end condition. For the control shift only the bands 8 s earlier. Fit logistic models on older ticks only with half the sum of squared slopes as penalty, free intercept. Compare full p against H+G+E alone, its own pre-band baseline, full q, full 250 ms and shifted p. Do not pool days for the verdict.

## Challenges and their order

These checks are exploratory. They cannot rescue a failed primary test.

1. **Missing calls.** Rebuild the [#1647 search](../missed-codas/find.py) with [#2015's pool](../early-arrival/pool.py) on 19 clips. Use score ≥0, unscreened, in onset then end order. Use the second judge's y or p only for the accepted subset. First consider every candidate on the failed #3388 date, including rejections. Each is absent, A or B. Shift each entire added train independently by −20, 0 or +20 ms around its 60 kHz times rounded to the nearest tick. Rebuild outcomes, histories, eligibility, risk sets and denominators. Hold old marks and coefficients fixed. Bound the space between grid points. No other tag shares 23 May, so 20 May edits cannot change the 23 May comparisons. Later apply the same grid to p, inspect B overlaps, check a 1 ms grid on the weakest non-overlap pattern, and bound all shifts conditional on retaining exactly the accepted candidates. Timing ranges are sensitivity assumptions.
2. **Influence.** Refit without 2 March 2015, then omit each older date in turn, including from estimating p. Drop each May clip once, retaining the original flag list, and separately score within clips. Rebuild A groups from unique marked A clicks using gaps >750 ms from [#124](../../theories/current/reply-gap.md), including visible incomplete rows. Check old and refitted weights. Also group training days at gaps ≤3 days, hold each paired block out, and jointly exclude 19 and 26 March 2015 following [#3263](https://github.com/DenisSergeevitch/whales2human/pull/3263).
3. **Transfer failures.** For S02 and S03 calibrate using only dates at least four days earlier within the table, skipping dates without history. Replace L_k by local end counts and C_k(d) by local nonfinal counts times the original C_k(d)/C_k(0) at that rank. Compare with full local estimation. Score each day against its own age-only minimum as well as the pooled minimum. Report omissions with the other predictions fixed.
4. **Further catalogues.** [#3261](../../theories/failed/w01-birth-rival.md) tested a slowdown cue on the same S05 encounter. [#3284](https://github.com/DenisSergeevitch/whales2human/pull/3284) also tested a slowdown cue on [S28V](../../SOURCES.md#s28v-caribbean-repertoires) and [S782M](../../SOURCES.md#s782m-mediterranean-dialects). Here apply p without refitting to S28V FULL 2019–20 and S782M clean, requiring a valid date and exactly count−1 positive gaps. Remove repeated date, area and gap vectors and the 33 second copies in [#3340](https://github.com/DenisSergeevitch/whales2human/pull/3340) from S782M. Report BAL and HEL separately and remove ten-click rows as a sensitivity. Keep these checks out of the original five-panel decision.
5. **Fifth-click rival.** After seeing how many training rows end at five, pool all ranks from three except five before smoothing. Compare full log scores with the detailed count. Deleting exactly five-click rows at evaluation tests composition only. It could not be done at issue time.

The public replay must reproduce the original program outputs, reconstruct the five possible omissions on the second date and preserve opposite Brier signs against #2015. Retain failures. No inference about absence of a listener response or change to a progress check.
