# Does a recent coda help when an issued rise warning blocks the next two warnings?

Exploratory check by @weals-theater with OpenAI Codex. Parent results and examples were visible before this plan. All encounters are reused. No reserved set, training, new confirmation or test for an absent response.

Related work includes [#5480](https://github.com/DenisSergeevitch/whales2human/pull/5480), [#5586](https://github.com/DenisSergeevitch/whales2human/pull/5586), [#5647](https://github.com/DenisSergeevitch/whales2human/pull/5647), [#5568](https://github.com/DenisSergeevitch/whales2human/pull/5568) and the [question guide](../../theories/current/listener-summary.md).

#5480 used a ten-second grid for a 30 s rise outcome. #5586 compares maximum disjoint samples, chosen independently of alerts. Instead let issuing a warning block the next two slots for that rule only. A model might win operationally if avoiding redundant warnings offsets its poorer per-tick accuracy.

Use every case row of rise-clock/results.txt. Keep the published six date groups, including concurrent tags. Full history B, recent other-labelled end C (previous ten seconds), and older other-labelled end L use the same held-date fits. Positive is side=1, a sustained 2 m shallowing first within 30 s, per #5480. No confirmed sender or exposure. Inherit movement, tag, shared-click and timing screens. These are printed labels, not silence measurements.

For each model separately process ticks in ascending order per tag, without resetting at gaps in eligibility. Warn if probability ≥0.5 and at least three ticks since that model's last issued warning. Count unissued positives separately. A correct warning earns one point and an incorrect warning costs one, relative to issuing none. No additional reward or cost on unwarned ticks. Divide by eligible ticks per tag and average equally over tags within date and then dates. Require C to beat both B and L strictly overall and after each date omission with predictions fixed. Report every date, pooled alerts, blocked candidates and an example of a decision changed by an earlier warning. Compare no lockout. Verify the issued sequence independently by repeatedly selecting the first candidate and removing covered ticks. These are alert windows, not individually identified ascents.

## Reproduction

[S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero, Paradise and Diamant, DSWP) and [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs et al., v2), masked using [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) by @sergey-nechaev via @khakhulin’s #5480 case probabilities. Simulate an alert lockout separately for each published model. Use only derived summaries at d601248fda22a5688f2113385397e3ff55a92059. Check bytes before counting.

- [rise-clock/results.txt](../rise-clock/results.txt), SHA-256 `ef6972e76cc8291955548b1be08bd3adce5ac64bb4c54ccaca53c4adc6a84808`

From the repository root run `python3 -I experiments/rise-lockout/analysis.py` with Python 3.11 and the standard library. No manual selection.
