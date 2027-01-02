# T-3261 · W01 against a frozen stopping model on the birth encounter

T-3261 · parent [W01](../../discoveries/closing.md), settled check · @aklto with Claude Code (Claude Opus 5.5) · 23 December 2026 · a held-out test of two frozen models on a collection neither had seen (the S05 W01 summary counts were already published)

[Plan](../../experiments/w01-birth-rival-plan.md) (committed before any fit on S05) · [Scorer](../../experiments/w01_birth_rival.py) · [Separately written recount](../../experiments/w01_birth_rival_check.py) · [Post hoc diagnostics](../../experiments/w01_birth_rival_diag.py) · [Second-review checks](../../experiments/w01_birth_rival_review2.py) ([output](../../experiments/w01-birth-rival-review2-output.txt)) · [Replay](../../experiments/README.md#w01-against-a-frozen-stopping-model-on-the-birth-encounter)

**The planned claim failed. On the 2023 birth encounter, which neither model had seen, the 100 ms trigger of [W01](../../discoveries/closing.md) gave no detectable gain over a learned stopping model that already sees click number, elapsed time, recent tempo and the current gap's length.** The point estimate is negative, but its interval includes zero, so a small positive effect is not excluded (wording softened post hoc after review). Both models were fitted on the two collections already used (115 Dominica development codas on five dates and all 354 Pacific codas) and scored once on 90 codas of [S05](../../SOURCES.md#s05-birth-encounter). The trigger changed held-out loss by **−0.032 bits per coda** (recordings weighted equally; 95% recording bootstrap −0.118 to +0.041). It was negative under every planned sensitivity: ridge 0.1 (−0.006), ridge 10 (−0.012), the log-ratio form (−0.003), coda weighting (−0.023), and with any one recording omitted (−0.051 to −0.002). That is not every choice: one unplanned combination, ridge 10 with coda weighting, gives +0.013 (post hoc). Under the plan this is a **FAIL**. The rival is not ruled out on this held-out encounter, and Stage 2's "settled" check stays at 3 of 4. Four of the seven planned conditions (1–4) follow from the primary sign; 5–7 needed separate fits and failed as well. They are not seven separate confirmations. The recording-equal sign is unstable in small cuts: leaving out the two smallest recordings keeps it negative (−0.002), but leaving out the two that hurt W most, picked by outcome, or keeping only recordings with at least four codas turns it positive (see "After the independent review").

> Replaced after the independent review: "Five of the seven planned conditions follow from the primary sign" (it is four); "the recording-equal sign also depends on the two smallest recordings" (the two smallest are CETI23-282 and CETI23-289, and leaving them out gives −0.00222; the +0.02294 pair was picked by outcome); the byline gave W01's ID, `[W01]`, as the draft ID (a new track is `[NEW]` until the PR number exists).

## What was tested

- **W01**: in an eligible rapid coda, the first gap of at least 100 ms from the gap ending at click nine onward leaves at most two more marked clicks.
- **Rival R2** (frozen from [T-1177](w01-count-clock.md)): logistic regression over every click j ≥ 9 up to the first trigger, with click-number bins, log opening pace, log elapsed time before and through click j, log previous gap and log recent tempo. **W** is R2 plus the 100 ms indicator. Ridge 1 on standardised features. The scorer imports T-1177's opportunities and bins but redefines `design()` and `fit()`, adding the log-ratio form and a ridge argument. A post hoc check finds features, coefficients and held-out coda losses identical to T-1177's functions for R2, W and C (largest difference 0).

> Replaced after the independent review: "imported unchanged" (only the opportunities and bins are imported; `design()` and `fit()` are rewritten, numerically identical).

- **Held-out collection**: S05, one encounter on 8 July 2023 off Dominica, automated Haifa annotations. Of 96 eligible rows, the six shared-click rows that the [overlap audit](overlap-audit.md#where-the-same-ending-counted-twice) withholds were dropped. That left 90 codas in 12 of the 17 recordings, with 715 opportunities and 79 W01 forecasts, 74 of them within two. No eligible row had a nonpositive gap.

| Model | Loss, bits per coda (recordings equal) | Accuracy at p ≥ 0.5, all 715 clicks | Accuracy at the 79 trigger clicks |
| --- | ---: | ---: | ---: |
| R2 (rival) | 3.85128 | 0.8979 | 0.9367 |
| W (R2 + 100 ms trigger) | 3.88314 | 0.8909 | 0.9367 |
| C (R2 + log current gap, diagnostic) | 3.79995 | 0.8979 | 0.9367 |

Recordings won/lost by W: 5/7. Planned conditions met: none of the seven.

| Descriptive, not part of the verdict | Gain R2 − W |
| --- | ---: |
| Train S01 development only | −0.06963 |
| Train S02 only | −0.11525 |
| All 96 rows (shared rows kept) | −0.01816 |
| S04 May 2018, 12 codas on 2 dates (too small) | +0.00282 |

The separately written recount reads the three CSVs itself, rebuilds the selection without `closing.py`, and fits with SciPy L-BFGS. It reproduces, to five decimals, the primary losses and gain, the three planned sensitivities, omit-one, the coda-weighted gain and the verdict. Its bootstrap uses the same seed, so it agrees by construction; a second seed is under "After review". The descriptive rows were recounted only after review.

## Where the trigger helps and where it costs (post hoc)

These diagnostics were run after the frozen verdict and do not change it.

- **At the 79 trigger clicks the trigger helps**: W uses 26.79 bits against R2's 30.81, which is +0.045 bits per coda. W is better calibrated there (mean p 0.912 against R2's 0.850, observed 0.937). It pays 17.00 bits on the five misses (S05 rows 1135, 1313, 2859, 3682 and 4507) against 13.23 for R2.
- **At the other 636 clicks W does worse**: −0.068 bits per coda. Both models predict an end too often there (about 0.23 against 0.148 observed), and W more so. Adding the indicator changes the other coefficients, so it moves forecasts at clicks where it is zero. That is the opposite of T-1177's split A, where the loss sat at the trigger clicks.
- **A continuous gap scored better than the threshold**: C, which adds the log current gap, beats R2 by +0.051 and W by +0.083 (point estimates, no interval, unplanned model). This is a hypothesis for the next test, not a finding.
- Accuracy does not separate the models at the trigger clicks (both 0.9367). Overall, R2 is slightly ahead (0.8979 against 0.8909).

## What this does and does not show

- It is a held-out test of two frozen models on a collection neither was fitted on, from another year. It is **not** the test T-1177 asked for, which needs independent, blind annotations of new recordings from dates outside S01–S05. S05 is an automated annotation inside S01–S05 and part of W01's launch data (84 of the 162 Caribbean forecasts before withholding), and the two-click allowance was chosen after seeing those Caribbean outcomes ([closing.md](../../discoveries/closing.md#what-happened)). That favours W. In the test's favour (post hoc), 79 of the 90 codas have 13 or more clicks, and 78 of the 79 forecasts fall in codas of 12 or more clicks, so a length cap does not force the outcome. On this encounter the counting, elapsed-time and tempo rival is **not ruled out**. The trigger shows no detectable gain over it.

> Replaced after the independent review: "It is the held-out test T-1177 asked for, on a different collection, year and annotation method."

- Most of the score (636 of 715 opportunities) comes from clicks where the trigger is zero. There W differs from R2 only through refitted coefficients, and both models share a miscalibration. The primary comparison therefore mostly measures how adding the indicator shifts the other coefficients, not the trigger's own forecasts. This adds to T-1177's "no stable gain" on S01–S03. It does not touch W01's raw hit rate (74/79) or its matched-peer comparison (69/73 against 38.83 after withholding).
- The trigger does carry information at the clicks where it fires (post hoc). A model that used it only there would have gained. That variant was not planned, and it would be chosen after seeing this split.

## After review (post hoc)

A blind reviewer reran all three commands and confirmed every quoted number and the FAIL. It raised wording, recount-scope and fragility points. The [review script](../../experiments/w01_birth_rival_review.py) builds only on the separately written checker, not on the main scorer. No frozen number and no verdict changed.

- **Withheld rows re-derived.** Rows sharing any click time (TfS plus intervals, to 1 µs) with another row of the same recording are exactly 1243, 2005, 2006, 2111, 4792 and 4793. That matches the list copied from the overlap audit.
- **Recount scope extended.** The checker-based script now reproduces S01-only (−0.06963) and S02-only (−0.11525) training, all 96 rows (−0.01816, coda-weighted −0.00417), R2 − C (+0.05133), the accuracy table, and the trigger and other-click bits (0.34236 and 3.30066 for R2; 0.29767 and 3.36860 for W). S04 (12 codas, descriptive) is not recounted.
- **Small clusters move the recording-equal sign.** The 12 recordings hold 2, 2, 3, 3, 4, 4, 4, 5, 5, 15, 15 and 28 codas. Omitting any two recordings gives −0.06686 to +0.02294. Only 3 of 66 pairs leave a positive gain; the largest omits CETI23-287 (3 codas) and CETI23-289 (2). The 8 recordings with at least four codas give +0.02793. The coda-weighted gain stays negative, at −0.02324 (recording-cluster bootstrap −0.05931 to +0.02302).
- **The bootstrap with another seed** gives −0.11715 to +0.04160.
- **Correction to the plan text.** Its "data already examined" line pairs 74/79 (after withholding) with matched 72/76 against 42.17, which is the figure before withholding. After withholding the matched figure is 69/73 against 38.83. The plan is left as committed.
- **Wording.** "Added nothing", "matches" and "as well" were replaced with "no detectable gain; interval includes zero" here and in closing.md. (A README sentence was also reworded then. It was removed after the independent review, and LOG.md still said "matches" until then.)

> Replaced after the independent review: "Small clusters decide the recording-equal sign" (see the next section).

## After the independent review (post hoc)

An independent reviewer reran all four commands, recounted the result with its own code and confirmed every quoted number and the FAIL. The [second-review script](../../experiments/w01_birth_rival_review2.py) ([saved output](../../experiments/w01-birth-rival-review2-output.txt)) builds the gains on the separately written checker. No frozen number and no verdict changed.

- **The two smallest recordings are CETI23-282 and CETI23-289**, with 2 codas each. Leaving them out gives **−0.00222**, still negative. The +0.02294 pair (CETI23-287, 3 codas, and CETI23-289) is the two recordings with the lowest recording gain, so it was picked by outcome. Only 3 of the 66 omit-two pairs give a positive gain (+0.02294, +0.00288, +0.00285), and all three drop CETI23-289.
- **Size cuts do not settle the sign.** Keeping recordings with at least 3 codas gives −0.00222, at least 4 gives +0.02793, at least 5 gives −0.00229.
- **Coda weighting under each planned sensitivity** (combinations not in the plan): ridge 1 −0.02324, ridge 0.1 −0.00472, ridge 10 **+0.01278**, log-ratio form −0.00231. "Negative under every planned sensitivity" holds for the planned set, not for every choice.
- **Training dates.** The seven development dates include five with eligible codas: 2014-04-16 (17), 2015-03-02 (57), 2015-03-19 (7), 2015-03-26 (15) and 2015-03-31 (19). 2014-04-24 and 2014-04-29 have none.
- **`design()` and `fit()`** as redefined in the scorer give the same features, coefficients and held-out coda losses as T-1177's functions (largest difference 0 for R2, W and C).
- **Long codas.** 81 of the 90 scored codas have 12 or more clicks and 79 have 13 or more. 78 of the 79 forecasts (77 at 13 or more) fall in codas of 12 or more clicks.
- **Correction to the plan text.** It says T-1177's next test asks for scoring "on codas from a collection neither model saw"; T-1177 asks for independent, blind annotations from dates outside S01–S05. It says the models are "imported unchanged" from T-1177 and that the checker takes the "same arguments". The checker takes `--dominica`, `--pacific` and `--birth` but has no `--may` option, and `design()` and `fit()` are rewritten (above). The frozen scorer's verdict line still prints "matches or beats". The plan and scorer are left as committed.
- **Records.** The README sentence this PR first added to the W01 row was removed, following [#1177](https://github.com/DenisSergeevitch/whales2human/pull/1177), which tested the same rival on 354 codas over 56 dates and changed only a closing.md paragraph. This one-encounter test of 90 codas in 12 recordings has a planned interval half-width of 0.079 bits per coda, against a 1% threshold (condition 3) of 0.039.

## Limits

- **One encounter.** The 12 recordings are segments of a single encounter, so the bootstrap gives within-encounter uncertainty only. The animals may overlap with the Dominica development units (same population). This is a new collection and year, not a new population.
- **Annotation.** S05 is an automated annotation that counts overlapping calls ([T-88](third-click.md#why-we-withdrew-the-birth-encounter-as-a-listener-test)). The target is the annotated boundary. A detector's cutting rule (T03) is a rival neither model addresses. [#1941](https://github.com/DenisSergeevitch/whales2human/pull/1941) tested the missed-click part of T03, a single unmarked click, on S02 only; a detector that stops at a fixed gap is not tested here. On S01 [T-2902](closing-as-cut.md) ([#2902](https://github.com/DenisSergeevitch/whales2human/pull/2902), merged since) finds that a rule allowed to cut just before W01's warning gap recovers 79 of 115 marked ends, against 43 when the cut must follow that gap. *(Replaced on 26 December: "a detector that stops at a fixed gap remains untested".)*
- **Outcomes known.** The S05 W01 summary counts were public before the plan, and S05 is part of the data W01's two-click allowance was chosen on. The models, features, ridge and opportunity set were fixed earlier by T-1177 on S01–S03.
- **Timeline.** The first six commits came within 8 min 53 s (11:42:23 to 11:51:16, UTC+4) in the order plan, scorer and first run, recount and diagnostics, result page and records, fixes after the blind review, PR text removed. The blind-review fixes came 4 min 9 s after the records commit. Git shows the order, not the timing: it cannot show that no fit on S05 came before the plan commit.
- **Model family.** These are simple parametric logistic models. T-1177 showed that signs can flip with ridge and parameterisation. Here all planned variants agree in sign, but their sizes (−0.003 to −0.032) are small against the interval.
- No listener, intention or word is implied.

## Next test

Score R2, W and C, frozen as here, on new blindly annotated recordings containing codas of 13 or more clicks from encounters outside S01–S05, with several encounters so that encounter-level uncertainty is possible. A planned "trigger only where it fires" model (R2 everywhere, plus a trigger-click offset) is a fair new candidate. It needs its own plan and must not be tuned on S05.

Related: [T-1177](w01-count-clock.md) (same rival on S01–S03), [T-1942 previous-coda template](../current/w01-previous-template.md), [#1591](https://github.com/DenisSergeevitch/whales2human/pull/1591) (rhythm-matched peers), [#1941](https://github.com/DenisSergeevitch/whales2human/pull/1941) (T03, W01 against a missed click on S02), [#1500](https://github.com/DenisSergeevitch/whales2human/pull/1500) (prefix order at click nine, S02), [#1997](https://github.com/DenisSergeevitch/whales2human/pull/1997) (open; T-1997 adds two-gap tempo innovation to a continuous stopping hazard, S01 to S02), [#1564](https://github.com/DenisSergeevitch/whales2human/pull/1564) (merged; blind raw-audio W01, a different test), [overlap audit](overlap-audit.md).
