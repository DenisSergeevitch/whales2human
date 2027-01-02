# Plan · Does a stopping model without the 100 ms cut-off predict W01's matched-peer advantage?

@aklto with Claude Code (Claude Opus 5.5) · 26 December 2026 · branch `guide/w01-ending-guide` · committed before any number below was computed · **exploratory reanalysis of reused recordings**

This is the one new calculation of the [W01 question guide](../theories/current/ending-guide.md). The guide itself summarises the merged work; this plan covers only the calculation.

## The contradiction it addresses

Two merged pages on the same 354 eligible Pacific codas seem to disagree.

- [W01](../discoveries/closing.md#could-a-listener-just-count-clicks): at the trigger click, 123 of 129 matched forecasts end within two more clicks, against **105.17** expected from up to three same-date peers matched on click number, elapsed time (within 100 ms) and opening pace (within 10 ms). Excess **+17.83**. Dominica development: 52/54 against 32.67, excess +19.33.
- [T-1177](../theories/failed/w01-count-clock.md): a logistic stopping model **R2** that sees click number, opening pace, previous gap, recent tempo and the elapsed time before and through the current click (so the current gap continuously) gains nothing stable from adding the 100 ms indicator. Its LOG row says the matched-peer comparison is **untested** against R2.

Both can be true if the peer advantage is simply the information in the **length of the current gap**: peers are matched on elapsed time to the trigger click, which includes the long trigger gap itself, so a peer reaches the same elapsed time with a different (shorter) last gap and a longer earlier run. The question: **how much of the observed peer excess does R2, which has no 100 ms threshold, already predict at the same forecast and peer clicks?**

## Closest open pull requests (searched in titles and bodies for W01, T-1177, stopping model, peers, slowdown, 100 ms)

- [#3261](https://github.com/DenisSergeevitch/whales2human/pull/3261) (@aklto): W01 trigger against a frozen R2 on the held-out 2023 birth encounter, no detectable gain. Log loss on S05; no matched peers. Here: S02/S01, the matched-peer comparison itself.
- [#3284](https://github.com/DenisSergeevitch/whales2human/pull/3284) (@aklto): a scale-free slowdown against a counting rival fitted on S02 and scored on S28V and S782M; inconclusive. Different cue and catalogues, no peers.
- [#3285](https://github.com/DenisSergeevitch/whales2human/pull/3285) (@aklto): re-check of [closing-disjoint](../discoveries/closing-disjoint.md) with peers also matched on the last gap before the trigger. Changes the peers; here the peers are kept and a model scores them.
- [#1997](https://github.com/DenisSergeevitch/whales2human/pull/1997) (@SeiOkami): does local tempo innovation add to a continuous stopping model. Log-loss feature test, not the peer comparison.
- [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250) (@Tenischev): W01 in raw Gulf of Mexico sound with only the caller's clicks. New audio; bears on the cutting-rule rival, not on this contradiction.

## What I have already seen

The W01 counts above (observed and expected) and the T-1177 loss tables, both from the merged pages. I have not computed or seen any R2 probability at a forecast or peer click, nor any per-case decomposition.

## Data and units

- [S02](../SOURCES.md#s02-pacific-codas) `pacific_coda_data.csv` (Hersh et al.), SHA-256 `96bbf264…` checked with `experiments/check_inputs.py` under the key `S02/pacific_coda_data.csv`.
- [S01](../SOURCES.md#s01-dominica-dialogues) `sperm-whale-dialogues.csv` (Project CETI), key `S01/sperm-whale-dialogues.csv`, the seven development dates of `closing.py`.
- **Unit:** the annotated coda, selected exactly by `closing.py` `numbered_calls` (opening screen; Dominica cross-tag duplicate filter: same date, same click count, every gap within 2 ms, first view in file order kept). Grouping unit for uncertainty: **year** for S02 (as the T-1177 whole-year bootstrap), **date** for S01.
- **Matched forecasts and peers:** exactly as `closing.py` `score_calls`: trigger index k = first i ≥ 8 (0-based gap index) with gap ≥ 0.100 s; forecast click j = k + 1; hit = at most two clicks after click j. Peers: same date and source, at least k gaps, no gap ≥ 0.100 s among gap indices 7 … k−1, |elapsed − elapsed| ≤ 0.100 s, |pace − pace| ≤ 0.010 s; rank by dt + 4·dp; keep the nearest three (stable sort in file order). A forecast with no peer is not matched. The scorer asserts it reproduces 123/129 vs 105.17 (S02) and 52/54 vs 32.67 (S01) before anything else.

## Models (copied unchanged from T-1177)

Features and fitting are imported from [`w01_count_hazard.py`](w01_count_hazard.py) (`opportunities`, `design`, `fit`, `predict`): R1 = click-number bins (10, 11, 12, 13–15, ≥16), log opening pace, log elapsed time to click j−1, log previous gap, log mean of the three previous gaps; **R2** = R1 + log elapsed time through click j; W = R2 + 100 ms indicator. Logistic, ridge 1 on standardised features, intercept unpenalised, Newton steps. Training uses every opportunity (clicks 9 … first trigger or last click) of the training codas, as in T-1177.

A peer's opportunity at click j exists and is in T-1177's opportunity set, because the peer has at least j clicks and no gap ≥ 100 ms from click 9 through click j.

## Splits

- **B (primary).** S02 leave one year out: for each of the 14 years, fit on the other years, predict the held-out year's forecast and peer clicks. Peers share the forecast's date, so they are always in the held-out year.
- **A (secondary).** Fit on S01 development dates, predict S02.
- **D (secondary).** Fit on all S02, predict S01 development dates. **D′**: D with S01 rows 2494 and 2496 removed (second views of rows 2206 and 2208 that slip through the 2 ms filter, see [W01](../discoveries/closing.md#what-happened)).

## Score

For each matched forecast c with peers P(c):

- observed excess o_c = hit_c − mean_{h∈P(c)} hit_h
- model excess e_c = p(c, j) − mean_{h∈P(c)} p(h, j), with p the model's probability of at most two more clicks.

O = Σ o_c (reproduces +17.83 / +19.33). E_M = Σ e_c for M ∈ {R1, R2, W}. **Share S = E_R2 / O.** Residual U = O − E_R2.

Uncertainty: 9,999 bootstrap draws (seed 20261226) resampling **years** of matched forecasts with replacement (S02) or dates (S01), recomputing O, E and U; 2.5 and 97.5 percentiles for S and U. Also: S with each year left out (range), and the split into Galápagos 2013, Ogasawara 2007–2008 (the T-46 blocks) and the rest.

## Verdict rules (split B decides; A, D, D′ are reported, not decisive)

- **"The continuous gap accounts for the peer advantage"** if S ≥ 0.75 and the 95% interval of U includes 0. Then the two pages agree: the matched-peer excess is the gap-length information R2 already has, and the 100 ms cut-off is a convenient threshold on it.
- **"The peer advantage exceeds the continuous gap"** if the 95% interval of U lies above 0 and S ≤ 0.50. Then the matched comparison measures something R2 misses, and the contradiction is real.
- Otherwise **"partial, undecided"**.

**Controls planned:** R1, which lacks the current gap, should predict a small E (|E_R1| well below O) if the peers are matched on what R1 sees; a large E_R1 would mean the matching itself is unbalanced, and I report that before interpreting R2. W is reported for reference (it adds the threshold, so its E should be at least near R2's).

## Strongest competing explanation

That neither the threshold nor the gap carries the information, and both W01 and R2 forecast an **annotation cutting rule** (T03): a gap of about 100 ms or more is where annotators end a row. This calculation cannot separate a biological stop from a cut; it only decides whether the peer comparison and R2 disagree.

## Which progress check this could pass

Stage 2 Pattern, **settled** (the current level is 3 of 4). It **cannot pass here**: the recordings are reused, the rows were known, and one rival on spent data does not rule out the strongest rival (the cutting rule). The result that would pass "settled" is a frozen rule (W01 or R2) that beats the rival on independently and blindly annotated continuous recordings of 13+ click codas with documented sound after the end. The best outcome here ("exceeds") would only sharpen what such a test must include. I expect the bar not to move.

## Failure

The planned claim of the guide — that the two merged pages agree once the gap length is counted — fails if the verdict is "exceeds"; it is undecided if "partial". Every outcome goes on the guide page.

## Pre-scoring data checks

- Shared rows: S01 duplicate filter as above, D′ for the two known slips; S02 has one row per coda, but one peer row can serve several forecasts (closing-disjoint) — the year bootstrap resamples whole years, so a reused peer stays inside its group.
- No tables are joined and no clocks are aligned.
- Outcome present in the tested years: 17 of 285 Pacific forecasts miss; the scorer prints misses by split.

## Command

```sh
python3 -I experiments/w01_peer_model.py --dominica "$D/S01/sperm-whale-dialogues.csv" --pacific "$D/S02/pacific_coda_data.csv" --out experiments/w01-peer-model-output.txt
```

## Notes added 26 December 2026, after scoring and review

The plan above is unchanged. These notes correct or complete it.

- **Trigger index.** "First i ≥ 8 (0-based gap index)" is wrong. The scorer, like `closing.py`, starts at 0-based index 7, which is the eighth gap and ends at click nine. The published counts and all results use that. Read literally, the plan would start at click ten.
- **Opening screen in words.** The plan gives it only by reference. Each of the first eight gaps is at least 15 ms, and the first two are at most 230 ms. The pace is the median of the first six gaps; if one of the first two is at least 100 ms, it is the median of the six gaps after the larger of the two. It must lie from 30 to 60 ms. Peers pass the same screen ([W01](../discoveries/closing.md#try-it-by-ear-or-by-hand)).
- **"S02 has one row per coda" is not quite true.** Rows 19537 and 19539 (2000-08-05) agree within 0.029 ms at every gap, and both are among the 129 forecasts. The [post hoc output](w01-peer-model-posthoc2-output.txt) gives the result without one of them.
- **What Git can show.** This plan was committed 68 seconds before the scorer and its output. The commit order is right, but Git cannot show that nothing was run earlier. That rests on the author's word.
- **Closer earlier work.** [#1591](../theories/current/w01-rhythm-template.md) (merged, same owner) had already compared 279 of the 285 Pacific forecasts with rhythm-matched peers of other years. The plan should have named it.
- **Seed and settings.** The verdict rule turned out to sit on its edge. How often another seed, ridge, training sea or form of the gap changes the reading is in the [guide](../theories/current/ending-guide.md#new-calculation-does-the-gap-length-explain-the-matched-peer-advantage).
