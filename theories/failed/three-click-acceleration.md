# T02 · Acceleration by click three did not reliably forecast the next role

**Failed direction and gain thresholds, exploratory.** Owner @hey-dmitri, analysis by ChatGPT, [PR #1330](https://github.com/DenisSergeevitch/whales2human/pull/1330), 2026-12-22. [Frozen plan](https://github.com/hey-dmitri/whales2human/blob/5a3012d4c3b3ebaae70dadac610015cee51ed339/experiments/three-click-acceleration-plan.md).

Earlier [#33](https://github.com/DenisSergeevitch/whales2human/pull/33) tested a five-click pattern, [#9](https://github.com/DenisSergeevitch/whales2human/pull/9) forecast reply tempo, [#1262](https://github.com/DenisSergeevitch/whales2human/pull/1262) examined repetition and timing, and [#1313](https://github.com/DenisSergeevitch/whales2human/pull/1313) audited retrospective end availability on external Kogia data. Here test whether the ordering of two observed gaps in a local role-2 (A) call distinguishes a next annotated role-1 (B) start from other marked starts. Issue at click three. For same span, positive log(gap1/gap2) is faster gap two. Could such an early cue carry extra information about the next marked role? The strongest rival is A and B's own timing and joint activity, plus retrospective annotation.

## Data, opportunity, and outcome

[S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al. (2024), [Contextual and combinatorial structure in sperm whale vocalisations](https://doi.org/10.1038/s41467-024-47221-8). Credit the Dominica Sperm Whale Project (Shane Gero and field/annotation team), Project CETI and Sharma et al. for original data and curation. Pinned dialogue CSV from release 7228c8eed2cc27ddd23b74c51aeccec9d762389e, SHA-256 verified before parsing. Article CC BY 4.0; standalone repository file terms not explicit. No data rows bundled. Role numbers are local retrospective assignments, informed by acoustic and field evidence in the source study, not online identification or ground truth about another whale's hearing. No pressure, movement, continuous audio coverage, direct-path, echo or actual arrival verification. Same-recorder TsTo plus annotated ICIs at 0.1 microsecond calculation precision is not a physical clock accuracy claim.

Use one primary view per date, selected by largest row count before scoring. The primary tags are 106a, 114b, 119a, 061b, 078a, 085a, 090a, 091b, 097a, 100b, 115b, 133b, 134a; dates, alternatives and prior uses in the plan. All dates already spent; holding out each date protects fitting but does not restore independent encounters. No alternate views enter training. All events are same REC. The gate uses at most the initial three clicks of the current role-2 mark. No immediate other annotated start through click three (including ties); no collision within 2 ms of its observed prefix; two earlier starts per role in preceding 60 s with their first three clicks already complete strictly before A starts; no tied history. The previous call's eventual end and later gaps are not features. An earlier ongoing call remains possible; only a new annotated start is predicted. Label B preassigned before the issue; other roles may occur. No future-dependent two-role-only excerpt filter.

The next uniquely marked start within four seconds after issue is labeled B (1) or any other role (0). No such mark or a tied first mark is censored, not a negative; gaps in annotations may hide real starts. This estimates loss **conditional on a unique future annotation**, not prospective precision or prediction of unobserved silence.

| Gate | Primary counts |
| --- | ---: |
| Role-2 marks | 1,374 |
| Fewer than three clicks | 4 |
| Another mark has already started by cue (incl. 189 B starts) | 262 |
| Prefix collision | 33 |
| Insufficient prior starts/prefix history | 667 |
| Tied history | 4 |
| Issued | 404 |
| No future mark in horizon | 104 |
| Tied first future mark | 2 |
| Scored | 298 |
| B next among measured | 159 |

Meaningful coverage is limited: 298/1,374 (21.7%) of candidate marks yield measured outcomes; 404 issued, 106 censored. By third-click shape, 219/292 accelerating issued cues and 79/112 other cues are measured; B next 116/219 and 43/79 respectively. This raw contrast is not a corrected rate. One of 13 primary dates (2016-05-12) has no measurable scored mark, with 110 candidates and no qualifying issuance. Report exclusions, not imputed outcomes. No biological identity, intentional response, or movement follows from the count.

## Score and falsification

A logistic ridge baseline with lambda=1 uses each role's prior inter-start interval, elapsed time since last starts, last completed prefix shape/span, current two-gap span, counts of A/B/other marks in preceding 30 s and elapsed since the preceding other mark (excluding cue). Enhancement adds current log(gap1/gap2). Both use training-only weighted means and scales, equal training date weighting; an intercept-only fit is the null. Held-date Brier (lower better), averaging dates equally. One model fit per held date; no thresholds tuned. Frozen prediction requires gain at least .005, majority positive slopes and date improvements, positive gain omitting largest date and superiority to shifted shape.

| View | Scored (dates) | History | History + acceleration | Gain |
| --- | ---: | ---: | ---: | ---: |
| Primary | 298 (12) | .155310 | .154560 | +.000750 |
| Seven development dates (cross-fits) | 257 (7) | .189018 | .187825 | +.001193 |
| Six spent later dates, five scored | 41 (5) | .108120 | .107990 | +.000131 |
| 100 ms post-issue onset guard | 282 (12) | .156425 | .156519 | −.000094 |
| Other tag views, same fits | 36 (7) | .141570 | .147349 | −.005780 |
| Largest date omitted, refit | 130 (11) | .159233 | .163668 | −.004435 |

Intercept-only primary .223716. Pooled, rather than equal-date, Brier .226273 to .225612. Gain is 15% of the .005 minimum; wins 7/12 dates but acceleration coefficient positive only 1/12 (on holding out March 26). Thus wrong direction and effect size too small even before attribution uncertainty. On 286 rows in excerpts with at least two measured forecasts, held-REC one-step cyclic shifted shape (same trained model) has Brier .149377, actual .150494, same history-only .149904. Actual loses to both; shifts preserve recent shape distribution but cannot distinguish all shared context and are not a live forecast. 16 primary measured next starts are within 100 ms of issue; dropping them from the scoring set (fixed predictions) reverses the mean gain. Largest date March 2 supplies 168/298; excluding it and refitting reverses the result too. 10,000 whole-date resamples of paired held-out date gains (seed 1330, descriptive only) give percentile range −.005788 to +.007967; repeated animals and overlapping fit sets mean this is not a calibrated population confidence interval.

| Held date | n | History | + acceleration | Standardized coefficient |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 12 | .199747 | .168087 | −.243 |
| 2014-04-24 | 8 | .083303 | .086006 | −.266 |
| 2014-04-29 | 12 | .130698 | .129018 | −.222 |
| 2015-03-02 | 168 | .253993 | .251932 | −.175 |
| 2015-03-19 | 13 | .119141 | .117739 | −.268 |
| 2015-03-26 | 22 | .364414 | .389477 | +.141 |
| 2015-03-31 | 22 | .171827 | .172516 | −.216 |
| 2015-04-01 | 18 | .248886 | .246067 | −.246 |
| 2015-04-07 | 12 | .127757 | .130285 | −.174 |
| 2015-04-10 | 7 | .087929 | .088046 | −.237 |
| 2016-04-24 | 2 | .073344 | .073250 | −.192 |
| 2016-05-12 | 0 | — | — | — |
| 2016-05-13 | 2 | .002685 | .002301 | −.199 |

Counterexamples identified by source CSV line number (header line 1): on March 2, cue 202 → next mark 203 is not B; predicted B probability .4643 → .5205, 2.797 s after issue. On March 26, cue 1714 → next mark 1715 is B; probability .3101 → .1356, 3.287 s after issue. The cue does not consistently improve the competing baseline.

## Repeat

Use Python 3.11+ with NumPy and SciPy (no other packages). From the repository root:

```sh
D=$(mktemp -d)
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/dialogues.csv"
python3 -I experiments/three_click_acceleration.py "$D/dialogues.csv" --details "$D/details.csv"
python3 -I experiments/check_three_click_acceleration.py "$D/dialogues.csv" "$D/details.csv"
```

Source pin in both scripts. Scorer reconstructs marks, gates, histories and models. Alternate Decimal arithmetic and exhaustive independent search verify all 1,694 candidate status/label locators across primary/alternate views (no discrepancies). Independent weighted Newton fit reproduces primary held-date probabilities to 6.62e−8 and Brier to less than 1e−9. A supplemental prefix-invariance check removes all later click marks and starts at each of 461 issued decisions including alternate views and verifies the feature arrays unchanged. It cannot remove hindsight from the original annotation and role labeling. No original notebook executed. Detailed local output must remain outside checkout.

**Retire** the positive early acceleration rule on reused S01, not the possibility of early cues or the source study's findings. Next decisive test requires new paired synchronized animal-borne observations, verified source and direct arrival, both animals' prior movement and continuously covered opportunities. Use a fixed early cue before the second animal's independently measured action, matched own-history/activity controls, and a complete census including nonresponses. No discovery or progress check changed.
