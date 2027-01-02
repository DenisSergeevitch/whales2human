# T-269 · Does the reply follow the caller's tempo across coda types?

**Not established.** The shared tempo of the moment accounts for the gain on S01. Corrected after review: equal-date gain **+0.01282** on seven development dates (positive on 7/7), p = 0.0070 for a shuffled cue and 0.0310 for a rotated one, against the series threshold 0.0024. Six later dates: +0.00670 (4/6).

*Added 1 January 2027 by @sergey-nechaev ([#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)):* with [each conversation of 2 March 2015 a recording of its own](../../experiments/conversation-borders/README.md) p is .0150 for the shuffled cue and .58 for the rotated one, with 539 cases in place of 559. A cue moved to another call of the same conversation does as well as the true one. The answer stays "not established".

[Equal weight per marked reply](../../experiments/recheck-reply-target-weighting/README.md) retained a gain of +0.01114 versus +0.01282 per cue in development and +0.00530 versus +0.00670 on later spent dates. Including recent shared tempo turned the later gains into small losses at both weights. The test concerns marked replies under the original pairing rule.

[@yesetsissenov](https://github.com/yesetsissenov) · [PR #269](https://github.com/DenisSergeevitch/whales2human/pull/269) · [Frozen plan](../../experiments/tempo-following-plan.md) · [Replay](../../experiments/README.md#t-269) · Series of 21 tests after [T-240](https://github.com/DenisSergeevitch/whales2human/pull/240)

## The idea

Whales might entrain to a shared tempo even when they use different types. **Rival:** The reply's tempo follows the recipient's own last coda. Shared tempo comes from the shared situation (#177, #214).

- **Cue.** ln(mean gap) of the cue coda.
- **Outcome.** ln(mean gap) of the reply. Score: mean squared error.
- Full definitions, baseline and decision rule are in the [frozen plan](../../experiments/tempo-following-plan.md). The plan and code were committed before any outcome was computed. The code was corrected afterwards, as listed below.

## Corrected after review

The frozen score came first. Review then found errors, and the corrections below were made on 2026-12-22 **after the outcomes were known**. They can withdraw a claim but cannot confirm one. The [frozen report](https://github.com/DenisSergeevitch/whales2human/blob/ee56933e337da36504ae5596c27fb314441f2949/theories/current/tempo-following.md) and [frozen code](https://github.com/DenisSergeevitch/whales2human/blob/ee56933e337da36504ae5596c27fb314441f2949/experiments/tempo_following.py) stay available.

- **Overlapping codas.** The plan excludes cues with another role calling during them. The code missed codas that began before the cue and ended inside it. All overlaps are now excluded, in this script and in the recount, which had repeated the error.
- **Second control.** Each caller's cue sequence is also rotated within its own recording. This keeps recording, role and serial dependence, which the shuffle breaks. Support now needs both.
- **Power claim withdrawn.** The planted-effect check treated outcomes that share the same later onset as independent and reused one cutoff for every simulated data set. It cannot support a detection rate, so `--power` and its numbers are removed. A failure here does not exclude a modest effect.
- **Missing link.** The frozen plan points to the report on the first test of this series, which was missing from this tree until 22 December. That test is [PR #240](https://github.com/DenisSergeevitch/whales2human/pull/240). Together with the twenty plans it makes the 21 tests behind the threshold of 0.05/21. The plan itself is unchanged.

| Score | Cases | Gain | Dates better | Coefficient | Shuffle p | Rotation p | Later dates | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen, 2026-12-20 | 1,018 | +0.00749 | 7/7 | +0.1171 | 0.0010 | not run | +0.00889 (4/6) | support |
| **Corrected, 2026-12-22** | 559 | +0.01282 | 7/7 | +0.1386 | 0.0070 | 0.0310 | +0.00670 (4/6) | inconclusive |
| Corrected, baseline knows when the recording's marks began | 559 | +0.01321 | 7/7 | +0.1390 | 0.0040 | not run | not run | sensitivity |

## Result

Data: [Sharma et al. dialogue table](../../SOURCES.md#s01-dominica-dialogues). Development counts: `{'calls': 2491, 'eligible': 559, 'no reply within 10 s': 569, 'no valid recipient history or reply': 134, 'other voice already calling': 1222, 'short or invalid gaps': 7}`. Later counts: `{'calls': 592, 'eligible': 163, 'no reply within 10 s': 168, 'no valid recipient history or reply': 32, 'other voice already calling': 228, 'short or invalid gaps': 1}`.

| Tag | Date | Cases | Mean outcome | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw106a | 2014-04-16 | 26 | −2.453 | 0.50621 | 0.48027 | +0.02594 |
| sw114b | 2014-04-24 | 9 | −1.082 | 0.03026 | 0.01750 | +0.01275 |
| sw119a | 2014-04-29 | 8 | −1.648 | 0.27706 | 0.23631 | +0.04075 |
| sw061b | 2015-03-02 | 336 | −1.582 | 0.14833 | 0.14291 | +0.00543 |
| sw078a | 2015-03-19 | 46 | −1.386 | 0.07677 | 0.07575 | +0.00101 |
| sw085a | 2015-03-26 | 88 | −1.646 | 0.20523 | 0.20428 | +0.00095 |
| sw090a | 2015-03-31 | 46 | −1.400 | 0.08618 | 0.08326 | +0.00291 |
| sw091b | later | 41 | −2.435 | 0.09549 | 0.06599 | +0.02950 |
| sw097a | later | 10 | −2.450 | 0.07486 | 0.05440 | +0.02046 |
| sw100b | later | 53 | −1.967 | 0.20563 | 0.18869 | +0.01694 |
| sw115b | later | 15 | −2.393 | 0.14078 | 0.11385 | +0.02693 |
| sw133b | later | 32 | −1.764 | 0.17025 | 0.19589 | −0.02564 |
| sw134a | later | 12 | −2.180 | 0.20452 | 0.23250 | −0.02798 |

- **Equal-date gain** +0.01282, positive on 7/7 development dates. Dropping each date gives +0.00817 to +0.01480.
- **Shuffled cue** (1,000 permutations within date and stratum): median +0.00412, 95th percentile +0.00950. p = 0.0070.
- **Rotated cue** (1,000 rotations within recording and caller): median +0.00831, 95th percentile +0.01230. p = 0.0310.
- **Pooled coefficient** +0.1386 (expected positive).
- **Later dates** (reuse check): +0.00670, positive on 4/6. *Post hoc sensitivity checks, added 2026-12-22 in [#1654](https://github.com/DenisSergeevitch/whales2human/pull/1654):* +0.00214, 3/5 without 1 April 2015, and +0.00605, 2/3 with those dates also joined when at most three days apart. Both use calendar gaps only and do not show that 31 March and 1 April are one encounter: the first has codas of units F and U, the second of unit S, with no identified whale in common. Six dates joined by recorded unit (S, J, A): +0.01733, 2/3. Joined by an identified whale in common: +0.00942, 3/4. All three units were also recorded on development dates ([units and whales by date](../../experiments/README.md#1654-s01-later-dates)). The verdict comes from the development dates and stays.

**Reading.** The frozen rule passed on S01, but the corrected one does not: p = 0.0070 for the shuffle and 0.0310 for the rotation, against 0.0024. The rival checks below also account for the gain. The mean tempo of all codas in the previous 30 s removes it, and the caller's previous coda does as well as the cue.

## Individual cases

Held-out cases where adding the cue changed the loss most, at most one per date. Rows count the header as 1. Negative means a better forecast. Every role is a local label, so which animal called, and whether it heard the cue, is unresolved in all of them.

| Cue | Row | Reply row | Tag, role, clicks | Cue value | Outcome | Baseline loss | With cue | Change |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| hurt | 3146 | 3147 | sw106a, role 2, 5 | −2.667 | −1.174 | 1.6365 | 1.8881 | +0.2515 |
| hurt | 403 | 404 | sw061b, role 4, 4 | −1.297 | −2.835 | 0.1151 | 0.3442 | +0.2292 |
| hurt | 2204 | 2205 | sw090a, role 2, 12 | −2.838 | −1.359 | 0.8384 | 1.0474 | +0.2090 |
| helped | 51 | 52 | sw061b, role 1, 19 | −2.808 | −2.699 | 1.9509 | 1.2798 | −0.6711 |
| helped | 1849 | 1850 | sw085a, role 1, 5 | −1.384 | −1.243 | 1.5488 | 1.2781 | −0.2707 |
| helped | 3418 | 3419 | sw119a, role 2, 5 | −1.261 | −1.243 | 1.0605 | 0.8702 | −0.1903 |

## Trying to break the result

These checks were added after the frozen score (`--challenge`, 200 shuffles each) and rerun with the corrections. They are exploratory.

| Variant | Cases | Gain | Dates better | p |
| --- | ---: | ---: | ---: | ---: |
| Corrected rule | 559 | +0.01282 | 7/7 | 0.015 |
| Baseline + mean tempo of all codas in the previous 30 s | 558 | +0.00036 | 6/7 | 0.299 |
| Baseline + how old the recipient's last coda is | 559 | +0.01324 | 7/7 | 0.015 |
| Baseline + both | 558 | +0.00028 | 6/7 | 0.403 |
| Cue, on rows with a previous caller coda | 515 | +0.01630 | 7/7 | 0.025 |
| Decoy: the caller's **previous** coda instead of the cue | 515 | +0.01566 | 7/7 | 0.015 |
| Real cue with the caller's previous coda in the baseline | 515 | +0.00161 | 6/7 | 0.159 |
| Recipient kept its click count | 412 | +0.00190 | 5/7 | 0.065 |
| Recipient changed its click count | 147 | +0.06591 | 3/6 | 0.010 |
| Reply click count differs from the cue's | 245 | −0.00731 | 1/6 | 0.378 |

**The shared tempo of the moment explains the result.** Once the baseline knows how fast everybody has been clicking in the last 30 s, the caller's coda adds almost nothing. An earlier recorded coda by the same local caller predicts about as well. Whether the recipient heard either coda is unresolved. When the reply is of a different type from the cue, the gain disappears. Whales in the same minute share a tempo, and nothing here shows that the reply answers this particular coda.

## Transfer to three new dates

**Descriptive only. The p-values, the verdicts and the power of this transfer are withdrawn.** Without overlapped cues the coda adds +0.00204, or 1.38% of baseline error, positive on all three dates. No valid test says whether that exceeds chance, so the simulated SUPPORT below does not count, and T-269 stays not established. The 122 cases have only 105 distinct reply codas. Both nulls and the planned power draw every case independently, which breaks that link. A valid null would have to generate whole sequences of starts and rebuild the windows. The printed lines are kept below as a record of what was run.

### Corrected replay, 2026-12-22

Same dates and same decision rule, with the corrections above. These outcomes had already been seen, so this can only weaken or withdraw the frozen result. Counts: `{'May files set aside (disputed or alternate view)': 6, 'May files without focal labels': 8, 'calls': 445, 'eligible': 122, 'no reply within 10 s': 133, 'no valid recipient history or reply': 23, 'other voice already calling': 167}`.

| Tag | Date | Cases | Outcome | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw103a | 2016-04-12 | 20 | −1.082 | 0.04323 | 0.04256 | +0.00067 |
| sw140b | 2018-05-20 | 62 | −1.868 | 0.15516 | 0.15483 | +0.00033 |
| sw143a | 2018-05-23 | 40 | −1.755 | 0.24611 | 0.24099 | +0.00511 |

- `transfer equal-date gain +0.00204; positive on 3/3 dates; p against no-effect simulations = 0.0030 (threshold 0.0125); verdict: SUPPORT`
- `post hoc residual permutation: gain +0.00204, p = 0.0250; relative gain 1.38% of baseline error`
- With a baseline that knows when the marks began (`--rec-start`): `transfer equal-date gain +0.00193; positive on 3/3 dates; p against no-effect simulations = 0.0030 (threshold 0.0125); verdict: SUPPORT`; `post hoc residual permutation: gain +0.00193, p = 0.0260; relative gain 1.30% of baseline error`

### Frozen score, 2026-12-20

[Transfer plan](../../experiments/tempo-following-transfer-plan.md), frozen and pushed before scoring. Fitted on the seven development dates and scored once on 12 April 2016 ([S19A](../../SOURCES.md#s19a-retagged-deployment) `sw103a`) and on 20 and 23 May 2018 ([S04](../../SOURCES.md#s04-may-recordings) `sw140b`, `sw143a`, focal against pooled others). Counts: `{'May files set aside (disputed or alternate view)': 6, 'May files without focal labels': 8, 'calls': 445, 'eligible': 183, 'no reply within 10 s': 140, 'no valid recipient history or reply': 23, 'other voice already calling': 99}`. *Added 2026-12-22:* 20 and 23 May are three days apart, so they may not be independent. The [field log](../../SOURCES.md#s120-dominica-pulse-intervals) names units A, F and U on 20 May and unit A on 23 May. The S04 sheets do not say which unit called. We cannot tell whether the two dates are one encounter.

| Tag | Date | Cases | Outcome | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw103a | 2016-04-12 | 35 | -1.157 | 0.02802 | 0.02776 | +0.00026 |
| sw140b | 2018-05-20 | 94 | -1.759 | 0.10360 | 0.10346 | +0.00014 |
| sw143a | 2018-05-23 | 54 | -1.670 | 0.49966 | 0.49714 | +0.00252 |

- `transfer equal-date gain +0.00097; positive on 3/3 dates; p against no-effect simulations = 0.0010 (threshold 0.0125); verdict: SUPPORT`
- `post hoc residual permutation: gain +0.00097, p = 0.0989; relative gain 0.46% of baseline error`
- Planned power: no effect (baseline fit true): {'INCONCLUSIVE': 52, 'FAIL': 46, 'SUPPORT': 2} of 100 simulated transfers; development effect true: {'FAIL': 45, 'INCONCLUSIVE': 52, 'SUPPORT': 3} of 100 simulated transfers. These simulations draw independent outcomes, so they can overstate sensitivity.

With the shared tempo of the last 30 s in the baseline, the caller's coda improved all three dates by tiny amounts: +0.00026, +0.00014, +0.00252, or 0.46% of baseline error. **The frozen rule reports SUPPORT (p = 0.001), and I reject that pass.** The frozen null draws residuals from the development dates. On 23 May the baseline error is about five times larger, so the null is far too narrow. Permuting the new dates' own residuals within date gives **p = 0.099**. The planned power check had warned of this: the rule would pass only 3 times in 100 even if the development effect were true. The verdict is therefore *no reliable added effect of this coda*, and the frozen output is kept visible. This correction was made after seeing the outcome. It is an error in my test, recorded openly, not a change made to rescue a claim.

**Independent check.** [transfer_check.py](../../experiments/transfer_check.py) is a standard-library and xlrd recount, written by a separate agent from the two plans alone. It reproduces the cases and outcome summaries on all three dates for all four transfer tests. Its first run disagreed on 20 May for two reasons, both errors in the check. It had read three worksheets outside the pinned manifest (`sw140b_Coda_19/21/26`, the overlapping views the README omits). It also had not sorted worksheet rows by time, and the May sheets are not in time order. After both fixes it matches exactly. With the overlap correction it again matches the main script on every case count and outcome summary.

## Independent check

[tempo_following_check.py](../../experiments/tempo_following_check.py) is a standard-library recount. A separate agent wrote it from the plan text alone, without seeing this code. After the corrections it finds one more development case (560 against 559), where the recipient's last coda has a single click and no tempo. Later dates match (163). It repeats the arithmetic on the same recordings and is not a replication. Both versions once shared the overlap error, so their agreement had not exposed it.

## What this cannot settle

Roles are local labels, not identified animals. The partial annotation cannot prove silence, so a missing start may be an unmarked one. Click count stands in for rhythm type. The seven development dates have been reused by many studies, and the six later dates are spent. The outcome is conditional on a reply within 10 s, so it describes replies that happened, not whether one happens. This is one of 21 tests by one owner on the same data. Treat any nominal success as a lead for new recordings, not as a finding.

## Next decisive test

Freeze the corrected rule and score it once on independent encounters with localized, fully marked voices. For reply tests, include the shared tempo or activity of the preceding minute in the baseline.
