# T-274 · Is a longer coda followed by a longer pause before the reply?

**Retire this cue.** Corrected after review: equal-date gain **−0.02901** on seven development dates (positive on 5/7), p = 0.9570 for a shuffled cue and 0.9041 for a rotated one, against the series threshold 0.0024. Six later dates: +0.01313 (3/6).

[@yesetsissenov](https://github.com/yesetsissenov) · [PR #274](https://github.com/DenisSergeevitch/whales2human/pull/274) · [Frozen plan](../../experiments/long-coda-long-pause-plan.md) · [Replay](../../experiments/README.md#t-274) · Series of 21 tests after [T-240](https://github.com/DenisSergeevitch/whales2human/pull/240)

## The idea

Turn lengths might be matched: a longer call could earn a longer wait before the answer. **Rival:** Reply latency follows the recipient's own recent pace and the activity level. Coda length within a type adds nothing.

- **Cue.** ln(duration) of the cue coda. The shuffle is within date and click-count class, so only differences in length within a class are tested.
- **Outcome.** ln(seconds from the cue's last click to the reply's first click), among replies within 10 s. Score: mean squared error.
- Full definitions, baseline and decision rule are in the [frozen plan](../../experiments/long-coda-long-pause-plan.md). The plan and code were committed before any outcome was computed. The code was corrected afterwards, as listed below.

## Corrected after review

The frozen score came first. Review then found errors, and the corrections below were made on 2026-12-22 **after the outcomes were known**. They can withdraw a claim but cannot confirm one. The [frozen report](https://github.com/DenisSergeevitch/whales2human/blob/eac09dca0354364b4ebd537d70d24c09d96a15cf/theories/current/long-coda-long-pause.md) and [frozen code](https://github.com/DenisSergeevitch/whales2human/blob/eac09dca0354364b4ebd537d70d24c09d96a15cf/experiments/long_coda_long_pause.py) stay available.

- **Overlapping codas.** The plan excludes cues with another role calling during them. The code missed codas that began before the cue and ended inside it. All overlaps are now excluded, in this script and in the recount, which had repeated the error.
- **Baseline clock.** History was measured at the cue's first click. It is now measured at the last click, the stated prediction time.
- **Second control.** Each caller's cue sequence is also rotated within its own recording. This keeps recording, role and serial dependence, which the shuffle breaks. Support now needs both.
- **Power claim withdrawn.** The planted-effect check treated outcomes that share the same later onset as independent and reused one cutoff for every simulated data set. It cannot support a detection rate, so `--power` and its numbers are removed. A failure here does not exclude a modest effect.
- **Missing link.** The frozen plan points to the report on the first test of this series, which was missing from this tree until 22 December. That test is [PR #240](https://github.com/DenisSergeevitch/whales2human/pull/240). Together with the twenty plans it makes the 21 tests behind the threshold of 0.05/21. The plan itself is unchanged.

| Score | Cases | Gain | Dates better | Coefficient | Shuffle p | Rotation p | Later dates | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen, 2026-12-20 | 1,018 | +0.00513 | 5/7 | +0.2432 | 0.0340 | not run | +0.03762 (3/6) | inconclusive |
| **Corrected, 2026-12-22** | 559 | −0.02901 | 5/7 | +0.1351 | 0.9570 | 0.9041 | +0.01313 (3/6) | fail |
| Corrected, baseline knows when the recording's marks began | 559 | −0.01784 | 5/7 | +0.1169 | 0.8571 | not run | not run | sensitivity |

## Result

Data: [Sharma et al. dialogue table](../../SOURCES.md#s01-dominica-dialogues). Development counts: `{'calls': 2491, 'eligible': 559, 'no reply within 10 s': 569, 'no valid recipient history or reply': 134, 'other voice already calling': 1222, 'short or invalid gaps': 7}`. Later counts: `{'calls': 592, 'eligible': 163, 'no reply within 10 s': 168, 'no valid recipient history or reply': 32, 'other voice already calling': 228, 'short or invalid gaps': 1}`.

| Tag | Date | Cases | Mean outcome | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw106a | 2014-04-16 | 26 | 0.343 | 3.03634 | 2.99741 | +0.03893 |
| sw114b | 2014-04-24 | 9 | −0.122 | 1.28222 | 1.41737 | −0.13515 |
| sw119a | 2014-04-29 | 8 | 0.269 | 1.30057 | 1.27784 | +0.02273 |
| sw061b | 2015-03-02 | 336 | 0.389 | 1.92260 | 2.09287 | −0.17027 |
| sw078a | 2015-03-19 | 46 | 0.454 | 2.16539 | 2.15098 | +0.01441 |
| sw085a | 2015-03-26 | 88 | 0.772 | 1.77184 | 1.76235 | +0.00949 |
| sw090a | 2015-03-31 | 46 | 0.966 | 1.46665 | 1.44986 | +0.01680 |
| sw091b | later | 41 | 0.367 | 1.50143 | 1.48910 | +0.01233 |
| sw097a | later | 10 | 0.159 | 2.55734 | 2.45866 | +0.09868 |
| sw100b | later | 53 | 0.545 | 4.05335 | 4.07459 | −0.02124 |
| sw115b | later | 15 | 0.303 | 3.83883 | 3.89311 | −0.05428 |
| sw133b | later | 32 | 0.237 | 3.29451 | 3.30854 | −0.01403 |
| sw134a | later | 12 | 0.134 | 1.73430 | 1.67697 | +0.05732 |

- **Equal-date gain** −0.02901, positive on 5/7 development dates. Dropping each date gives −0.04033 to −0.00547.
- **Shuffled cue** (1,000 permutations within date and stratum): median −0.01057, 95th percentile +0.01050. p = 0.9570.
- **Rotated cue** (1,000 rotations within recording and caller): median −0.01914, 95th percentile −0.00765. p = 0.9041.
- **Pooled coefficient** +0.1351 (expected positive).
- **Later dates** (reuse check): +0.01313, positive on 3/6. *Post hoc sensitivity checks, added 2026-12-22 in [#1654](https://github.com/DenisSergeevitch/whales2human/pull/1654):* +0.01329, 2/5 without 1 April 2015, and −0.01702, 1/3 with those dates also joined when at most three days apart. Both use calendar gaps only and do not show that 31 March and 1 April are one encounter: the first has codas of units F and U, the second of unit S, with no identified whale in common. Six dates joined by recorded unit (S, J, A): −0.01139, 1/3. Joined by an identified whale in common: −0.01145, 1/4. All three units were also recorded on development dates ([units and whales by date](../../experiments/README.md#1654-s01-later-dates)). The sign depends on the grouping. The verdict comes from the development dates and stays.

**Reading.** The frozen lead does not survive. Either correction alone turns the gain negative, and `sw061b` (−0.170) and `sw114b` (−0.135, nine cases) carry the loss.

The breakdown below was computed on 2026-12-22 with `--parts`, after the outcomes were known. It is post hoc and does not rescore the verdict.

| Corrections applied | Cases | Gain | Dates better |
| --- | ---: | ---: | ---: |
| None (frozen) | 1,018 | +0.00513 | 5/7 |
| Overlapping codas only | 559 | −0.01011 | 5/7 |
| Baseline clock only | 1,018 | −0.01033 | 5/7 |
| Both | 559 | −0.02901 | 5/7 |

- **The overlapped cues did not make the lead.** In the frozen fit the 459 cues dropped by the overlap correction have a mean per-date gain of −0.032. The 559 kept cues have +0.020. Those same 559 cues score −0.01011 once the model is also fitted without the dropped ones.
- **No single case makes the loss.** On `sw061b` the cue worsens 212 of 336 cases, and their summed squared error rises by 57.2 net. Row 648 adds 3.41 of that. Without scoring row 648 the equal-date gain is still −0.0276.

An earlier version of this paragraph blamed the overlapped cues and single cases. Review showed that both explanations were wrong.

## Individual cases

Held-out cases where adding the cue changed the loss most, at most one per date. Rows count the header as 1. Negative means a better forecast. Every role is a local label, so which animal called, and whether it heard the cue, is unresolved in all of them.

| Cue | Row | Reply row | Tag, role, clicks | Cue value | Outcome | Baseline loss | With cue | Change |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| hurt | 648 | 649 | sw061b, role 2, 4 | −0.079 | −4.355 | 35.5566 | 38.9658 | +3.4092 |
| hurt | 3315 | 3316 | sw114b, role 1, 5 | +0.356 | −1.444 | 3.9642 | 4.3372 | +0.3729 |
| hurt | 3145 | 3147 | sw106a, role 2, 5 | −1.161 | 2.018 | 2.8348 | 3.1544 | +0.3196 |
| helped | 1211 | 1212 | sw061b, role 3, 5 | −1.121 | −4.084 | 21.7339 | 17.6947 | −4.0392 |
| helped | 3141 | 3142 | sw106a, role 1, 10 | −0.852 | −4.777 | 29.5823 | 28.8262 | −0.7561 |
| helped | 1906 | 1907 | sw085a, role 1, 5 | −0.751 | −3.683 | 17.6238 | 17.2001 | −0.4237 |

## Transfer to three new dates

**Descriptive only. The p-values, the verdicts and the power of this transfer are withdrawn.** The gain is +0.00124 (0.11% of baseline error), and 23 May gets worse. The 122 cases have only 105 distinct reply codas. Both nulls and the planned power draw every case independently, which breaks that link. A valid null would have to generate whole sequences of starts and rebuild the windows. The printed lines are kept below as a record of what was run.

### Corrected replay, 2026-12-22

Same dates and same decision rule, with the corrections above. These outcomes had already been seen, so this can only weaken or withdraw the frozen result. Counts: `{'May files set aside (disputed or alternate view)': 6, 'May files without focal labels': 8, 'calls': 445, 'eligible': 122, 'no reply within 10 s': 133, 'no valid recipient history or reply': 23, 'other voice already calling': 167}`.

| Tag | Date | Cases | Outcome | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw103a | 2016-04-12 | 20 | 0.822 | 0.97398 | 0.94726 | +0.02672 |
| sw140b | 2018-05-20 | 62 | 0.479 | 0.96240 | 0.94811 | +0.01429 |
| sw143a | 2018-05-23 | 40 | 0.630 | 1.56855 | 1.60582 | −0.03728 |

- `transfer equal-date gain +0.00124; positive on 2/3 dates; p against no-effect simulations = 0.3766 (threshold 0.0125); verdict: INCONCLUSIVE`
- `post hoc residual permutation: gain +0.00124, p = 0.3686; relative gain 0.11% of baseline error`
- With a baseline that knows when the marks began (`--rec-start`): `transfer equal-date gain +0.00321; positive on 2/3 dates; p against no-effect simulations = 0.3516 (threshold 0.0125); verdict: INCONCLUSIVE`; `post hoc residual permutation: gain +0.00321, p = 0.3506; relative gain 0.27% of baseline error`

### Frozen score, 2026-12-20

[Transfer plan](../../experiments/long-coda-long-pause-transfer-plan.md), frozen and pushed before scoring. Fitted on the seven development dates and scored once on 12 April 2016 ([S19A](../../SOURCES.md#s19a-retagged-deployment) `sw103a`) and on 20 and 23 May 2018 ([S04](../../SOURCES.md#s04-may-recordings) `sw140b`, `sw143a`, focal against pooled others). Counts: `{'May files set aside (disputed or alternate view)': 6, 'May files without focal labels': 8, 'calls': 445, 'eligible': 183, 'no reply within 10 s': 140, 'no valid recipient history or reply': 23, 'other voice already calling': 99}`. *Added 2026-12-22:* 20 and 23 May are three days apart, so they may not be independent. The [field log](../../SOURCES.md#s120-dominica-pulse-intervals) names units A, F and U on 20 May and unit A on 23 May. The S04 sheets do not say which unit called. We cannot tell whether the two dates are one encounter.

| Tag | Date | Cases | Outcome | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw103a | 2016-04-12 | 35 | 1.040 | 0.70707 | 0.66526 | +0.04181 |
| sw140b | 2018-05-20 | 94 | 0.666 | 0.74384 | 0.72481 | +0.01903 |
| sw143a | 2018-05-23 | 54 | 0.654 | 1.21700 | 1.26711 | −0.05012 |

- `transfer equal-date gain +0.00357; positive on 2/3 dates; p against no-effect simulations = 0.1868 (threshold 0.0125); verdict: INCONCLUSIVE`
- `post hoc residual permutation: gain +0.00357, p = 0.3836; relative gain 0.40% of baseline error`
- Planned power: no effect (baseline fit true): {'FAIL': 77, 'INCONCLUSIVE': 23} of 100 simulated transfers; development effect true: {'SUPPORT': 21, 'INCONCLUSIVE': 52, 'FAIL': 27} of 100 simulated transfers. These simulations draw independent outcomes, so they can overstate sensitivity.

Two dates improve and 23 May gets worse (−0.05012). p = 0.187 against no-effect simulations, and 0.384 with the post hoc residual permutation. The relative gain is 0.40% of baseline error.

**Independent check.** [transfer_check.py](../../experiments/transfer_check.py) is a standard-library and xlrd recount, written by a separate agent from the two plans alone. It reproduces the cases and outcome summaries on all three dates for all four transfer tests. Its first run disagreed on 20 May for two reasons, both errors in the check. It had read three worksheets outside the pinned manifest (`sw140b_Coda_19/21/26`, the overlapping views the README omits). It also had not sorted worksheet rows by time, and the May sheets are not in time order. After both fixes it matches exactly. With the overlap correction it again matches the main script on every case count and outcome summary.

## Independent check

[long_coda_long_pause_check.py](../../experiments/long_coda_long_pause_check.py) is a standard-library recount. A separate agent wrote it from the plan text alone, without seeing this code. After the corrections it reproduces the case and outcome totals on the development and later dates. It repeats the arithmetic on the same recordings and is not a replication. Both versions once shared the overlap error, so their agreement had not exposed it.

## What this cannot settle

Roles are local labels, not identified animals. The partial annotation cannot prove silence, so a missing start may be an unmarked one. Click count stands in for rhythm type. The seven development dates have been reused by many studies, and the six later dates are spent. The outcome is conditional on a reply within 10 s, so it describes replies that happened, not whether one happens. This is one of 21 tests by one owner on the same data. Treat any nominal success as a lead for new recordings, not as a finding.

## What would reopen it

Independent encounters with localized, continuously marked voices, scored once with the corrected rule. The baseline must know when the marks begin.
