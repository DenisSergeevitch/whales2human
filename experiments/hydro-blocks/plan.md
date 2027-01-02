# Why did a nearby peak miss the list of 29?

2027-01-01 · @ivanbaluta · exploratory measurement diagnosis · base `a51690aabe`

The closest result is [#5479](https://github.com/ivanbaluta/whales2human/blob/1d07cb51aac4920197175eb7bec39e59c32363bb/theories/current/hydro-turnover.md). On these same two HydroMoth dates, different selections accounted for most of the loss in timing agreement after lowering the upper cutoff. If a nearby maximum would still miss the budget without a neighbor, limited rank suffices. If it could beat the last winner, spatial exclusion in time is necessary. [#2248](../id-markcompetition-plan.md) studied missing candidates on different recordings.

We already saw the WAVs, lists, old links and breakdown into timing and selection. This plan precedes the count of blocking mechanisms. No new encounters, training, tuning or biological labels. After a complete block is available, diagnose an offline selection rule. Known caller, recipient, earlier behavior, forecast horizon and response are all absent. A nearby peak could be another sound, including machinery noise or an echo.

## Reconstruct the decisions

Use Greta Jankauskaite et al., [Zenodo 17282717 v1.0](https://doi.org/10.5281/zenodo.17282717), CC BY 4.0. Require the [same 54 WAV hashes](https://github.com/ivanbaluta/whales2human/blob/a8a9721fe62336013b89944546af4aee6439b5af/experiments/hydro-peaks/inputs.sha256), [#2154 manifest](../id-hydrohold-manifest.csv) and the [#5479 timing table](https://github.com/ivanbaluta/whales2human/blob/1d07cb51aac4920197175eb7bec39e59c32363bb/experiments/hydro-turnover/peaks.csv) with LF SHA-256 `adb70d772bbab0f78addf7f97189acdc371427db1cee35786930b3515bae629c`. Reproduce all 6,264 centers using the [corrected #5476 scorer](https://github.com/ivanbaluta/whales2human/blob/a8a9721fe62336013b89944546af4aee6439b5af/experiments/hydro-peaks/score.py). Stop on mismatch, missing data or a degenerate input. No quality exclusions.

- Same split as [#5479](https://github.com/ivanbaluta/whales2human/blob/caa80bedc9f3ba19caad936709dc380ca9fcee43/experiments/hydro-turnover/plan.md). Primary pairs have selected = 0. On 12 May 2024 four paired minutes on devices 09/10 and eight on 11/12. On 13 June six on 15/16. The six selected = 1 and three [#2151](../id-hydroblind-hashes.txt) pairs are descriptive and share those deployments.
- Split 55 s mono PCM16 WAVs at 20 s. A is the odd 48 kHz device. Convert even B from 192 kHz in each block separately by SciPy resample_poly(1,4), zero padding and default Kaiser beta 5. Center each 35 s block by its mean. Independently apply SciPy butter(4, edges in Hz, btype="bandpass", fs=48000, output="sos") then sosfiltfilt with odd padding of 27. Use 3-20 vs 3-12 and 6-20 vs 6-12 kHz.
- Choose on A [23,52) s and B at fixed B minus A offsets +5, +6 and -304 ms in deployment order. For each filter rank centered 49-sample mean square with centers 480 through 1,392,000 - 481 inclusive. Take the highest positive score, earliest index on ties, resolving scores within 128 float64 epsilons relative to the maximum with exact sums of squares of represented samples. Suppress all centers at circular distance strictly below 9,600 samples (200 ms). Repeat to 29.
- At either upper edge a link joins A and B within 144 samples inclusive. For the fixed clock use indices from the two interval starts. For the local check subtract (local minus fixed) times 48 samples from B for linking only, without wrapping or repicking. Use the [#5479 local offsets](https://github.com/ivanbaluta/whales2human/blob/1d07cb51aac4920197175eb7bec39e59c32363bb/experiments/hydro-turnover/peaks.csv) from the separate first 20 s.

## Two obstacles can coexist

For each source link ask separately on A and B whether the other filter selected a center within 480 samples (10 ms inclusive) of the corresponding source endpoint on that recorder. No wrapping. Repeat at 240 and 960 samples (5 and 20 ms). Keep only links missing at least one such partner. Primary direction is losses from 20 to 12. Diagnose gains by reversing the filters, without letting gains decide the primary prediction.

For each missing endpoint take the strongest **target-filter** center in that neighborhood before suppression, clipped to eligible centers. Use the same energy and tie rule as selection, on the recorder's own time axis. Keep all other candidates and their scores fixed.

1. **Rank barrier.** The best center does not precede the actual 29th winner in descending energy, then ascending sample order. It would still miss the list if this center alone could ignore all suppression. The first winner it could displace would have the same predecessors up to that step.
2. **Neighbor barrier.** At least one of the first **28** selected centers on that recorder lies at circular distance strictly below 9,600 samples from the best center. A later mask applied by pick 29 cannot prevent entry. Check that the first blocker precedes the candidate in score order.
3. Count rank alone, neighbor alone and both separately. Neither indicates a broken reconstruction. Also count when the union of those 28 masks covers **every** eligible center in the neighborhood. Blocking its strongest center does not imply this. Keep any cases blocked only across the circular boundary visible.

These are constraints at a fixed shortlist, not counts recovered by increasing the budget or removing suppression globally. A low rank relative to this file need not imply lower absolute energy across filters.

## Decision

One selection loss has weight one. If both endpoints are missing, give each half. Report raw endpoint counts and weighted shares. Within a date, sum the link weights of each category separately by deployment, divide each deployment sum by its paired minute count (including zero-loss minutes), add these rates and divide by the corresponding total rate. Repeat for gains separately. Abstain if the primary denominator is zero.

Predict **rank alone exceeds half** of the losses at both lower cutoffs on both primary dates with 10 ms and fixed time. Assigning every joint case to the neighbor must still leave a rank majority. A share at or below half in any of these four comparisons fails that prediction. Require the same strict majority for both clocks at all three radii and after dropping each paired minute separately at the main setting, recomputing the deployment weights. A positive primary result with a failed safeguard or missing denominator is unresolved. Report joint cases even if the prediction fails. Verify independently against the previously scored links. No treating endpoints or dates as independent replicates.
