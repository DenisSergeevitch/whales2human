# T02 · Can a fresh opening shape forecast an already started reply?

2026-12-26 · @SeiOkami with Codex · exploratory reanalysis.

Does signed relative lengthening in the first two intervals of local voice A forecast relative lengthening of the next interval of local voice B, after B has made three marks? B starts later than A. The rival explanation is shared pace and B's own pattern. The cue completes at A3; forecasts concern marked arrivals conditional on an observed B4. This is a timing test on annotations with retrospective local labels and unknown paths to the animals.

[#1513](https://github.com/DenisSergeevitch/whales2human/pull/1513) tests absolute interval copying and selects for continued A activity; its published S01 replay scored 755 gaps in 440 pairs. [#1551](https://github.com/DenisSergeevitch/whales2human/pull/1551) forecasts the ending of B from B3 (928 earlier and 222 later S01 pairs). [#3059](https://github.com/DenisSergeevitch/whales2human/pull/3059) uses the relative cue before the target call begins. [#2332](https://github.com/DenisSergeevitch/whales2human/pull/2332) shows why timing relative to B1 leaves adjustment during B open. The distinction here is signed shape beyond both opening paces, at B3, with a preceding completed B gap on identical pairs where available. Published counts are known; the registered outcomes remain unopened.

## Input and groups

[S01](../../SOURCES.md#s01-dominica-dialogues), Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas, Project CETI and the Dominica Sperm Whale Project (data collection and original annotation led by Gero and DSWP, curation by Sharma and colleagues). Use `data/sperm-whale-dialogues.csv` at `7228c8eed2cc27ddd23b74c51aeccec9d762389e`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`. Verify before parsing. The article is CC BY 4.0; table rights are unspecified. Publish code and aggregate counts, and link to the table.

Earlier reused dates and primary views: 2014-04-16 sw106a, 2014-04-24 sw114b, 2014-04-29 sw119a, 2015-03-02 sw061b, 2015-03-19 sw078a, 2015-03-26 sw085a, 2015-03-31 sw090a. Later reused dates: 2015-04-01 sw091a, 2015-04-07 sw097a, 2015-04-10 sw100a, 2016-04-24 sw115b, 2016-05-12 sw133a, 2016-05-13 sw134a. Pool 31 March and 1 April as one group for splits and uncertainty. Use leave-one-group-out for pooled exploratory predictions; report also later dates predicted using earlier dates only and omit 31 March training for 1 April. Repeat the primary estimate with available alternative tags substituted (sw106b, sw114a, sw119b, sw078b, sw090b, sw091b, sw100b, sw133b respectively). Other exports and views add no groups, and individuals can recur.

## Issuance and score

Group by full REC and assign tag/date from its first six characters. Use positive integer Whale labels. Reconstruct marks from TsTo and successive ICI columns up to nClicks. Round individual seconds to 100 ns, ties to even. Keep valid onsets for chronology and truncate later marks at the first missing, invalid or nonpositive gap. Source line counts the header as one.

For each B row, nominate the immediately preceding onset A. Exclude tied onsets, unassigned or same roles and start lags over 3 s. Both openings need two gaps each between 15 and 500 ms inclusive. Require A3 at least 50 ms before B3 and no third row onset in (B1,B3]. At B3 exclude any competing mark within 2 ms inclusive of any opening mark using only marks through B3. Issue once per B row. The primary sample requires A3 > B1. Wider sample retains both A3 > B1 and A3 <= B1, and reports each timing class. Fit identical model specifications independently for the two samples.

Target log(B gap3 / B gap2), using the marked B4 in [15,500] ms after B3. Separately count missing, late, short and ambiguous outcomes; ambiguity means an arrival from another row lies within 2 ms inclusive of B4. Neither A continuation nor a completed coda label enters the forecast or target eligibility. Report exclusions, issue counts, observable outcomes, excerpts, A and B rows and groups. Repeat with 5 ms conflict screens as sensitivity. Confirm that withholding marks after B3 preserves issuance and predictor values.

## Baseline and cue test

For an opening define pace as (log(g1)+log(g2))/2 and shape as log(g2/g1) using gaps in seconds. B3 baseline uses B's current pace and signed shape, A's current pace and absolute shape, B1−A1 and B3−A3 in seconds, and common history before A1. History uses the previous 15 s in the same REC: log(1+onset count), log(1+B role onset count), median log first gap of any row and the pace and signed shape of the latest opening for each of A and B's roles. Require each historic first gap or opening to begin and finish within this interval with gaps in [15,500] ms. Latest is by completion time then lower source line. Use log(0.2) for missing log gaps or pace, zero for missing shape and one missing flag for each of the three summaries.

Both fits use identical scored cases. Fit ridge with training-only centering and population standard deviation scaling, constant inputs set to zero, an unpenalized intercept and objective mean squared error + 0.01 times the sum of squared slopes. The fresh fit adds signed A shape with a nonnegative slope; if unconstrained slope is negative use the baseline fit. Average squared losses first within group and then equally across groups; report relative gain (baseline minus fresh divided by baseline), group and excerpt leverage, case wins and misses, and repeat after dropping each group and refitting. A distinguishable prediction differs by at least 0.01 log units.

Control holds absolute A shape and pace fixed and rotates A signs within group, REC, ordered roles, start lag (<250 ms or >=250 ms), pace (<log(0.2) or >=log(0.2)) and absolute shape (<log(1.25) or >=log(1.25)). Sort cases by B onset and source line. In each of 999 draws choose a uniform circular offset in each stratum (Python Random seed 261226), retain singletons and refit the signed predictor. Report numbers of cases and groups in mixed-sign strata and the upper-tail fraction with numerator and denominator incremented by one.

## Timing check and decision

On primary scored pairs with B2 < A3, compare the post-cue fit with a separate retrospective preceding-endpoint fit predicting log(B gap1). Use the same pairs and loss definition. The preceding baseline uses the common history, B1−A1 and the A pace and absolute shape as symmetric retrospective controls. Exclude both current B gaps and B3−A3. Add the same signed A predictor only to the fresh fit. Report both relative gains and their difference; repeat without the largest timing-check group (ties by earliest date). Comparable gain for the completed preceding gap weakens the interpretation as a fresh cue, also allowing selection on the timing of B2. The timing analysis concerns only this selected subset.

Minimum for the primary comparison is 50 distinguishable scored pairs across five groups and 20 cases in mixed-sign strata across three groups. Support requires at least 5% relative gain, positive gain after each group deletion and matched upper-tail fraction <= .05. For temporal specificity require 30 pairs across four groups, a positive post-cue gain there and post-cue gain at least five percentage points above the preceding gain. Insufficient support leaves the specific estimate inconclusive even if the wider comparison is estimable. With enough support a failure retires this forecast rule. If only the primary score passes, report conditional predictability without temporal specificity. Shared activity, movement and possible misassignment remain. [#3207](https://github.com/DenisSergeevitch/whales2human/pull/3207) motivates the separate-view sensitivity for shared middle-click timing error. Independent paths, clock bounds and confirmed coverage would be needed for a recipient claim.

After clearance, replay and independent check from a full checkout with Python 3.11+, NumPy, one CPU thread:

```sh
python -I experiments/recheck-s01-fresh-opening-shape/score.py /path/to/sperm-whale-dialogues.csv
python -I experiments/recheck-s01-fresh-opening-shape/check.py /path/to/sperm-whale-dialogues.csv
```
