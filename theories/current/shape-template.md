# Does the rhythm so far say when a coda ends, beyond counting?

Branch `shape-template-catalogue` · owner: @aklto · agent: Claude Code (Claude Opus 5.5) · 26 December 2026 · frozen plan, scored once on reused archives.

[Plan](../../experiments/shape-template/plan.md) (committed before any fit) · [Addendum plan](../../experiments/shape-template/addendum-plan.md) (post hoc design, committed before S03 was scored) · [Replay](../../experiments/README.md#shape-template-against-the-counting-rival)

**Stage 2 Pattern, check "settled": not passed. The planned verdict is inconclusive.** At each click of a coda we asked whether the shape of its gaps so far, compared with earlier codas, says if this click is the last. The rival was the strongest counting model we have, [T-1177](../failed/w01-count-clock.md)'s R2. It counts clicks, knows the elapsed time before and through the current click, and sees the opening pace, the previous gap and the recent tempo. Both models were fitted on the 2005–2009 Dominica catalogue only.

- **Later Dominica years (2010–2012, held out):** the template lowered the loss by **+0.390 bits per coda** (24% of the rival's loss). The 95% interval over dates ran from +0.228 to +0.572, and 34 of 40 dates gained.
- **Pacific (S02, other ocean):** **−0.050 bits** (−1.2%), interval −0.180 to +0.089. The combined Caribbean model does not carry over to the Pacific. The template on its own still beat R2 there: 3.97 against 4.23 bits ([see after review](#after-review-post-hoc)).

The plan required a gain in both, so the result is inconclusive. Counting, elapsed time and tempo do **not** explain the whole forecast in the same population. But we did not show the shape beating the rival in a second population. In the Pacific, neither model clearly beats the other.

## Method

The full rules are in the [plan](../../experiments/shape-template/plan.md). In short:

- **Unit:** one annotated coda of 3–10 clicks. Opportunities are clicks k = 3 … min(n, 9). The outcome is 1 if the coda ends at click k. Click 10 is left out because the Dominica catalogue never lists more than 10 clicks, so a coda that reaches click 10 always ends there.
- **R2 (rival):** click-number indicators, log g1, log elapsed time to click k−1 and to click k, log previous gap, log mean of up to three gaps before the current one. This is the form from the sibling plan of [#3284](https://github.com/DenisSergeevitch/whales2human/pull/3284).
- **T = R2 + template:** take the 50 development codas that reached click k and are nearest on all log gaps so far. Use the share of them that ended at k, smoothed as (m + 0.5)/51, and add its logit as a feature. For development rows the neighbours come only from other dates.
- **Fit:** logistic regression with ridge λ = 1 and the intercept unpenalised, fitted once. **Score:** bits per coda, averaged within each date, then over dates with equal weight. The interval comes from 9,999 date bootstraps.
- **Pass:** gain > 0, at least 1% of R2's loss, and a 95% lower bound above 0, in both H1 and H2.

## Results

| Test set | Codas / opportunities / ends / dates | R2 | T | Gain (bits/coda) | 95% date bootstrap | Dates won/lost | Verdict role |
| --- | --- | ---: | ---: | ---: | --- | ---: | --- |
| **H1** [S01](../../SOURCES.md#s01-dominica-dialogues) DominicaCodas 2010–2012 | 2,888 / 9,736 / 2,844 / 40 | 1.62164 | 1.23187 | **+0.38978** (+24.0%) | +0.22817 to +0.57195 | 34/6 | primary |
| **H2** [S02](../../SOURCES.md#s02-pacific-codas) Pacific, 3–10 clicks | 23,429 / 78,530 / 22,965 / 256 | 4.22833 | 4.27811 | **−0.04978** (−1.2%) | −0.18018 to +0.08892 | 123/133 | primary |
| H3 DominicaCodas 2014–2016 | 3,529 / 10,980 / 3,504 / 18 | 1.16117 | 0.88069 | +0.28048 | +0.20689 to +0.35329 | 18/0 | secondary |
| Addendum: [S03](../../SOURCES.md#s03-galapagos-codas) Galápagos 2023, Pacific-built models | 659 / 1,933 / 652 / 23 | 2.40930 | 2.24841 | +0.16088 (+6.7%) | −0.01647 to +0.31422 | 17/6 | frozen addendum |

Development: 1,700 codas on 43 dates (5,574 opportunities, 1,682 ends). The separately written [recount](../../experiments/shape-template/check.py), with its own reader, neighbour search and SciPy optimiser, reproduces H1, H2 and the verdict to five decimals. [`addendum_check.py`](../../experiments/shape-template/addendum_check.py) does the same for S03 (see the replay).

Planned sensitivities, none deciding ([score.txt](../../experiments/shape-template/score.txt)):

- **H1 stays positive** under every setting: clustering on the 10 social units (+0.293, interval +0.134 to +0.452), K = 20 or 100, and ridge 0.1 or 10.
- **H2 changes sign with the settings.** Clustered on the 26 years it gives −0.226 (interval −0.546 to +0.080). With K = 20 it gives −0.300 (interval below 0), with K = 100 +0.105, and with ridge 10 −0.103 (interval below 0). With no length cap it gives +0.043. The Pacific result is not stable in either direction.

## What the numbers say (post hoc, after the verdict)

These come from [posthoc.py](../../experiments/shape-template/posthoc.py) and [posthoc.txt](../../experiments/shape-template/posthoc.txt). They decide nothing.

- **Where H1's gain sits.** Most of it comes at clicks 4–6, with +0.107, +0.171 and +0.095 bits per coda. Click 7 loses (−0.027). Grouped by the final type label, which is known only after the coda ends, 4D codas give 29% of the gain. 5R1 gives 18% and 1+1+3 gives 10%. 4R2 (−1.14 per coda), 1+31 (−2.54) and 1+32 (−0.68) lose. In these the template expects a longer or shorter coda than the one marked.
- **Why H2 fails.** We refitted the combining weights on the Pacific, leaving one year out, and kept the Caribbean-built features. The Caribbean template then adds **−0.001 bits** (interval −0.010 to +0.008). It carries no information beyond R2 in the Pacific.
- **A Pacific-built template inside S02.** Neighbours came from other S02 years, and the weights were refitted leaving one year out. This template adds **+0.291 bits** (+10.9%; date interval +0.220 to +0.361; year interval +0.092 to +0.438; 20 of 26 years won). This is post hoc on reused data, and the training rows' template values can use neighbours from the held-out year.
- **Reading.** Within each ocean the shape seems to carry ending information beyond counting, but the templates are specific to each repertoire. The [addendum](../../experiments/shape-template/addendum-plan.md) froze this as a test on a collection that neither model had seen. It was designed after the S02 results. On S03 the gain was **+0.161 bits** (17 of 23 dates), but the interval reaches below zero (−0.016). **Inconclusive.** Only K = 20 puts the lower bound above 0, at +0.001, and that sensitivity does not decide.

## Checks made before scoring

- **Duplicates.** Two DominicaCodas rows repeat an earlier row's date and all nine gaps and were dropped; the three such rows found beforehand include one that other rules had already removed. Another 580 rows were dropped for a `NOISE` type, 15 for n outside 3–10 and 5 whose gaps do not match nClicks. The 2014–2016 rows may hold the same call heard on two tags (see [closing.md](../../discoveries/closing.md#what-happened)), and **this was not checked**. This is one reason H3 does not decide. For the 2005–2012 rows used in development and H1, no program checked two-tag or near-duplicate listing either. Only exact duplicates were removed (post hoc correction after review: an earlier version said such listing did not arise there, without a check).
- **Joins and clocks.** No tables are joined, so there are no clock offsets.
- **Enough outcome.** The later sets contain 2,844 (H1), 22,965 (H2) and 652 (S03) endings.
- **Date formats.** The 2014–2016 DominicaCodas dates use dashes (`02-03-2015`). Both programs read the year from the last four characters.

## Closest work and how this differs

- [T-1177](../failed/w01-count-clock.md) ([#1177](https://github.com/DenisSergeevitch/whales2human/pull/1177)) tested the 100 ms trigger against R2 on W01-eligible codas of the S01 dialogues and S02. It found no stable gain. This study uses the same rival against a different cue, on all codas of 3–10 clicks, with development on DominicaCodas 2005–2009. S02 serves here only as a test set (H2) or, in the addendum, as development.
- [#99](https://github.com/DenisSergeevitch/whales2human/pull/99) (open, T-99) used neighbours on the first three gaps at click four. They beat total span on S01 dialogue dates and S02 years, but its stronger challenge, which keeps pace and the last gap, failed. This study scores every click from 3 to 9 by log-likelihood. Its rival keeps the count, elapsed time, opening, previous and recent gaps. It also adds a frozen cross-ocean test and a frozen S03 test.
- [#3284](https://github.com/DenisSergeevitch/whales2human/pull/3284) (open, same contributor) tested a scale-free slowdown indicator against R2. It was fitted on S02 and scored on S28V 2019–20 and S782M, with an inconclusive result. The cue and the test sets differ.
- [#3261](https://github.com/DenisSergeevitch/whales2human/pull/3261) (open, same contributor) tests the 100 ms trigger on the S05 birth encounter. That encounter is not used here.
- [#1997](https://github.com/DenisSergeevitch/whales2human/pull/1997) (open) tested tempo innovation in a stopping hazard and failed. [w01-previous-template](w01-previous-template.md) used the previous coda against R2 and was inconclusive.
- [#1029](https://github.com/DenisSergeevitch/whales2human/pull/1029) (open) and [ending-2005-2012](../../discoveries/ending-2005-2012.md) found that DominicaCodas cannot test W01 because of its 10-click ceiling. We do not test W01 there.
- **Rows already used.** S02 (all dates) has been scored by T-1177, #99 and most W01 pages. DominicaCodas 2005–2012 has been used for W01 ceiling counts, W04 and rhythm pages, but not for a stopping model. S03 was split C of T-1177, with 18 W01-eligible codas.

## Limits

- **The outcome is the annotators' ending.** The catalogue codas were typed by rhythm, and the codas may have been cut by a rule that follows rhythm (T03). If so, shape forecasts the end partly by construction. Neither model separates the two.
- **H1 is the same whales.** Its later years share units A, D, F, J, N, T, U and P with development, so it is a later sample of the same units, not new animals.
- **No long rapid codas.** The 10-click cap removes them, and they are W01's own domain. Nothing here tests W01's 100 ms rule or its matched-peer table.
- **The addendum was designed after the S02 results.** Its S03 test is new, but S03 has only 23 dates in one season off Galápagos, and S02 holds earlier Galápagos codas of the same clans.
- **The Pacific sign depends on settings.** It moves with K and ridge, so H2 is "no stable effect", not a measured negative.
- **No listener is involved.** None is implied.

## After review (post hoc)

A blind reviewer read the branch. Every quoted number matched a committed output, but the reviewer raised the points below. We reran all five programs, and each file came out byte for byte the same as the committed one. **No number and no verdict changed.** The points change how the result reads.

- **The template alone beats R2 in the Pacific.** In `score.txt` the template-only model scores 3.97176 bits in H2 against R2's 4.22833. On S03 it scores 2.24034 against 2.40930. R2 with Dominica weights is badly calibrated in the Pacific: refitted there it scores 2.66 (`posthoc.txt`). H2 therefore measures whether a model **fitted in Dominica** transfers. It does not show that the Pacific gaps carry no shape information. The combined model T inherits R2's miscalibration and loses. The post hoc recalibration (−0.001) is the cleaner reading of "Caribbean shape beyond counting in the Pacific", and it shows nothing.
- **The plan has two failure rules that disagree.** Its "What would make the forecast fail" section says the forecast fails if the gain is ≤ 0 or the interval reaches 0 in H1 **or** H2. Its pass/rival/inconclusive rule, which the scorer implements, calls this outcome inconclusive. Read literally, the first rule was met in H2: **the pre-registered forecast failed there.** Under either reading, Stage 2 settled is not passed.
- **The 10-click cap selects on the outcome.** Codas longer than 10 clicks are dropped in every set, so the hazard at k = 9 is conditional on the final length. The rule copies the catalogue ceiling but uses information that is not available at prediction time. Without the cap, H2 changes sign to +0.043 (interval −0.098 to +0.207). It is still not a pass.
- **The strongest rival is not tested here.** That rival is a coda-type or repertoire rule (T03). In H1, 4D codas give 29% of the gain. A model that knows the catalogue's types would separate "shape forecasts the end" from "shape identifies a type whose length is fixed". We did not fit one. **R2's form** was copied from the #3284 plan, which had S02 in view when it was written. This is a weak circularity for H2.
- **Some quoted numbers were not recounted.** The independent recounts cover H1, H2, S03 and both verdicts. Nothing else on this page has a separate recount: the unit and year clusters, K and ridge, H3, "only K = 20 clears 0", and the post hoc +0.291 and −0.001.
- **Only the addendum plan was frozen.** `addendum-plan.md` was committed before S03 was scored. `addendum.py` was first committed together with its result. The K = 20 lower bound (+0.001) is one of two K sensitivities. With K = 100 the lower bound is −0.033.
- **Ties at the 50th neighbour may break differently.** `addendum.py` and `posthoc.py` section 4 compute distances by expanding the square, while `score.py` takes differences directly. With gaps rounded to 3 decimals, float noise can break such ties in a different order than file order. The S03 recount uses lexsort on direct differences and still matched to five decimals.
- **More related work.**
  - [#2850](https://github.com/DenisSergeevitch/whales2human/pull/2850) (open) scales the raw closing gap with opening tempo in S03 and S782M. It describes the size of the final gap given that the coda ended, so it is not a stop forecast, but it uses S03 timing.
  - [#2841](https://github.com/DenisSergeevitch/whales2human/pull/2841) (click-timing tolerance) and [#3183](https://github.com/DenisSergeevitch/whales2human/pull/3183) (near-collisions) also use S03. S03 was therefore not untouched, only unused for an ending model.
  - [#3219](https://github.com/DenisSergeevitch/whales2human/pull/3219) (open) forecasts Galápagos coda length from photo-ID unit labels. That cue is not a sound property and was not tested here.
  - [#3088](https://github.com/DenisSergeevitch/whales2human/pull/3088) (open) reports schema violations in DominicaCodas. Our gap-pattern rule drops 5 such rows, and we did not check its other classes.

## Next test

Freeze R2 and a template built from the same population's earlier years, with K, ridge and feature forms as fixed here. Score them once on a later collection of **another** population that has at least 40 dates, for example Mediterranean or Caribbean sets not yet used for an ending model. The gain must clear 0 on the date interval. Annotations made blind to rhythm type would address the T03 rival.
