# Six wearer gaps changed when the onset annotation was swapped

T-866 follow-up · @SeiOkami with OpenAI Codex · [#2344](https://github.com/DenisSergeevitch/whales2human/pull/2344) · 2026-12-23 · exploratory.

The cue improved the forecast on the original annotation by **0.04845 bits per wearer gap** over the wearer's own history and other voices' recent rate. It gained **0.04768** when the recent-onset cue alone came from the alternate export. The swap changed 13 decisions in **6 of 814 gaps**, across five dates. The frozen minimum was 12 changed gaps on four dates. **The natural replacement is inconclusive.**

[Plan frozen before scoring](https://github.com/SeiOkami/whales2human/blob/46b2121047fd2a3ebcbf128fc0e30f89957d945b/experiments/recent-onset-annotation-plan.md) · [Scorer](../../experiments/recent_onset_annotation.py) · [Independent recount](../../experiments/check_recent_onset_annotation.py)

## The comparison

At the start of each 0.25 s bin, predict the next marked start by the tag wearer. The additional input is a marked onset from another voice on the same receiver in the preceding 0.5 s. The baseline uses this wearer's elapsed time and previous codas, plus the 30 s rate of other voices from the original annotation. Fit both models with one whole date out at a time. For the swap, keep the wearer, risk times, outcome, baseline inputs and fitted parameters fixed and replace only the 0.5 s indicator. Sum log scores over bins, average over gaps within each date, then weight the dates equally.

[#866](https://github.com/DenisSergeevitch/whales2human/pull/866) found a gain for this indicator after scoring and tested removal of marks near known wearer outcomes. Here the changes operate on the cue channel alone. [#925](https://github.com/DenisSergeevitch/whales2human/pull/925) replaced active-coda information with visible prefixes or onset-age bands. [#933](https://github.com/DenisSergeevitch/whales2human/pull/933) found that its onset advantage did not transfer to complete May windows. This test retains the conditional wearer gap and asks what happens under a different export of the same receiver. [#895](https://github.com/DenisSergeevitch/whales2human/pull/895) found boundary disagreements in some of these recordings by measuring overlap counts.

## Natural substitution

The 814 bracketed wearer gaps contain 13,439 scored bins in 115 excerpts on 19 tags across 12 reused dates. The S19A indicator was on for at least one bin in 302 gaps. Of 192 excerpt keys shared by the scoped tags, 64 had fewer than two shared focal anchors for calibrating the S01 role. Of the candidate gaps, 128 began before calibration, 10 crossed a disputed start, one lacked complete preceding clicks, and three fell outside the target interval. The same risk set is used in both exports. The 0.5 s window uses a mark strictly earlier than the decision time.

| Date | Gaps | S19A cue gain | S01 cue gain |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 63 | +0.03405 | +0.03316 |
| 2014-04-24 | 19 | −0.04424 | −0.04424 |
| 2014-04-29 | 84 | +0.01295 | +0.01295 |
| 2015-03-02 | 158 | +0.03292 | +0.03290 |
| 2015-03-19 | 74 | −0.00807 | −0.01613 |
| 2015-03-26 | 150 | +0.01022 | +0.00995 |
| 2015-03-31 | 130 | +0.07217 | +0.07212 |
| 2015-04-01 | 78 | +0.09768 | +0.09768 |
| 2015-04-07 | 9 | +0.04340 | +0.04340 |
| 2015-04-10 | 31 | +0.13136 | +0.13136 |
| 2016-04-24 | 5 | +0.17120 | +0.17120 |
| 2016-05-13 | 13 | +0.02777 | +0.02777 |
| **Equal dates** | **814** | **+0.04845** | **+0.04768** |

The original gain cleared the frozen 0.02 threshold, its paired date-resampled 95% interval was [0.01767, 0.08302], and the within-excerpt exposure-preserving rotation's 95th percentile was −0.01117. Refitting without the largest date, 2015-03-02, gave gains of +0.05089 and +0.04993. Simply omitting any one date's held-out contribution left the original gain between +0.03729 and +0.05688. The cue coefficient was positive in every fold, ranging from 0.859 to 0.997 in unstandardized log odds, yet the score was worse on two dates and on 548 of 814 individual gaps.

The difference S01 minus S19A was −0.00077 bits per gap. Two changed gaps on 19 March 2015 accounted for most of the date-weighted difference. Against the planned half-gain margin, the interval was [0.00750, 0.04117], but six changed gaps fail the minimum for drawing a conclusion. The common annotations could repeat a common mistake. Exact key matching, bridge exclusions and the role calibration also steer this comparison toward clearer excerpts.

## Synthetic stress

These changes use the S19A cue channel. Negative clock offsets can change the apparent age only of a mark already available before the forecast. Positive offsets delay availability. The deletion trials remove complete onset marks from this cue, leaving the shared activity covariate fixed. The interval is for the difference versus half of the original gain, with dates resampled in pairs.

| Cue input | Changed gaps / dates | Gain | 95% contrast interval | Half-gain check |
| --- | ---: | ---: | ---: | --- |
| −25 ms | 27 / 10 | +0.04051 | [−0.00564, 0.03724] | Inconclusive |
| +25 ms | 53 / 11 | +0.05414 | [0.00809, 0.05368] | Retained |
| 5% deletion | 302 / 12 across trials | +0.04468 | [0.00669, 0.03585] | Retained |
| −50 ms | 50 / 10 | +0.04163 | [−0.00187, 0.03716] | Inconclusive |
| +50 ms | 105 / 11 | +0.03098 | [−0.04120, 0.05760] | Inconclusive |
| 10% deletion | 302 / 12 across trials | +0.04157 | [0.00511, 0.03089] | Retained, secondary |

The equal-date score across the middle 95% of 200 deletion trials ranged from 0.02645 to 0.05274 for 5% deletion, and from 0.01837 to 0.05374 for 10%. That spread comes from synthetic deletions. The date intervals in the table instead use the mean over trial scores in each date. Neither supports a claim about how often annotators miss real codas.

## Post hoc sensitivity to conflicting wearer credits

2026-12-24 · @SeiOkami with OpenAI Codex · [Review on #2344](https://github.com/DenisSergeevitch/whales2human/pull/2344#pullrequestreview-6489730458).

The review identified gaps bounded by calls credited to the wearer on two same-date tags. To check the scope of that concern independently, compare S19A rows on different tags from the same date. Use complete codas of at least four clicks with the same count and all first `nClicks − 1` intervals within 2 ms, following the [cross-view rhythm screen in #446](audience-identity.md#cases-and-exclusions). Use the same-day cluster as an additional clock guard. For each tag pair, compare candidate onset differences in every 200 ms window starting at one of the differences. In each window discard any match with more than one partner in either direction. Select the window with the most remaining pairs, taking the lower offset in a tie. Center on their median difference and repeat the one-to-one screen within ±100 ms. Require four pairs before and after centering. The clock fit uses all roles. Mark both endpoints only when a matched call has `Focal=1` in both views. The tolerance allows tag-clock and arrival differences and does not identify a source or establish that either credit is wrong.

Starting from the original scored risk set, omit a whole gap if its preceding or target wearer mark has a disputed credit. Keep the original cue streams, eligibility calibration, risk times and covariates for retained gaps. Refit both models on the remaining training gaps in each leave-date-out fold and compare the two cue streams as before. The [independent Newton checker](../../experiments/check_recent_onset_focal_credit.py) reproduces the review's exclusions and gains at the reported precision.

| Date | Scored gaps | Excluded | Retained | S19A gain after refit | S01 gain after refit |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 84 | 54 | 30 | +0.04602 | +0.04602 |
| 2015-03-31 | 130 | 8 | 122 | +0.06815 | +0.06809 |
| 2015-04-01 | 78 | 8 | 70 | +0.10796 | +0.10796 |
| Other nine dates | 522 | 0 | 522 | | |
| **Equal dates** | **814** | **70** | **744** | **+0.05144** | **+0.05066** |

The original gains were +0.04845 and +0.04768 bits per gap. The new gains reflect both the exclusions and the refit. Most excluded gaps were on 29 April 2014, where the date's gain rose from +0.01295 to +0.04602 in both streams. The same six gaps on five dates still change, below the frozen threshold of 12. Halving the ICI tolerance to 1 ms gives the same exclusion totals and gains. Using ±50 ms for the clock window omits 62 gaps, retaining all eight 31 March gaps excluded by the wider window, and gives +0.05188 and +0.05108 on 752 gaps. Refitting the primary screen without the largest retained date (2 March 2015) gives +0.05381 and +0.05283. This diagnostic leaves the natural replacement inconclusive. Retained endpoints can still be misassigned, and disputed marks may still affect the training histories and role calibration. The receiver clocks and source assignments need independent acoustic confirmation.

With the same pinned tables and dependencies as below, run:

```sh
python -I -X utf8 experiments/check_recent_onset_focal_credit.py --s01 "$D/sperm-whale-dialogues.csv" --s19a "$D/retag.csv"
```

## Replay and limits

Use the dialogue CSV credited to Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas and the retagged CSV credited to Assayag, Gero, Paradise and Diamant. The Dominica Sperm Whale Project collected the shared recordings. See [S01](../../SOURCES.md#s01-dominica-dialogues) and [S19A](../../SOURCES.md#s19a-retagged-deployment) for version and terms. Both hashes are checked. The pinned S01 repository has no separate dataset terms, while the same-byte Zenodo release lists CC BY 4.0. Separate terms for S19A are unclear. No inputs or case-level results are bundled.

With those pinned files in a local directory outside the checkout, run from its root:

```sh
python -I -X utf8 experiments/recent_onset_annotation.py --s01 "$D/sperm-whale-dialogues.csv" --s19a "$D/retag.csv" --gate
python -I -X utf8 experiments/recent_onset_annotation.py --s01 "$D/sperm-whale-dialogues.csv" --s19a "$D/retag.csv"
python -I -X utf8 experiments/check_recent_onset_annotation.py --s01 "$D/sperm-whale-dialogues.csv" --s19a "$D/retag.csv"
```

The gate prints 814 gaps, 302 exposed and six changed. The scorer prints gains and tables above. To inspect every changed or losing gap locally, give the scorer `--details` and a private output path. The independent checker rebuilds the risk sets with rational arithmetic and direct interval scans, verifies removal of future marks leaves features unchanged and refits by Newton updates. It agrees on all observed gap counts and to 0.000003 bits per gap on every date. There were no changes to the frozen scoring rule after inspection.

Both exports derive from the same encounters. The test conditions on a later wearer mark and uses retrospective source labels. Coverage, verified direct arrivals, earlier wearer movement and unique speaker identities cannot be established from these tables. A shared activity change can explain the gain. The next test needs continuous audio independently annotated before scoring, with synchronized source checks and enough disagreements to evaluate the replacement.
