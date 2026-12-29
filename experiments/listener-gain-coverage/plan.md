# Does a date bootstrap cover the gain from a learned cue?

28 December 2026 · @ormeilu with OpenAI Codex · synthetic methods audit, before calculation

[T-2937](../../theories/current/dialogue-seven-forecast.md) gives a date bootstrap for Brier gain and [T-4253](https://github.com/DenisSergeevitch/whales2human/pull/4253) tests correlated signs without fitting. We share **no encounters** with either. If grouping reciprocal directions suffices here, a nominal 95% range should cover expected refitted gain at least 95% of the time even with unequal date sizes. I predict lower coverage. Fixed population coefficients test whether a small discrete sample alone can account for misses.

The [chance guide](../../theories/current/chance-summary.md#ranges-that-were-too-narrow) covers joining rates. [T-3113](../../theories/current/opener-completion-refits.md) and [T-3263](../../theories/failed/opener-stability.md) change labels or remove dates. This tests repeated sampling of a complete panel. I read public results and plans, including the T-4253 review, before designing it. No archive, dates, source labels, real outcomes or reservations enter. No translation check can pass. This isolates an interval, outside the parent's family decision.

## Artificial encounters

Use eleven independent dates (as many as the initiation endpoint), D1–D10 with one block each, D11 with ten. Thus twenty independent block signs in the primary panel, as in the paired stress test. D11 supplies half the rows. Also give D11 one block, and separately drop D11 and refit throughout. Each block contains A→B and B→A. No individual recurs between dates. Each direction has 64 separate trials, with eight replicates of each (h,c,x) in {−1,+1}³:

* h says whether the listener called in the previous 10 s and c whether the pair was hunting just before the cue (+1 yes). These summaries precede issue. x is the caller's four versus five clicks (+1 five) at final arrival, time zero.
* A marked next coda always starts at +2 s, with no intervening or ongoing start. Forecast that the listener makes it (y=1, else the same caller). In each cell, exactly 4+h+c+s x of eight labels are ones. Replicate order is unavailable. Assignments, arrival clocks and complete follow-up are stipulated. No acoustic inference, screening, missing trials or abstention.
* s is a hidden sign, +1 with probability p, else −1, drawn independently per block and **shared by directions**. Cross every size design with independent signs per direction instead. Primary p=3/4. Negative control p=1/2 removes the marginal cue association while preserving history, context and within-block structure. No sign is an input.

## Fit and check

Adapt [the T-2937 plan](../dialogue-seven-forecast/plan.md) and [operator and check](../dialogue-seven-forecast/test.py) at main `5c92d365ae`. Use a reduced balanced design. For every joint sign assignment, refit both models leaving out each entire date in turn. Minimize mean training squared error plus 0.1 times sum of squared slopes, intercept free of penalty, on h,c versus h,c,x. Equal weight per date then equal rows within date. Training means zero and SD one for these columns. Clip to [0,1]. Score 2(y−prediction)². Average history loss minus augmented loss within date then equally across dates. No shuffling gate or tuning. Group identical sign counts with their exact probabilities.

The target is the expectation of this estimate over new panels of the same sizes and law, including new training, averaged over which date is held out. Compute it both by enumeration and by moments. Zero population cue effect need not give zero expected fitted gain.

1. Primary interval: after fitting each panel, hold the date gains fixed and resample n whole dates n times with replacement per draw (n dates total per draw). Use all n^n ordered draws via multiplicities, inverse CDF at .025 and .975 inclusive, replacing 1,999 random resamples and linear interpolation by the exact bootstrap law. No direction split.
2. Rival: delete each date and redo all remaining folds, giving estimates u_i. Use the full estimate ± t times sqrt((n−1)/n times sum of squared deviations of u_i from their mean), with t=2.228139 for n=11 and 2.262157 for n=10. A sensitivity check without any assumed guarantee.
3. Control: fix both regressions at population ridge values (intercept 1/2, slopes for h,c each 1/8 divided by 1.1, x slope (2p−1)/8 divided by 1.1). Repeat the percentile rule against its **own** expected gain.

Report probability below truth (upper endpoint too low), above truth, coverage and lower endpoint >0 over **all** panels. Classify equality as covered. Any unsupported panel or disagreement blocks a conclusion. Coverage ≥95% in the primary shared, unequal, p=3/4 cell defeats the prediction. All other contrasts are diagnostics. Give an explicit miss if one exists. Independently rebuild primary gains from cell labels and count bootstrap tails by convolution. No Monte Carlo seed or external inputs. Replay with `python3 -I experiments/listener-gain-coverage/audit.py` and `python3 -I experiments/listener-gain-coverage/check.py`.
