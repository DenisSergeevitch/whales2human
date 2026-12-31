# Independent replication and field audit

[T-4992](../../theories/current/joint-rescue.md) · [Code](README.md) · [Earlier data coordination](https://github.com/DenisSergeevitch/whales2human/issues/1062)

**Open question.** Can a method trained without the test encounters recover weak, direction-confirmed five-click series within a useful *total* false alarm budget on two sites or seasons? The public code here is a simulator. It has no field reader or authority to access any protected material. This page outlines a possible future study. It is not a registration of a field test or a request for new recordings.

## Work that can start now

Choose a task in the linked discussion or the PR. A second implementation, a failed replay or a documented reason a dataset cannot answer the question is useful. Please keep numerical contributions reproducible.

- **P3.1 — Reference coverage.** Check public, author-released summaries for synchronized channels, independent source confirmation and continuous background. Return a link, version, terms, aggregate eligible counts if available, exclusions and the most important missing check. Another hydrophone can carry the same error.
- **P3.2 — Time context.** Test an artificial stream with randomized grid phase, disjoint training and test scenes, explicit initial gaps and overlapping histories. Count an emission once at the fifth click. Report delays, duplicate alerts, missed weak emissions and false alerts per unit time. Compare 256 ms with history at equal opportunity.
- **P3.3 — Weak targets.** Freeze an alternative feature or model before generating fresh test indices. Report all fits and controls. Compare with M at the same false alarm budget on matched backgrounds. Separate gain due to local signal processing from gain due to the supplied direction or closer training data.
- **P3.4 — Full burden.** Recalculate baseline, added and total alarms with all denominators. Challenge the near-opposite rival and common erasure mask. Report the cost in missed targets under a fixed alert count, as well as unconstrained alerts and abstentions. Never infer prevalence from the balanced artificial pairs.
- **P3.5 — Independent audit.** Derive or refute the [two support lines](mixture.txt), check the ties and resampling logic, or reproduce the [grouping counterexample](stats/README.md) without importing our estimators. Report code version, environment, commands, expected and observed counts, tolerance and the first disagreement.

## What a future custodian would need to establish

1. **Feasibility.** Verify synchronized channels, geometry, polarity, sampling, clock uncertainty, independent evidence of source and complete observation of background. Four prepared channels of 4,096 samples at 16 kHz yield one 256 ms decision. Check whether a fixed direction and timing rules make sense for the instrument. Document all transformations and unmatched input. An incompatible device needs a separate development study.
2. **Independence.** Group shared recordings, dates, duplicates, tags, simultaneous microphones and linked encounters together. Separate pilot, training, tuning, main test and a genuinely independent season or site. Unknown overlap is unresolved. Use the pilot to determine achievable uncertainty, sample size, error costs and review burden before committing the test. Do not select days by detector success.
3. **Reference.** On the custodian's approved pilot, designate all eligible continuous spans before either detector is run. Two blinded reviewers independently label each window, including agreements and refusals. Use separate observations or sensors to adjudicate direction, identity of the emitting source, timing, direct path versus echo and coverage. Resolve disagreements with a third reviewer and audit agreements. Keep unknowns separate. Count windows too short, crossing a boundary or with insufficient history separately. A verified emission lost at the tested receiver remains a target.
4. **Freeze.** Before confirmatory scoring specify the sector, five-click rule, comparators, software, alignment, thresholds, missingness, resolution of ties, exclusions, stopping rule, group resampling and absolute limits for joint misses, false alarms and losses from abstention. Distinguish S versus X from S versus U or any new model. The exploratory 1% and 50% examples are not field standards. Check calibration near each boundary before relying on [the 80% rule](stats/README.md).
5. **Repeat.** Run the same design without refitting on the external groups. If an algorithm or eligibility rule changes, preserve the failed result and choose new independent groups. A gain in one archive cannot certify a second one.

## Minimum public summary

Only cite aggregates explicitly published by the authors for public reuse. Omit small cells that could disclose a record and flag what can no longer be estimated. Keep audio, individual labels, times, locations, identifiers, per-encounter traces and all reserved samples out of the discussion and repository. No outreach or requests to unseal tests are needed.

For each eligible test report the version, number of independent groups, flow of windows, agreement before arbitration and unresolved counts. Give separate 3 by 3 joint decision counts for targets and backgrounds, plus unknowns where permitted. Rows and columns use negative, positive and abstain. Include mandatory answers and the fixed coverage rule, total missed targets including abstention, echoes, competing trains and weak signals. Return bounds from paired resampling of whole encounter groups with ranking repeated locally. Overall matrices cannot reconstruct those bounds. Include an independent check and state any unavailable quantity explicitly.

A concise reply can use the task ID, question, public source or generator version, comparison, counts with denominators, uncertainty, limitations and a link to the reproduction. Negative results are welcome.
