# A slowdown against a counting rival, fitted on the Pacific and scored in two other seas

T-3284 · [#3284](https://github.com/DenisSergeevitch/whales2human/pull/3284) · @aklto with Claude Code (Claude Opus 5.5; corrections Claude Opus 5.6) · 25 December 2026, [corrected 26 December](#corrections-26-december-2026) · planned held-out test on reused catalogues · parents [W01](../../discoveries/closing.md), [T-1177](w01-count-clock.md)

[Plan](../../experiments/slowdown-heldout/plan.md) (committed before any fit, `9a53b1446`) · [Scorer](../../experiments/slowdown-heldout/score.py) · [Independent recount](../../experiments/slowdown-heldout/check.py) · [Post hoc diagnostics](../../experiments/slowdown-heldout/diag.py) · [Post hoc recount after review](../../experiments/slowdown-heldout/check_posthoc.py) · [Post hoc split of the gain](../../experiments/slowdown-heldout/posthoc_split.py) ([output](../../experiments/slowdown-heldout/posthoc_split.txt)) · [Recorded outputs](../../experiments/slowdown-heldout/outputs.md) · [Replay](../../experiments/README.md#slowdown-against-a-counting-rival-in-two-other-seas)

**Inconclusive by the frozen rule, and the planned pass failed.** We asked whether a coda's end is easier to forecast when the gap just heard is at least twice the coda's earlier gaps. The rival was a model that counts clicks and knows the elapsed time and the recent pace. Both were fitted on Pacific codas only and scored once on two catalogues never used to fit or choose an ending forecast. In the Caribbean in 2019–2020 the model with the slowdown term did better: +0.039 bits per coda, +1.6% of the rival's loss (95% group interval +0.017 to +0.062). In the Mediterranean it did worse: −0.124 bits, −5.3% (−0.177 to −0.069). The plan needed a gain in both. **Stage 2 "settled" is not passed and the progress bar does not move.**

**The Caribbean gain is not evidence for the slowdown** (post hoc, 26 December). Only 236 of the 21,347 Caribbean clicks (1.1%) follow a slowdown. 91% of the gain arises at the other clicks. The same model with its slowdown flag switched off at every test click still gains +0.036 bits (+1.47%, +0.013 to +0.061). The two models then see the same inputs, so what is left comes from the other coefficients, which took different values when the flag was added to the Pacific fit. [Details below](#where-the-gain-and-the-loss-sit-post-hoc).

**Fitted within each sea** (post hoc, 5 folds holding out social units), the slowdown adds −0.72% in the Caribbean (−1.54% to −0.16%) and +0.20% in the Mediterranean (−0.10% to +0.52%). By the plan's rule both read "rival explains". For the Mediterranean that means the threshold adds less than 1% to a rival fitted there. The Caribbean figure says little about the rival, because the slowdown is so rare there. The rival's own loss falls from 2.47 to 1.98 bits per coda in the Caribbean and from 2.34 to 0.93 in the Mediterranean when it is fitted locally. Refitting only the intercept, with the Pacific slopes kept, leaves the rival at 2.53 and 1.93 and the slowdown term at +2.30% (+1.32% to +3.29%) and −6.67%. These fits use the test collections themselves. They come from a [second program](../../experiments/slowdown-heldout/check_posthoc.py) written after a first review, which also repeats the group folds of the first one ([output](../../experiments/slowdown-heldout/check_posthoc.txt)).

## Why this test

W01 forecasts that a rapid coda ends within two clicks of a gap of 100 ms or more. [T-1177](w01-count-clock.md) could not show that the 100 ms threshold adds to a model that already sees the gap's length (its rival R2). Its next test asks for frozen models scored on codas of 13 or more clicks from outside S01–S05. No catalogue we hold has them: S782M stops at 10 clicks, S28V at 12, S24G at 10. So we tested W01's general idea on codas of every tempo with 3 to 10 clicks: **a gap long compared with the coda so far marks its end.** The factor 2 comes from W01 (100 ms against a typical 45 ms opening is about 2.2).

T-1177 is the closest merged study. It asked this of the 100 ms trigger in rapid codas, fitted on S01 and scored on S02 (354 codas, 56 dates), across years within S02, and on 18 codas of S03. We use its rival on codas of every tempo and on other collections. Some of our Caribbean rows were scored before for a related question, whether a call will reach seven clicks: [#28](../../discoveries/fourth-click-new-encounters.md) forecasts it at click four and [#1342](../../discoveries/fourth-click-fifth.md) at click five. Both include S28V 2018–2020, with rules chosen on other Caribbean recordings. Each stays at one fixed click, so counting is not a rival there, and neither forecasts at which click a coda ends.

## Method (full rules in the [plan](../../experiments/slowdown-heldout/plan.md))

- **Codas:** 3 to 10 clicks, all gaps finite and positive. The 10-click cap is the Mediterranean ceiling, applied everywhere so the three collections are sampled alike. Mediterranean codas flagged as contaminated are left out.
- **Opportunities:** each click k = 3 to 9 of a coda. The outcome is whether the coda ends at click k.
- **Rival R2:** indicators for the click number, log first gap, log elapsed time before and through click k, log previous gap, log mean of up to three earlier gaps. **W\*** adds S = 1 when the current gap is at least 2 × the median of the earlier gaps. Ridge logistic regression (λ = 1), standardised on the development data. The plan adds λ times the sum of squares to the loss. Both programs add half of that. Read literally, the gains are +0.0392 and −0.1187, with the same verdict (post hoc).
- **Development:** [S02](../../SOURCES.md#s02-pacific-codas), all years (23,429 codas, 78,530 opportunities). **Tests:** [S28V](../../SOURCES.md#s28v-caribbean-repertoires) rows of 2019 and 2020 only (6,086 codas, 55 groups; these years overlap no other source we use for codas; earlier uses are listed under [Reuse](#what-this-shows-and-does-not-show)) and [S782M](../../SOURCES.md#s782m-mediterranean-dialects) (4,878 clean codas, 114 groups).
- **Score:** bits per coda, averaged within each social group, groups weighted equally. The 95% interval resamples groups (9,999 draws).

| Test collection | Codas / opportunities / groups | Rival R2 | W\* | Gain | 95% group interval | Coda-weighted | Groups won/lost |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: |
| S28V Caribbean 2019–20 | 6,086 / 21,347 / 55 | 2.47332 | 2.43459 | **+0.03873 (+1.57%)** | +0.01700 to +0.06191 | +0.02024 | 31/24 |
| S782M Mediterranean | 4,878 / 11,713 / 114 | 2.34206 | 2.46594 | **−0.12389 (−5.29%)** | −0.17745 to −0.06867 | −0.17873 | 32/82 |

The separately written recount (its own loader and SciPy L-BFGS fit) gives the counts, both losses, the gains and the group intervals to five decimals, and the same verdict. It does not cover the last two columns or the sensitivities below.

**Reported, not deciding.** Ridge 0.1 or 10 leaves both signs unchanged (+0.038/−0.129 and +0.041/−0.092). With a factor of 1.5 both gains are positive (+0.057, +0.029); with 3 the signs are as above (+0.024, −0.131). The factor 2 was fixed in advance, and choosing 1.5 now would mean picking the cut-off after seeing the results. W01's own target, at most two more clicks (clicks 3 to 7), gives +0.023 (+0.9%, +0.008 to +0.038) in the Caribbean and −0.015 (−1.0%, −0.027 to −0.003) in the Mediterranean. By social unit the Mediterranean interval includes zero (−0.020 to +0.006). Clustering on social units instead of groups gives +0.034 (+0.009 to +0.057) and −0.083 (−0.147 to −0.018). In the Caribbean, places differ: Dominica +0.080 per coda, St Lucia −0.040, Martinique −0.022, Antigua −0.092 (192 codas, one group). S02 holds 730 rows that repeat an earlier row of the same date and group. Without them the gains are +0.040 and −0.126 (post hoc).

## Where the gain and the loss sit (post hoc)

Added 26 December after an independent review, with [separate code](../../experiments/slowdown-heldout/posthoc_split.py) that leaves the scorer untouched. Bits per coda, groups weighted equally, 95% group intervals. "Flag" is S, the slowdown indicator.

| | Caribbean 2019–20 | Mediterranean |
| --- | ---: | ---: |
| Clicks after a slowdown | 236 of 21,347 (1.1%) | 3,341 of 11,713 (28.5%) |
| The same among ending clicks / other clicks | 1.4% / 1.0% | 48.2% / 14.6% |
| Frozen gain of W\* over R2 | +0.0387 | −0.1239 |
| … arising at clicks after a slowdown | +0.0035 (−0.0000 to +0.0090) | +0.0646 (+0.0090 to +0.1195) |
| … arising at all other clicks | +0.0352 (+0.0128 to +0.0588) | −0.1885 (−0.2161 to −0.1605) |
| Gain of W\* over R2 with the flag set to 0 | +0.0365 (+0.0131 to +0.0607) | −0.7532 (−0.8368 to −0.6749) |
| Flag as observed against flag set to 0, inside W\* | +0.0023 (−0.0032 to +0.0075) | +0.6293 (+0.5508 to +0.7089) |
| Area under the curve: S alone | 0.502 | 0.668 |
| … click number alone | 0.796 | 0.744 |
| … R2 / W\* | 0.812 / 0.815 | 0.747 / 0.688 |

**Caribbean.** The flag does almost nothing here. The 33 groups with no slowdown click at all gain +0.053 on average, the 22 with at least one +0.018. Dominica gains most in raw bits, yet has 17 slowdown clicks, and +119 of its +123 bits come from other clicks. With the flag in the Pacific fit, the weight of the elapsed time before the current gap moves from −0.93 to +1.53 (standardised), and the weight of click five from +0.48 to −0.37. In raw bits the gain sits at click five (+289), with losses at clicks three and four (−42, −138).

**Mediterranean.** Here the slowdown carries information. A click after a doubled gap is the last in 70% of cases, against 30% otherwise (Balearic 98% against 39%, Hellenic 59% against 21%). Yet the Pacific-fitted rival and W\* both put far too little weight on the end there (mean forecast 0.25 and 0.32 where 70% ended). W\* ranks clicks worse than the rival. Refitting only the intercept on Mediterranean groups does not repair this (−6.7%).

The pooled split in the table hides two regions that behave in opposite ways ([program](../../experiments/slowdown-heldout/posthoc_regions.py), [output](../../experiments/slowdown-heldout/posthoc_regions.txt)):

| Mediterranean, bits per coda | Balearic, 70 groups | Hellenic, 44 groups |
| --- | ---: | ---: |
| Gain of W\* over R2 | −0.017 (−0.087 to +0.054) | −0.295 (−0.355 to −0.237) |
| … at clicks after a slowdown | +0.246 (+0.206 to +0.288) | −0.224 (−0.295 to −0.155) |
| … at all other clicks | −0.263 (−0.295 to −0.231) | −0.070 (−0.097 to −0.047) |

The Hellenic groups supply 92% of the Mediterranean loss, and three quarters of theirs sits at the slowdown clicks. Most of that is click four after a slowdown: 1,263 clicks, of which 73% end the coda. The rival forecasts 0.13 there and W\* 0.11, lower even with its flag on. In the Balearic groups a gain at slowdown clicks and a loss at the others nearly cancel, and the total is not clear of zero. In the Caribbean the regions agree on the main point: wherever there are ten groups or more (Dominica, Martinique, St Lucia), slowdown clicks give at most 0.002 bits per coda either way.

**Three corrupt codas.** The rule "gap above 0" let in three Caribbean codas with an impossible gap: 0.8 and 2.4 microseconds (group 102, 2019) and 0.2 microseconds (group 130, 2020). The next shortest gap is 16 ms. We found this after the score. They cause all five near-certain wrong forecasts in the within-sea fits, and four of the 236 slowdown clicks. Without them the frozen gain is +0.0367 (+1.48%, +0.0145 to +0.0597) and the verdict is the same. The within-sea rival's loss is 1.89 instead of 1.98, and the slowdown adds −0.49% (−1.01% to −0.04%) by unit folds and −0.25% (−0.68% to +0.13%) by group folds.

**How much the within-sea fits can say.** Without those codas, clicks after a slowdown hold 1.4% of the local rival's loss in the Caribbean (unit folds). To gain 1% at them, nearly three quarters of that loss would have to go. In the Mediterranean they hold 30%. Over 30 other draws of the unit folds the slowdown adds −1.30% to −0.07% in the Caribbean (median −0.31%) and +0.10% to +0.34% in the Mediterranean. Every draw reads "rival explains". Fitted inside each Mediterranean region (unit folds), the slowdown adds +0.23% in the Balearic groups (+0.02% to +0.55%) and −0.19% in the Hellenic ones (−0.49% to +0.03%). Over 30 other draws no estimate exceeds +0.41%, but 4 of the 30 Balearic draws have an upper bound above 1% (at most +1.23%). So "under 1%" is firm for the two regions together and for the Hellenic groups, and less so for the Balearic groups alone. Those carry no social-unit labels.

## What this shows and does not show

- **It does not settle W01.** These codas are of every tempo and at most 10 clicks long, while W01 is about rapid codas of 9 clicks or more. The threshold is relative, not 100 ms.
- **For the general slowdown idea the counting rival is not ruled out.** The frozen comparison of two models split by sea. In the Caribbean it was hardly a test of the cue, which is too rare there. In the Mediterranean the cue adds less than 1% to a rival fitted there, but that fit was not frozen.
- **The Caribbean is not independent of the cue's origin.** W01, and through it the factor 2, was chosen on Dominica codas of 2005–2018 (S01). The test years are new recordings but partly the same population.
- **The long last gap was already known in both test catalogues.** Earlier pages described last-gap slowdowns in S782M and S28V (T-2603, T-851, [#2850](https://github.com/DenisSergeevitch/whales2human/pull/2850)). "Held out" here means that no ending forecast had been fitted or chosen on them. It does not mean the pattern had never been seen there.
- **Coda type is an untested rival.** A model given the coda type, or a comparison within type, would separate repertoire from a general slowdown. S782M has type labels, which we did not use. S28V has none.
- **The fit matters more than this cue.** The rival fitted on Pacific codas loses 0.5 to 1.4 bits per coda against the same rival fitted locally (post hoc, unit folds). We did not test what causes that: repertoire, sampling and annotation all differ between the collections.
- **The outcome is where the annotators ended the coda.** A cutting rule that ends codas at long gaps ([#2902](https://github.com/DenisSergeevitch/whales2human/pull/2902), T03) would produce the same pattern. Neither model separates them. On S01 a cut just before the warning gap recovers 79 of 115 marked ends, a cut that must follow it 43 ([T-2902](closing-as-cut.md)).
- **Reuse.** S28V 2019–20 and S782M were used before for other timing questions, and we had seen click-count tables of S28V before the plan. The plan lists T-329, T-1026 and T-2603 for these Caribbean years. That list is incomplete: #28 and #1342 (above) scored their rules on S28V 2018–2020, [#2386](../../experiments/caribbean-terminal-transport/README.md) predicts for the 2019–20 surveys, by island, how often the last gap of a five-click call is its longest, and [#2409](opening-contrast.md) predicts the size of that gap. None of them fitted or chose a forecast of where a coda ends on these rows. That is all "held out" means here.
- **Units.** Groups are mostly single days. The same social units recur across days and years, and clustering on units gives the same signs.
- No listener, intention or meaning is implied.

## After review (post hoc)

A blind reviewer subagent rechecked the branch. It reproduced every number of `score.py`, `check.py` and `diag.py`, and the frozen verdict. The points that led to a change:

- **Nothing separately written checked the post hoc fits, and their folds by group let a social unit sit on both sides.** `check_posthoc.py`, built on the recount rather than the scorer, now repeats them with folds by group and by social unit. The paragraph at the top now quotes the unit folds. With folds by group, the recount gives −0.54% in the Caribbean, where `diag.py` gave −0.26%. The reason is that `score.py` and `diag.py` cap each forecast's loss at 39.9 bits. In one fold, five held-out clicks got near-certain wrong forecasts of up to 116 bits. (26 December: all five are in the three corrupt codas above.) Both versions read "rival explains" ([outputs](../../experiments/slowdown-heldout/outputs.md)).
- **The Caribbean intercept-only number was missing** (+1.87%; +2.30% with unit folds). It is now quoted, and the earlier sentence that the Caribbean gain "looks like the threshold partly repairing a Pacific model" is replaced.
- **Exclusions by reason.** In S28V 2019–20 the 92 rows outside 3–10 clicks all have 11 or 12 clicks; none has 1 or 2. Three rows have a bad gap. The ending of the 156 S28V and 21 S782M codas with 10 clicks is never scored (the cap).
- **Timeline.** The plan was committed (`9a53b1446`) two minutes before the scorer, the recount and their first run (`ff43697d5`). Git shows that order, but cannot show that no fit ran before the plan. That rests on the author's record: the scorer was written after the plan commit.
- **Prior sight of the last-gap pattern, the Dominica link and the coda-type rival** were added as limits.
- **Placement.** This page is in `failed/` because the planned pass failed, as for [T-1177](w01-count-clock.md). The frozen verdict is inconclusive. No finding is withdrawn.
- **Related work.** Added @loglapa's slowdown PRs below.

## Corrections, 26 December 2026

A second, independent review recomputed the primary numbers with its own code and reached the same verdict. It found explanations that the data do not carry. Replaced here:

- **"In the Caribbean in 2019–2020 the slowdown helped", "in the Mediterranean it hurt".** The frozen score compares two models. In the Caribbean the better score does not come from the slowdown, and in the Mediterranean the flag itself was informative while the model did worse.
- **"S alone ranks them at 0.790."** That value ranked tied clicks by click number, the rival's own feature. With ties averaged S alone gives 0.668 in the Mediterranean and 0.502 in the Caribbean, so both Pacific models rank clicks better than S alone. The wrong label stays in `diag.txt`, with a note in the script.
- **"Counting, elapsed time and recent pace leave the threshold nothing it can use."** Under 1% in the Mediterranean, where by group folds the interval even excludes zero (+0.01% to +0.65%). Hardly testable in the Caribbean.
- **"It goes away only when the slopes are learned in the same ocean"** and **"the one positive cell is close to where the cue came from"** explained the Caribbean gain as an effect of the cue. It is not one.
- **"W\* loses after ordinary gaps."** A first version of today's corrections said so for the whole Mediterranean. It holds for the Balearic groups. In the Hellenic groups, which carry the loss, most of it sits at the slowdown clicks (found by a second check).
- **"Two catalogues no stopping model had seen"** (old title, and the title of the frozen plan). Too broad, see Reuse above.
- **"That fits the Mediterranean "+1" codas"** and **"repertoire differences matter more than any single cue"** were not computed.
- **The next test.** It named S28V 2020 after 2019, and the Mediterranean 2017–2021 after 2003–2016, as if they were held out. They are the rows scored here.

The plan also points to a "shared claims file" and a "shared data folder". These are private working notes. No number here depends on them.

## Next test

A held-out test needs collections not scored here, with the rival and the slowdown fitted on one part and frozen, and a margin of 1% fixed in advance. It needs enough slowdown clicks: S28V has 74 in 2019 and 162 in 2020. Splitting the present rows by year would be a sensitivity analysis on spent data. For W01 itself, the need remains time-stamped codas of 13 or more clicks from outside S01–S05.

## Related work

[#28](https://github.com/DenisSergeevitch/whales2human/pull/28) and [#1342](https://github.com/DenisSergeevitch/whales2human/pull/1342) (merged: will a call reach seven clicks, from click four and from click five; S28V 2018–2020 among the scored rows) · [#2386](https://github.com/DenisSergeevitch/whales2human/pull/2386) and [#2409](https://github.com/DenisSergeevitch/whales2human/pull/2409) (merged: last gap of five-click calls in the 2019–20 surveys, given that the call has five clicks) · [#1177](https://github.com/DenisSergeevitch/whales2human/pull/1177) (R2 and the 100 ms trigger on reused S01/S02 dates) · [#1942](https://github.com/DenisSergeevitch/whales2human/pull/1942) (previous-coda template against R2) · [#1997](https://github.com/DenisSergeevitch/whales2human/pull/1997) (open: local tempo innovation in a continuous stopping hazard, S01/S02; a different feature and no new collection) · [#2990](https://github.com/DenisSergeevitch/whales2human/pull/2990) (open: termination at click five from four gaps; one click position, no counting rival) · [#2850](https://github.com/DenisSergeevitch/whales2human/pull/2850) (open: the last gap's size scales with opening tempo in S782M and S03; describes the last gap and does not forecast whether a click is the last) · [#2902](https://github.com/DenisSergeevitch/whales2human/pull/2902) (merged: the warning gap may already be the cut) · [#3043](https://github.com/DenisSergeevitch/whales2human/pull/3043) (merged: closing gaps of fives and sixes across Mediterranean files, a coverage count) · [#1591](https://github.com/DenisSergeevitch/whales2human/pull/1591), [#1500](https://github.com/DenisSergeevitch/whales2human/pull/1500) (other W01 rivals) · [#2941](https://github.com/DenisSergeevitch/whales2human/pull/2941), [#2954](https://github.com/DenisSergeevitch/whales2human/pull/2954), [#2989](https://github.com/DenisSergeevitch/whales2human/pull/2989) (merged, @loglapa: these forecast from the rhythm of call endings whether a listener reverses or slows its vertical movement. They do not forecast where a coda ends.)
