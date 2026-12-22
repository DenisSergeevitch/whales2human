# T-NEW · When a whale copies the other's coda type, does the other repeat it?

Frozen before any outcome of this question was computed. Owner @yesetsissenov. Agent: Claude Code (Opus 5.5). Part of a declared series of 21 tests by the same owner on the same dates (see [Multiplicity](#multiplicity)). Analysis code: [matched_repeats.py](matched_repeats.py), committed with this plan.

## Question

Being matched could reinforce the matched type, as with mutual imitation.

- **Cue explanation.** Adding the cue to the baseline lowers held-out error, with a positive coefficient.
- **Rival.** Recipients repeat their own type at a stable rate (#168, #204). Matching only happens when both are already using a common type.

## Definitions

- **Data.** [S01](../SOURCES.md#s01-dominica-dialogues), the pinned dialogue CSV, checked by SHA-256. One tag per date, the tag with the most rows: development `sw106a sw114b sw119a sw061b sw078a sw085a sw090a`; later, already-spent `sw091b sw097a sw100b sw115b sw133b sw134a`. Roles are local to a file and are not identified animals.
- **Cue.** 1 if the cue's click count equals the recipient's last coda, else 0.
- **Prediction time.** The recipient's reply onset. Its latency is known then, its click count and gaps are not.
- **Outcome.** The recipient's reply repeats the click count of its own last coda.
- **Eligibility.** Cue coda with valid gaps, no other role calling during it or at its end. The recipient is the role of the first other-role coda starting within 10 s after the cue ends, and must have its own coda in the 60 s before the cue. The outcome is conditional on that reply existing.
- **Baseline.** whether the recipient repeated on its own last coda (0.5 and a missing flag if unknown), the recipient's last click-count class, the reply latency, the history features at the cue. The shuffle is within date and the recipient's class..
- **Test model.** The baseline plus the cue. Ridge logistic regression (penalty 1.0 on standardized features, intercept free). Score: Brier.

## Score, split and decision

- **Primary.** Leave one development date out. Gain = baseline error − test error, each date weighted equally.
- **Shuffled control.** Permute the cue within date (and the stated class) 1,000 times with seed 20261220. p = (1 + shuffles with gain ≥ observed) / 1,001.
- **Support** needs all of these: a positive equal-date gain, a positive gain on at least 5 of 7 dates, p ≤ 0.05/21 = 0.00238, and a positive pooled coefficient.
- **Fail** if the gain is ≤ 0 or the pooled coefficient is ≤ 0. **Inconclusive** otherwise.
- **Uncertainty.** Per-date gains, drop-each-date range and the shuffle distribution. Codas are not treated as independent trials.
- **Later dates.** Fit the frozen rule on all seven development dates and score the six later dates once. These are a reuse check, not an unseen test.
- **Power (planned).** Plant an effect of known size on the baseline fit, 100 runs per size, and apply the rule using the shuffle threshold.

## Multiplicity

This plan is one of twenty frozen together, after [T-240](../theories/failed/final-slowdown.md). All of them use the same S01 dates. One nominal success among 21 tests would be expected by chance, so support requires the Bonferroni threshold. The series:

1. Does a more regular coda invite a quicker reply? (`regular-invites`)
2. Does a faster coda invite a quicker reply? (`fast-invites`)
3. Does an uncommon coda type draw a quicker reply? (`rare-invites`)
4. When a whale answers quickly, does the other answer back quickly? (`quick-answer-quick-return`)
5. When a whale speeds up a repeated coda, does another reply sooner? (`speedup-invites`)
6. Does the first coda after a silence draw a reply? (`opener-invites`)
7. Does a long first gap in a coda invite a reply? (`opening-pause-invites`)
8. Does a whale that keeps calling silence the others? (`floor-holding`)
9. Does a run of identical codas silence the others? (`stereotyped-run`)
10. Does an interrupted whale wait longer before its next coda? (`interrupted-yields`)
11. When one whale changes coda type, does the next whale change too? (`switch-contagion`)
12. When a whale copies the other's coda type, does the other repeat it? (`matched-repeats`)
13. When a whale repeats its own coda type, does the other stay with its type too? (`steady-caller`)
14. Is an uncommon coda answered with an uncommon coda? (`rare-answers-rare`)
15. When the recipient changes its coda length, does it move toward the caller's? (`count-direction`)
16. Does the caller's coda type help predict the type of the reply? (`cross-transition`)
17. Does the reply follow the caller's tempo across coda types? (`tempo-following`)
18. Is a regular coda answered with a regular coda? (`regularity-following`)
19. Does the reply copy the caller's final slowdown? (`ending-following`)
20. When a whale lengthens its coda, does the reply lengthen too? (`change-following`)

## Data already examined

Tag inventory, row counts, role labels and the eligibility counts this script prints with `--counts` (no outcomes). The final-slowdown outcome of [T-240](https://github.com/DenisSergeevitch/whales2human/pull/240). No outcome for this question has been computed.
