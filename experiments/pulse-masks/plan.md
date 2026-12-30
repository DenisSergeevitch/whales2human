# Does it matter which pulses stay unchanged?

T-2648 · @ivanbaluta · 29 December 2026 · paired synthetic sensitivity analysis

[In #4699](https://github.com/ivanbaluta/whales2human/blob/707bb1a6c90d50f101b6cdf7b4e54dc252449ce8/theories/failed/split-amplitude-swap.md) swapping both parts of every artificial pulse gave a stage gap 5.60 points larger than leaving overlapping pulses alone at 10 Hz after second differences (D2). That comparison was added after scoring. Both the number and the positions of the unchanged pulses differed. We reuse exactly those synthetic schedules and noise, with no shared field encounters. If the positions matter, keeping the same number of pulses unchanged at random should give a larger gap than specifically protecting the overlapping pairs. If the fraction of unswapped pulses alone drives the result, the two partial swaps should give similar gaps.

The [previous scores](https://github.com/ivanbaluta/whales2human/blob/707bb1a6c90d50f101b6cdf7b4e54dc252449ce8/experiments/pulse-swap/results.txt) and [energy comparison](https://github.com/ivanbaluta/whales2human/blob/50e7032d79d638c0e940e7a10b41e75d18dd9893/theories/current/filtered-energy.md) are known. No random selection below has been scored. This is exploratory reuse of simulations. Offline after both windows. No field data, caller, listener, behavior, forecast, clock estimate or playback.

## Generate the records

Use Python 3.12.10, NumPy 2.2.6, SciPy 1.15.3 and binary64 with one BLAS thread. Use NumPy default_rng (PCG64), independent seeds by replicate. Run the entire design once, no search over parameters or seeds.

- 32 replicates r = 0 through 31. Each is a new fitted record. Run at 10 Hz first and repeat at 12.5 Hz using the same schedules. These are paired checks. Never pool rates as independent records.
- Each schedule uses its own generator default_rng([4652,r,c]), c = 0 for the list, 1 for an unrelated pulse train. First draw 80 independent uniform [0,1) offsets, then an 80 by 48 array of independent uniform [0.3,0.8) gaps in seconds in row order, following the [#4652 test range](https://github.com/ivanbaluta/whales2human/blob/d24aacb3fffcd060c46cd63251a8ed1863322e44/experiments/sample-shift/test_sample.py). For row j = 0 through 79 begin at 120 times (j + 1 if j >= 32, else j) plus 30 seconds plus the offset. Add the cumulative sums of the gaps to that start. Use the first 48 marks for rows 0-31 (discard the last gap and mark), all 49 for rows 32-79. No other selection. The empty slot separates training from test. With this spacing all blocks fit with the 17 s controls, sample shifts and interpolation.
- For rate f, independently draw a raw array of shape (81 times 120 times f, 3) in row order from standard_normal with default_rng([28122026,r,int(2*f)]). Sample zero is second zero. Compare this noise alone, the same noise plus pulses at all listed marks, and the same noise plus pulses at all unrelated marks. Always fit and test against the **list**. Unrelated pulses share block timing, count and gap law, with independent starts and gaps.

## Choose which pulses to leave unchanged

Follow the [#4699 placement](https://github.com/ivanbaluta/whales2human/blob/ba6432bbc5e310c93911c788fe2afc42ccfa8dfc/experiments/pulse-swap/plan.md). At mark t let i = floor(f*t), u = f*t - i and Q(f*t) = i+1 when u >= 0.5 and i otherwise. Put x = 0.5 times (1-u) at i and y = 0.5 times u at i+1 if unchanged. Otherwise put y then x, even at integer marks. Include every pulse, including the 49th late mark. Add just these contributions to raw axis one. Never change noise, times, reads, backgrounds or reversed alternatives. Refit separately on each record. Never replant when scoring.

Consecutive i and consecutive Q must be at least three apart. The only possible D2 overlap between marks is one sample shared when consecutive i differ by three. Call both marks in any such pair protected, even if a shared term vanishes. Count a mark in two pairs once. Let m be the number of protected marks in the complete block of n = 48 or 49 pulses. Compute separately for each rate, run, block and schedule, before adding noise. A mask is the set of marks left unchanged. Apply these rules in early and late blocks alike.

- **Full.** Swap every mark. This is swapped in #4699.
- **Free.** Keep the m protected marks unchanged and swap the rest, as in #4699.
- **Random, primary.** For draw d = 0 through 15 and row j = 0 through 79 use default_rng([4699,r,int(2*f),c,d,j]).permutation(n) on zero-based indices in time order. Keep the first m unchanged. All subsets of m marks have the same probability. Draw independently for c = 0 and 1. Keep coincidences, repetitions and blocks with m = 0 or n. No redraws.
- **Scaled.** Take the same random mask. Multiply all pulse amplitudes in the block by the square root of free divided by random clean D2 energy for that block, before adding noise. This restores the total, changes peak heights and leaves local overlap in place.
- **Phase.** Use that same permutation. Within each quarter floor(4u) = 0,1,2,3 keep the first as many indices in permutation order as there are protected marks in that quarter. This matches the counts by fractional position as well as the block total. No scaling.

Use a single placement across the two late starts, both operators, all four reads and all nine shifts. No later block enters an early fit. The mask uses the injected schedule, including on unrelated pulses. The classifier always reads the listed times.

For each actual ordered pair of amplitudes a,b, isolated D2 energy is F = 6(a squared + b squared) - 8ab. The complete energy is the sum of F plus 2 times the earlier b times the following a for each floor gap of three. Include mixed orientations. Check clean energy by differencing each padded raw block twice, also for scaled blocks. Require absolute and relative tolerance 1e-12. Require exact retained counts in each block, and in each quarter for phase. Stop on invalid spacing, padding, counts or energies. Show the number of protected marks and pairs, how many pairs keep both or just one member, the mean absolute amplitude centroid shift in samples over all marks (zero if unchanged, otherwise abs(1-2u)), cross terms as a fraction of total energy, mean D2 energy per mark and range of scale factors. For random rules sum equally across draws, with no repeated starts.

## Fit and compare the same windows

Follow the [T-2648 estimator](../click-imprint/score.py) and [#4652 rules](https://github.com/ivanbaluta/whales2human/blob/453447371fc3d8a87da3ad236d4fdaaee0f088a9/experiments/sample-shift/plan.md). Use every record under two operators. Primary D2 at raw sample i is raw[i+1] - 2 raw[i] + raw[i-1], computed by two successive differences. Diagnostic I reads raw[i] with the same center and no differences. No additional preprocessing. Fit separately per replicate, rate, arm, operator and training step. Use the identical raw array for both operators within an arm.

1. Read five three-axis positions centered on each mark, j = -2 through +2, with training step k = 0, -1 or +1. The baseline reads at f*t + j + k, using i = floor(f*t), u = f*t - i and linear weights 1-u and u at i+j+k and i+j+k+1. In the nearest test read just Q(f*t)+j+k. The processed array index for raw position n is n-1 for both D2 and I. Flatten in time then axis order, normalize each 15-vector to unit length (zero stays zero), then average the 48 vectors. Stop on a nonfinite value, invalid index or singular fit.
2. For each of the 32 early blocks subtract from its vector the average of the vectors with marks moved by -17 and +17 seconds before sampling, using the same k. Let C be the population covariance of those 32 contrasts. Add 0.1 times trace(C)/15 on the diagonal. Solve this regularized system against their mean. Divide the solution by its standard deviation under the regularized covariance. Freeze that weight vector.
3. In each of the 48 late blocks take marks 1-48 and 2-49. For each start reflect interior times around the midpoint and reverse their order to reverse gaps while retaining both endpoints. For late step l = 0, -1 or +1 compute each alternative's vector as above, both using l. Compare dot products against each fixed early weight. Give the list 1 for a higher score, 0.5 on exact equality, 0 otherwise. No late background requirement. No sign reversal or replanting. Average the 96 decisions in a replicate, then weight replicates equally. Call this matrix P(k,l). Pool no individual choices for inference.

## Cross the two choices

Write the training method first, then late scoring. L uses linear weights. N reads the nearest sample. Train L and N separately, including both backgrounds in the chosen method. In both cases translate each early time by 0, -17 or +17 seconds before sampling, including at 12.5 Hz where the offsets span 212.5 samples. Reverse late gaps **in seconds** using first + last - corresponding reversed time for each interior mark, then sample both candidates with L or both with N. No reversal on indices or adjustment of the 17 seconds. Apply integer steps after computing indices and fractions.

Keep each fitted template fixed across the two late methods and use exactly the same late vectors across the two fits. Compute all nine step combinations for LL, NL (only training direct), LN (only late direct), NN. No selection, tuning or refitting on late data.

Define D = P(0,0) minus the mean of P(-1,0) and P(+1,0). Use unrounded scores, subtract vote counts before dividing by 96. The stage comparison follows [#4682](https://github.com/ivanbaluta/whales2human/blob/3bb763b91d2cdc11514d600f5ed9086f154972c7/experiments/readout-stages/plan.md).

## Replay gates

Check [#4699](https://github.com/ivanbaluta/whales2human/blob/707bb1a6c90d50f101b6cdf7b4e54dc252449ce8/experiments/pulse-swap/results.txt) before interpreting random placements. Require no ties, neutral controls and all alignment decisions passing for full and free. Check each listed D in points to within 0.00001. Stop on mismatch.

| Hz | Operator | Rule | LL | NL | LN | NN |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 10 | D2 | full | 28.30404 | 24.38151 | 28.54818 | 27.01823 |
| 10 | D2 | free | 25.29297 | 22.81901 | 21.38672 | 20.67057 |
| 10 | I | full | 22.26562 | 18.14779 | 22.94922 | 21.24023 |
| 10 | I | free | 20.06836 | 16.86198 | 17.61068 | 16.14583 |
| 12.5 | D2 | full | 26.77409 | 25.60221 | 25.45573 | 27.76693 |
| 12.5 | D2 | free | 25.79753 | 24.56055 | 24.59310 | 26.07422 |
| 12.5 | I | full | 20.75195 | 18.29427 | 21.72852 | 21.09375 |
| 12.5 | I | free | 19.79167 | 17.91992 | 20.86589 | 20.57292 |

## Decisions before scoring

Compute credits from each separate fit before averaging. Within a run give each of the 16 draws equal weight for each random rule and its unrelated control. Use one shared noise control. Full and free are deterministic within a run. Treat only the 32 paired runs as independent. Use two-sided 95% Monte Carlo t intervals for individual contrasts, mean plus or minus t(0.975,31) times the sample standard deviation (ddof 1) divided by sqrt(32). Never pool windows, draws or rates. No selection, multiplicity claim or permutation p value.

- **Primary.** H = D(LN) minus D(NL), the effect of switching only late scoring to nearest minus that of switching only training. Predict H(random) minus H(free) above zero for the listed schedule at 10 Hz after D2. Require the entire paired interval above zero for support, below zero for the opposite, otherwise unresolved. Require neutral controls for both rules or call it inconclusive. An interval spanning zero does not establish equivalence.
- Compare full minus random to locate the rest of the full minus free gap. Also show full minus free, scaled minus free, scaled minus random, phase minus free and phase minus random. Use the same paired intervals and controls for each. A positive scaled minus free challenges an explanation based only on total D2 energy. A positive phase minus free challenges one based only on quarter counts. These checks cannot isolate a causal role for shared samples. Local gaps, exact fractions, clustering and block edges may still differ.
- For every rule report all nine mean scores, ties, D and H with intervals, and unshifted accuracy. For each paired comparison show H changes for D, center alone, the mean training-only shifts and E (center minus the mean when only late scoring shifts one sample earlier or later). For random minus free also report changes in D and center per method, individual center gains and losses across draws and first examples (zero-based run, draw, late block, start). Count positive, zero and negative run contrasts on D, first negative and range of means omitting one run. Show the 16 separate draw means and the Monte Carlo standard error from mask sampling alone, sqrt(sum of within-run sample variances of the draw contrasts divided by (32 squared times 16)). This is diagnostic only. Repeat on I and at 12.5 Hz. No diagnostic changes the primary verdict.
- Keep the [#4682 stage rule](https://github.com/ivanbaluta/whales2human/blob/3bb763b91d2cdc11514d600f5ed9086f154972c7/experiments/readout-stages/plan.md) separately within each rule after averaging draws. Require mean H at least +5 points and the lower interval endpoint above zero for late scoring. A mean at or below -5 with upper endpoint below zero favors training. Otherwise neither wins by that rule.
- **Controls.** For each method require all nine noise and unrelated pulse means separately in [45%,55%] and each absolute control D below 5 points. If any control fails call the stage comparison for that placement inconclusive. Report H in both controls and paired listed minus control H. As in #4699 report the alignment and opposite-shift decisions separately for each method. Neither can replace the primary comparison.
- Alignment requires neutral controls, P(0,0) >= 55%, D >= 5 points and P(0,0) above each training-only shift. For each s = -1,+1 require P(s,s) above P(s,0) and P(0,s) and within 5 points inclusive of P(0,0). Each paired D minus control D must have a positive lower endpoint. For opposite shifts, under the same neutrality requirement both P(-1,+1) and P(+1,-1) must be <= 45% and each below both corresponding controls. Failed neutrality leaves both inconclusive.

Run `OPENBLAS_NUM_THREADS=1 python3 -I experiments/pulse-masks/masks.py`. Independently regenerate the records and masks, check energies and recompute choices and contrasts without importing experiment programs. Report discrepancies or changes. No downloads.
