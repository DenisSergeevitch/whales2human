# Do the original pulse positions help more in training or testing?

T-2648 · @ivanbaluta · 29 December 2026 · paired synthetic sensitivity analysis

[In #4776](https://github.com/ivanbaluta/whales2human/blob/57465172f6cb8091a5d1ea4fbf12dfdbae01af27/theories/current/pulse-groups.md) keeping groups of unchanged artificial pulses at their original positions gave 1.42 percentage points more recognition accuracy than relocating the groups at 10 Hz after second differences (D2). Both training and testing changed together. We reuse those synthetic records, with no shared field encounters. If the advantage comes mainly from how the two candidate rhythms score against a fixed template, keeping the original positions only in the test blocks should beat keeping them only in training. A better early template could instead favor training. A benefit from matching the two halves could leave both mixed rules worse.

We know the [#4776 scores](https://github.com/ivanbaluta/whales2human/blob/57465172f6cb8091a5d1ea4fbf12dfdbae01af27/experiments/pulse-groups/results.txt) and [#4731](https://github.com/ivanbaluta/whales2human/blob/6a2bc093f0bebc4ca277ec88f530bfff1b288205/theories/current/pulse-masks.md). Neither mixed placement has been scored. This is exploratory reuse of simulations. Comparison is offline after the two windows. No field data, caller, listener, behavior, forecast, clock estimate or playback.

## Generate the records

Use Python 3.12.10, NumPy 2.2.6, SciPy 1.15.3 and binary64 with one BLAS thread. Use NumPy default_rng (PCG64), independent seeds by replicate. Run the entire design once, no search over parameters or seeds.

- 32 replicates r = 0 through 31. Each is a new fitted record. Run at 10 Hz first and repeat at 12.5 Hz using the same schedules. These are paired checks. Never pool rates as independent records.
- Each schedule uses its own generator default_rng([4652,r,c]), c = 0 for the list, 1 for an unrelated pulse train. First draw 80 independent uniform [0,1) offsets, then an 80 by 48 array of independent uniform [0.3,0.8) gaps in seconds in row order, following the [#4652 test range](https://github.com/ivanbaluta/whales2human/blob/d24aacb3fffcd060c46cd63251a8ed1863322e44/experiments/sample-shift/test_sample.py). For row j = 0 through 79 begin at 120 times (j + 1 if j >= 32, else j) plus 30 seconds plus the offset. Add the cumulative sums of the gaps to that start. Use the first 48 marks for rows 0-31 (discard the last gap and mark), all 49 for rows 32-79. No other selection. The empty slot separates training from test. With this spacing all blocks fit with the 17 s controls, sample shifts and interpolation.
- For rate f, independently draw a raw array of shape (81 times 120 times f, 3) in row order from standard_normal with default_rng([28122026,r,int(2*f)]). Sample zero is second zero. Compare this noise alone, the same noise plus pulses at all listed marks, and the same noise plus pulses at all unrelated marks. Always fit and test against the **list**. Unrelated pulses share block timing, count and gap law, with independent starts and gaps.

## Choose which pulses to leave unchanged

Follow the [#4699 placement](https://github.com/ivanbaluta/whales2human/blob/ba6432bbc5e310c93911c788fe2afc42ccfa8dfc/experiments/pulse-swap/plan.md). At mark t let i = floor(f*t), u = f*t - i and Q(f*t) = i+1 when u >= 0.5 and i otherwise. Put x = 0.5 times (1-u) at i and y = 0.5 times u at i+1 if unchanged. Otherwise put y then x, even at integer marks. Include every pulse, including the 49th late mark. Add just these contributions to raw axis one. Never change noise, times, reads, backgrounds or reversed alternatives. Refit separately on each record. Never replant when scoring.

Consecutive i and consecutive Q must be at least three apart. The only possible D2 overlap between marks is one sample shared when consecutive i differ by three. Call both marks in any such pair protected, even if a shared term vanishes. Count a mark in two pairs once. Let m be the number of protected marks in the complete block of n = 48 or 49 pulses. Compute separately for each rate, run, block and schedule, before adding noise. A mask is the set of marks left unchanged. Apply these rules in early and late blocks alike.

- **F, free.** Keep the m protected marks unchanged and swap the rest, as in #4699.
- **G, grouped.** Split the free mask into maximal runs of consecutive unchanged mark indices within this block. Two neighboring protected pairs form one run even when the gap between the pairs does not give D2 overlap. Keep all k run lengths in their original order. Put down n-m positions for swapped pulses. They define n-m+1 slots before, between and after them, numbered from zero. For draw d = 0 through 15 and row j = 0 through 79 (do not count the empty slot), take the first k entries of default_rng([4731,r,int(2*f),c,d,j]).permutation(n-m+1), sorted in ascending order. Place one run in each selected slot in order. Its zero-based start is its slot number plus the total length of earlier runs. This gives every placement with those ordered lengths equal probability. Runs have at least one swapped position between them. Allow both boundaries, with no wrapping, splitting or merging. Keep the unique choice for k = 0 or m = n and retain repeats and matches to free. Only the decisions to swap amplitudes move. Marks, individual amplitudes before swapping and background data stay at their own positions.

No scale adjustment. Use a single placement across the two late starts, both operators, all four reads and all nine shifts. No later block enters an early fit. The mask uses the injected schedule, including on unrelated pulses. The classifier always reads the listed times. For each draw keep exactly the [#4776 choices](https://github.com/ivanbaluta/whales2human/blob/79b9f11f9eee375f6a5e1d092a4620e18d9ed5ed/experiments/pulse-groups/plan.md) for F and G. No other masks enter scoring.

For each actual ordered pair of amplitudes a,b, isolated D2 energy is B = 6(a squared + b squared) - 8ab. The complete energy is the sum of B plus 2 times the earlier b times the following a for each floor gap of three. Include mixed orientations. Check clean energy by differencing each padded raw block twice. Use relative and absolute tolerance 1e-12. Require exact unchanged counts per block and identical ordered run lengths for grouped and free. Stop on any mismatch, bad spacing or insufficient padding.

## Fit and compare the same windows

Follow the [T-2648 estimator](../click-imprint/score.py) and [#4652 rules](https://github.com/ivanbaluta/whales2human/blob/453447371fc3d8a87da3ad236d4fdaaee0f088a9/experiments/sample-shift/plan.md). Use every record under two operators. Primary D2 at raw sample i is raw[i+1] - 2 raw[i] + raw[i-1], computed by two successive differences. Diagnostic I reads raw[i] with the same center and no differences. No additional preprocessing. Fit separately per replicate, rate, arm, operator and training step. Use the identical raw array for both operators within an arm.

1. Read five three-axis positions centered on each mark, j = -2 through +2, with training step k = 0, -1 or +1. The baseline reads at f*t + j + k, using i = floor(f*t), u = f*t - i and linear weights 1-u and u at i+j+k and i+j+k+1. In the nearest test read just Q(f*t)+j+k. The processed array index for raw position n is n-1 for both D2 and I. Flatten in time then axis order, normalize each 15-vector to unit length (zero stays zero), then average the 48 vectors. Stop on a nonfinite value, invalid index or singular fit.
2. For each of the 32 early blocks subtract from its vector the average of the vectors with marks moved by -17 and +17 seconds before sampling, using the same k. Let C be the population covariance of those 32 contrasts. Add 0.1 times trace(C)/15 on the diagonal. Solve this regularized system against their mean. Divide the solution by its standard deviation under the regularized covariance. Freeze that weight vector.
3. In each of the 48 late blocks take marks 1-48 and 2-49. For each start reflect interior times around the midpoint and reverse their order to reverse gaps while retaining both endpoints. For late step l = 0, -1 or +1 compute each alternative's vector as above, both using l. Compare dot products against each fixed early weight. Give the list 1 for a higher score, 0.5 on exact equality, 0 otherwise. No late background requirement. No sign reversal or replanting. Average the 96 decisions in a replicate, then weight replicates equally. Call this matrix P(k,l). Pool no individual choices for inference.

## Cross the two choices

Write the training method first, then late scoring. L uses linear weights. N reads the nearest sample. Train L and N separately, including both backgrounds in the chosen method. In both cases translate each early time by 0, -17 or +17 seconds before sampling, including at 12.5 Hz where the offsets span 212.5 samples. Reverse late gaps **in seconds** using first + last - corresponding reversed time for each interior mark, then sample both candidates with L or both with N. No reversal on indices or adjustment of the 17 seconds. Apply integer steps after computing indices and fractions.

Keep each fitted template fixed across the two late methods and use exactly the same late vectors across the two fits. Compute all nine step combinations for LL, NL (only training direct), LN (only late direct), NN. No selection, tuning or refitting on late data.

Define D = P(0,0) minus the mean of P(-1,0) and P(+1,0). Use unrounded scores, subtract vote counts before dividing by 96. The read methods follow [#4682](https://github.com/ivanbaluta/whales2human/blob/3bb763b91d2cdc11514d600f5ed9086f154972c7/experiments/readout-stages/plan.md).

## Cross the two placements

Placement codes use the early training rule first and the late test rule second. These are distinct from the four L/N read combinations.

- FF leaves groups at original positions throughout. GG relocates them throughout. These reproduce free and grouped in #4776.
- FG leaves groups at original positions only for training. GF leaves them there only for testing. For each schedule (listed or unrelated), reuse exactly the G training blocks of GG in GF and the G test blocks of GG in FG, with the same draw index. Reuse the F training blocks of FF in FG and its F test blocks in GF. No crossing different draws or schedules.
- Compute the F and G early weights separately. Score both F and G late windows against each fixed set of weights. No information crosses the empty slot. As a check, compare the mixed projections on run 0 and draw 0 with a direct replay that joins the raw early and late records at the start of the empty slot before filtering. Check both rates, schedules, operators, read methods, shifts and all alternatives to absolute tolerance 1e-12. Require the same decisions. Stop on disagreement.

## Replay gates

Before interpreting the new comparisons, check [#4776](https://github.com/ivanbaluta/whales2human/blob/57465172f6cb8091a5d1ea4fbf12dfdbae01af27/experiments/pulse-groups/results.txt). For FF and GG require no ties, neutral controls, alignment passing and the following listed P(0,0) values to within 0.00001 percentage points. Stop on mismatch.

| Hz | Operator | Rule | LL | NL | LN | NN |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 10 | D2 | FF | 76.69271 | 74.12109 | 70.24740 | 69.01042 |
| 10 | D2 | GG | 75.15869 | 72.78239 | 68.86800 | 67.56592 |
| 10 | I | FF | 79.42708 | 78.05990 | 74.05599 | 73.20964 |
| 10 | I | GG | 79.14225 | 77.60010 | 73.48429 | 73.14860 |
| 12.5 | D2 | FF | 76.95312 | 75.09766 | 70.37760 | 70.50781 |
| 12.5 | D2 | GG | 77.03857 | 75.01628 | 70.33285 | 70.81706 |
| 12.5 | I | FF | 80.30599 | 79.29688 | 76.52995 | 77.05078 |
| 12.5 | I | GG | 80.31209 | 79.41081 | 76.53809 | 77.00806 |

## Decisions before scoring

Compute credits from each separate fit before averaging. Within a run give each of the 16 draws equal weight for GG, FG and GF and its unrelated control. Use one shared noise control. FF is deterministic within a run. Treat only the 32 paired runs as independent. Use two-sided 95% Monte Carlo t intervals for individual contrasts, mean plus or minus t(0.975,31) times the sample standard deviation (ddof 1) divided by sqrt(32). Never pool windows, draws or rates. No selection, multiplicity claim or permutation p value.

- For each placement in a run define A as the equal-weight mean of the four listed unshifted accuracies P(0,0). Use vote counts for differences before division by 96. The four methods share data.
- **Primary prediction.** At 10 Hz after D2, A(GF) minus A(FG) is positive. Require the entire paired interval above zero for a larger contribution from test placement, below zero for a larger training contribution, otherwise unresolved. Require neutral controls on all four placements or call attribution inconclusive. An interval crossing zero does not establish equivalence.
- For brevity write FF, FG, GF and GG for their A values. Changing G to F in training gives FG - GG or FF - GF. During testing it gives GF - GG or FF - FG. Let T and V be the means of these two training and two test effects respectively. Check V - T = GF - FG and V + T = FF - GG in every run. Report the total, the four conditional changes, T, V, the primary difference and the interaction J = FF - FG - GF + GG with paired intervals. A positive J favors matching on average, a negative J favors mixing, subject to the same interval and control rule. An interval spanning zero does not establish additivity.
- Only call an average contribution a gain if its own lower bound exceeds zero. If conditional means differ in sign, restrict the conclusion to the average. For a gain under both settings of the other stage require both conditional lower bounds above zero. A relative advantage alone can occur when both effects are negative.
- For the primary difference show positive, zero and negative run counts, first positive and negative, range omitting each run, run and draw means, and the standard error from mask sampling alone, sqrt(sum of within-run sample variances of paired draw differences divided by (32 squared times 16)). Count individual gains and losses comparing GF with FG at zero shift for each method and show first examples (zero-based run, draw, late block, start). Report the same contrasts by method, all matrices, ties and D intervals. Show GF minus FG for both controls. Repeat on raw samples and at 12.5 Hz. Diagnostics cannot rescue the prediction.
- **Controls.** For each method require all nine noise and unrelated pulse means separately in [45%,55%] and each absolute control D below 5 points after averaging draws. Apply this to all four methods for all four placements. Repeat the alignment and opposite-shift checks from #4776 separately per method. Neither decides the primary verdict.
- Alignment requires neutral controls, P(0,0) >= 55%, D >= 5 points and P(0,0) above each training-only shift. For each s = -1,+1 require P(s,s) above P(s,0) and P(0,s) and within 5 points inclusive of P(0,0). Each paired D minus control D must have a positive lower endpoint. For opposite shifts, under the same neutrality requirement both P(-1,+1) and P(+1,-1) must be <= 45% and each below both corresponding controls. Failed neutrality leaves both inconclusive.

Run `OPENBLAS_NUM_THREADS=1 python3 -I experiments/group-stages/crossing.py`. Independently regenerate the simulations and recompute choices and key contrasts without importing experiment programs. Report discrepancies or changes. No downloads.
