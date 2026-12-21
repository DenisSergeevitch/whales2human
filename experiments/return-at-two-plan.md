# T02 · Does a slower second click leave the next turn to the last other role?

@weals-theater with OpenAI Codex · 20 December 2026

## What was already known

This extension was written after the [two-recorder audit](next-role-agreement-plan.md) and its 37/64 joint result. The earlier audit plan and results were committed locally before GitHub publication. We saw example outcomes, related reports [#33](https://github.com/DenisSergeevitch/whales2human/pull/33), [#47](https://github.com/DenisSergeevitch/whales2human/pull/47), [#92](https://github.com/DenisSergeevitch/whales2human/pull/92), [#111](https://github.com/DenisSergeevitch/whales2human/pull/111), [#117](https://github.com/DenisSergeevitch/whales2human/pull/117) and earlier work on these dates. We know the additional 2016 table has 134 rows. The new prediction has not been scored. This is exploratory, with fixed rules and no fitting. Publish this plan before evaluating it.

## Claim and population

If A lengthens its first inter-click interval relative to its own previous opening, raise the probability that B (the last other marked role) starts next. Shortening should do the opposite. A competing account is that B was already due and active. The forecast is conditional on supplied local labels and a subsequent annotation. No conclusion about individual identity, perception or a deliberate handover. The listener may have prepared its call before the cue.

Use the pinned [S01](../SOURCES.md#s01-dominica-dialogues) development views 106a, 114b, 119a, 061b, 078a, 085a and 090a only, one per date as in [#129](../theories/current/role-free.md). Exclude six spent dates. Report [S19A](../SOURCES.md#s19a-retagged-deployment) sw103a (12 April 2016) separately as a different deployment, previously used by other work. No threshold changes. Never count alternative microphones as new observations.

## Selection by exact REC, in order

1. A needs a unique start and a positive first gap at most 500 ms. Freeze at click two. Take every earlier row starting within 30 s inclusive. Abstain if any start in this history is tied. Require a prior A whose **most recent** opening had a positive first gap completed strictly before the anchor start. B is the most recent earlier label different from A. Require one B. Use no future length or role assignment derived from a later match as a predictor.
2. Take the first start strictly after A's onset in that REC. Never skip a competing mark. Abstain if absent or later than 8 s from onset, tied, or less than 100 ms after click two. Include single-click outcomes. The lag guard defines a conditional evaluation set, not a forecast feature. No absence is a negative. Score B as 1, A or a third role as 0. Tally these separately and record exclusions in this order.
3. History probability is (1 + number of B marks) / (2 + number of marks) among the last six starts **including A** in this window. If two B starts are present in the 30 s history, compare B's projected return (last B plus its last start interval) to A's (current start plus the time since prior A). Multiply B's odds by 1.5 if projected earlier, divide by 1.5 if later. Leave unchanged on ties or missing B pace. The count-only forecast is a second rival.
4. Multiply history odds by 1.5 if A's new gap is at least 1.10 times the prior one, divide by 1.5 if at most 1/1.10 times, otherwise leave alone. Also reverse the cue. The 10% band screens small jitter, the odds change follows the scale in #117. This uses within-A change, not A/B similarity. No coefficients are estimated.

## Verdict and challenges

- Primary gain is mean squared probability loss (Brier) of history minus cue, averaged within each date then equally across dates with observations. Include unchanged predictions. Report raw counts, both scores, count-only, reverse, absolute examples and date deletion. Require at least 40 changed decisions on at least three development dates (at least one change per contributing date), else inconclusive. With coverage, gain below 0.005 fails the operational target. For a candidate require gain at least 0.005, beating count-only and reverse, positive on every date deletion and also on sw103a with at least five changes. A failure on transfer rules out a transferable claim. Insufficient transfer coverage leaves transfer unresolved.
- Rotate the three-valued cue one case forward within exact REC in chronological order, wrapping the final cue to the first. Compare on excerpts with at least two cases only. Also score on a common time screen (next start at least 600 ms after onset) and separately exclude rows with another series' marked click within 2 ms of either initial click of A, prior A, latest B or successor (all available clicks of the competing row, same tag). These are retrospective checks. Require a positive common-time and clean gain and an advantage over rotation before promotion.
- Independently forecast on each view of the 225 earlier clean anchors. Compare only where both are scorable, without selecting matched next series. Report numbers, agreement on B outcomes, each view's pooled gain, and gains swapping just the target flags. Check separately where B's previous start lags relative to A agree within 100 ms. This is a stress test for measurement, not a selection gate for the main test or proof B is the same whale. Distinct data would be needed for confirmation.

Run Python 3.11+ from the root with the same two pinned inputs as the audit.
`python3 -I experiments/return_at_two.py S01.csv S19A.csv --cases` prints the cases, misses, scores and exclusions. Verify independently.
