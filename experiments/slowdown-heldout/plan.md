# Plan · Does a slowdown forecast a coda's end beyond counting, on catalogues no stopping model has seen?

Branch `slowdown-heldout-catalogues` · owner: the contributor running this branch (handle to be filled at submission) · agent: Claude Code (Claude Opus 5.5) · plan written 25 December 2026, **before any model is fitted or scored**.

## Progress check this study could pass

Stage 2 **Pattern**, check **settled** (now 3 of 4). The strongest rival named on the progress bar is that counting explains part of W01's success. [T-1177](../../theories/failed/w01-count-clock.md) could not show the 100 ms trigger adds to a learned counting + elapsed + tempo model (R2) on reused Pacific dates; its next test asks for R2 and a trigger frozen before scoring recordings outside S01–S05. No such collection has long rapid codas (S782M caps at 10 clicks, S28V at 12, S24G at 10). So this study tests **the general form of W01's idea — a gap that is long relative to the call so far marks the end — on every coda of 3–10 clicks**, frozen on the Pacific and scored once on two collections no stopping model has used.

- **Pass (supports settled for "a slowdown forecasts the end beyond counting"):** in **both** test collections the held-out gain of W\* over R2 is > 0, is ≥ 1% of R2's loss, and its 95% social-group bootstrap interval lies above 0.
- **Rival explains it (a full negative result):** in both test collections the gain is ≤ 0 or its 95% upper bound is below 1% of R2's loss.
- Anything else: **inconclusive**.

Even a pass bears on the slowdown-as-end-marker pattern in general, not on W01's exact 100 ms rule or its matched-peer table; the maintainer decides whether it moves the bar. A pass on the annotation boundary does not say what any listener does.

## Question and comparison

- **Acoustic distinction:** whether the gap just completed (ending at click k) is at least **2 ×** the median of all earlier gaps in the same coda (indicator S). The factor 2 is taken a priori from W01: 100 ms against a 30–60 ms opening pace (centre 45 ms) is ≈ 2.2×; rounded to 2. Not tuned.
- **Prediction time:** at click k, using only gaps g1…g(k−1).
- **Outcome:** the annotated coda ends at click k (no further click). Unit of outcome: one opportunity (coda × click). Unit of scoring: the coda (sum of its opportunities' log loss in bits). Unit of independence: the social group (below).
- **Caller / recipient / behaviour:** no recipient. This is Stage 2 (the sound itself). No caller identity is used.
- **Expected direction:** S = 1 raises the chance this is the last click.
- **Strongest competing explanation (the rival R2):** a listener that counts clicks, knows the elapsed duration before and through the current click and the recent tempo. Because R2 holds log elapsed time before and through click k, it already sees the current gap's length continuously (T-1177 second review). W\* asks whether the *relative* slowdown, as a threshold, adds anything.

## Data (all already in the shared data folder, checksums verified at run time)

| Role | Source | Rows used | SHA-256 |
| --- | --- | --- | --- |
| Development (fit both models) | [S02](../../SOURCES.md#s02-pacific-codas) `pacific_coda_data.csv` | all rows | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` |
| Test 1 | [S28V](../../SOURCES.md#s28v-caribbean-repertoires) `rsos211737_si_002.xlsx`, sheet `FULL` | `Year` 2019 or 2020 only (6,181 rows; these years postdate S01 2005–2018, S19A 2014–16, S04 2018 and predate S05 2023, S62R 2022–23) | `0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8` |
| Test 2 | [S782M](../../SOURCES.md#s782m-mediterranean-dialects) `mediterranean_codas.csv` | all rows with `codacontam` = `clean` | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` |

**Already examined before this plan:** for S28V, the click-count crosstab by year, opening medians of a few 2019–20 long codas, the number of W01-eligible codas by year (6 in 2019–20), recordings, dates, groups and units of 2019–20 (333 REC, 57 dates, 55 `FVgrp`, 34 `FVUnit`). For S782M the column list, year counts, 116 `grpvar`, contamination flags. No hazard, end rate by click or slowdown statistic was computed on either test set. S02 has been used by T-1177 and many W01 pages; S782M by several within-coda timing pages (closing-gap variability, linear ramp, adjacent coupling, last-gap scaling [#2850](https://github.com/DenisSergeevitch/whales2human/pull/2850), T-2603, T-851) that describe last gaps but fit no ending forecast. S28V 2019–20 was used for daily dialect scores (T-329), clan pauses (T-1026) and five/six last gaps (T-2603). This is therefore a **held-out test of a frozen model on collections never used to fit or choose an ending forecast**, not a blind test of never-seen recordings.

## Who qualifies

1. A coda row qualifies if its click count n (S02 `nclicks`, S28V `NumClicks`, S782M `nclicks`) is 3 to 10, and its first n−1 gaps (`ICI1`…`ICI(n−1)`) are all finite and > 0. The cap of 10 is the S782M ceiling, applied to every collection so all three sample codas alike. Rows failing any rule are counted and listed by reason.
2. S782M: `codacontam` must be `clean` (contaminated codas have overlapping clicks of another whale).
3. **Opportunities:** clicks k = 3 … min(n, 9). At k = n the outcome is 1, else 0. Click 10 of a 10-click coda is not an opportunity (forced by the cap). k starts at 3 so that at least one earlier gap exists.

## Features (at click k; c = g(k−1) the current gap; E(j) = g1+…+g(j−1) the elapsed time to click j)

R2 (rival), adapted from T-1177's R2 to codas of any length:
1. click-number indicators for k = 4…9 (k = 3 is the base);
2. log g1 (opening pace; always earlier than c for k ≥ 3);
3. log E(k−1) (elapsed before the current gap);
4. log E(k) (elapsed through click k);
5. log g(k−2) (previous gap);
6. log mean of g(max(1,k−4)) … g(k−2) (up to three gaps before the current one; recent tempo).

W\* = R2 + S, where S = 1 if c ≥ 2 × median(g1 … g(k−2)), else 0.

Diagnostic only (no verdict): C = R2 + log c.

Logistic regression, intercept unpenalised, ridge penalty λ = 1 on the other coefficients (sum of squares, added to the summed log loss in nats), features standardised with means and SDs from the development data only. Fitted once on all S02 opportunities. No refitting, recalibration or intercept change on test data.

## Score and uncertainty

- Coda loss = sum over its opportunities of −log2 p(outcome). Within each test collection, average coda losses within each cluster, then average clusters with equal weight. Gain = loss(R2) − loss(W\*); positive favours the slowdown.
- **Clusters:** S28V 2019–20 `FVgrp` (social group seen; 55 groups, nearly all one day each). S782M `grpvar` (116). Groups can recur across days in the same unit; sensitivity: cluster on S28V `FVUnit` (each `UNK` group kept separate) and S782M `socunit` where present (else `grpvar`).
- 95% interval: 9,999 bootstrap resamples of clusters, seed 20261225, percentile.
- Also reported (not deciding): coda-weighted gain; leave-one-cluster-out range; clusters won/lost; gain at ridge 0.1 and 10; the factor 1.5 and 3 in place of 2; a secondary outcome "at most two more clicks" (W01's target) on k = 3…7 only (at k ≥ 8 it is forced by the cap); gain within S28V by island (`LocName`).
- Development fit statistics (S02 in-sample gain) are printed but do not decide anything.

## What would make the forecast fail

Gain ≤ 0, or a 95% interval that reaches 0, in either test collection. Under the rule above a negative or null gain in both, with upper bounds below 1% of R2's loss, means counting + elapsed + tempo fully explains the slowdown's information there.

## What this cannot exclude

- The outcome is the annotators' end of a coda. A consistent cutting rule (T03) would make long gaps mark ends by construction; neither model separates that.
- S28V may have dropped or cut codas longer than 12 clicks and S782M longer than 10; capping all collections at 10 makes sampling alike but changes the population (long rapid codas, W01's own domain, are absent).
- Different coda repertoires (e.g. Mediterranean "3+1" types with a long final gap) may make the relative slowdown easy to learn in one ocean and misleading in another; that is part of what a transfer test asks.
- Ridge strength and feature form moved T-1177's sign; the primary λ = 1 and the forms above are fixed here and the sensitivities are reported.

## Closest open and recent work

- [#1177](https://github.com/DenisSergeevitch/whales2human/pull/1177) (merged, T-1177): the R2 rival and the 100 ms trigger on W01-eligible codas, S01→S02 and S02 leave-one-year-out. This study reuses R2's form on all codas of 3–10 clicks and scores two new collections.
- [#1997](https://github.com/DenisSergeevitch/whales2human/pull/1997) (open, @SeiOkami): local tempo innovation added to a continuous stopping hazard, on S01/S02; reported failure with all-positive classifications. Different feature (innovation, not a fixed relative threshold) and no new collection.
- [#2990](https://github.com/DenisSergeevitch/whales2human/pull/2990) (open): termination at click five from four gaps, tempo-normalised order vs raw gap multiset. One click position, no counting rival.
- [#2850](https://github.com/DenisSergeevitch/whales2human/pull/2850) (open): raw last-gap size scales with opening tempo in S782M and S03. Describes the size of the final gap given the coda ended; does not forecast whether a click is the last.
- [#2902](https://github.com/DenisSergeevitch/whales2human/pull/2902) (open): the warning gap may already be the cut (W01 as a cut rule). Bears on the annotation-boundary limit above.
- [#1591](https://github.com/DenisSergeevitch/whales2human/pull/1591) (rhythm-matched peers, inconclusive) and [#1500](https://github.com/DenisSergeevitch/whales2human/pull/1500) (rising prefix): other W01 rivals; not repeated.
- Unpublished claims of this contributor in the shared claims file: `w01-birth-rival` (S05 birth encounter), `w01-previous-template`, `w01-rhythm-template`, `w01-count-hazard`. This study uses none of their collections as test sets.

Encounters shared with the closest result: none. T-1177 tested on S02 and S03; this study only fits on S02 and tests on S28V 2019–20 and S782M. The observation that separates the explanations: whether the threshold indicator lowers held-out loss on these two collections beyond R2.

## Commands (to be added with the scorer)

```sh
python3 -I experiments/slowdown-heldout/score.py <data-dir>
python3 -I experiments/slowdown-heldout/check.py <data-dir>
```

`check.py` will be a separately written recount (different loader and optimiser) that recomputes every number the verdict rests on.
