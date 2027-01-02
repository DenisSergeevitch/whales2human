# Do both neighbor contributions persist with equal weights across marks?

T-2648 · @ivanbaluta · 29 December 2026 · paired synthetic sensitivity analysis

[In #4931](https://github.com/ivanbaluta/whales2human/blob/b183974e289a89e9875575edc3e42e0dcb52b799/theories/current/pulse-scale.md) earlier and later neighbors raised the contrast by 0.14679 and 0.12287 units per mark at 10 Hz after second differences when each mark used its own noise length. We share no field encounters, reuse the 32 simulated records 160-191 for replay, and predict that both contributions remain positive on records 192-223 if all marks receive the same weight while retaining the mean. The rival is that an advantage requires larger weights on particular marks. Measure the signed local minus equal difference without assuming its direction.

This is an offline comparison after the entire window. No forecast, caller, recipient, behavior, horizon or recording. It can determine how much of a synthetic score contrast depends on the association of weights with marks. It cannot pass a biological progress check. The [#4931 plan](https://github.com/ivanbaluta/whales2human/blob/9d160b36cdb5109769994d5de7faccdacc55da80/experiments/pulse-scale/plan.md) supplies the rules below for ordinary choices and local weighting. Freeze this plan before scoring any new weighting scheme or fresh records.

## Generate the records

Use Python 3.12.10, NumPy 2.2.6, SciPy 1.15.3 and binary64 with one BLAS thread. Use NumPy default_rng (PCG64), independent seeds by replicate. Run the entire design once, no search over parameters or seeds.

- Use r = 160 through 191 only for replay and exploratory analysis. Use r = 192 through 223 for the primary test. Replace r in **every** seed below, including both schedules, noise and group placements. Each record has its own fits. Run at 10 Hz and repeat at 12.5 Hz on the same schedules. Never pool batches or rates.
- Each schedule uses its own generator default_rng([4652,r,c]), c = 0 for the list, 1 for an unrelated pulse train. First draw 80 independent uniform [0,1) offsets, then an 80 by 48 array of independent uniform [0.3,0.8) gaps in seconds in row order, following the [#4652 test range](https://github.com/ivanbaluta/whales2human/blob/d24aacb3fffcd060c46cd63251a8ed1863322e44/experiments/sample-shift/test_sample.py). For row j = 0 through 79 begin at 120 times (j + 1 if j >= 32, else j) plus 30 seconds plus the offset. Add the cumulative sums of the gaps to that start. Use the first 48 marks for rows 0-31 (discard the last gap and mark), all 49 for rows 32-79. No other selection. The empty slot separates training from test. With this spacing all blocks fit with the 17 s controls, sample shifts and interpolation.
- For rate f, independently draw a raw array of shape (81 times 120 times f, 3) in row order from standard_normal with default_rng([28122026,r,int(2*f)]). Sample zero is second zero. Compare this noise alone, the same noise plus pulses at all listed marks, and the same noise plus pulses at all unrelated marks. Always fit and test against the **list**. Unrelated pulses share block timing, count and gap law, with independent starts and gaps.

## Choose which pulses to leave unchanged

Follow the [#4699 placement](https://github.com/ivanbaluta/whales2human/blob/ba6432bbc5e310c93911c788fe2afc42ccfa8dfc/experiments/pulse-swap/plan.md). At mark t let i = floor(f*t), u = f*t - i and Q(f*t) = i+1 when u >= 0.5 and i otherwise. Put x = 0.5 times (1-u) at i and y = 0.5 times u at i+1 if unchanged. Otherwise put y then x, even at integer marks. Include every pulse, including the 49th late mark. Add just these contributions to raw axis one. Never change noise, times, reads, backgrounds or reversed alternatives. Refit separately on each record. Never replant for the ordinary choices. The separate partial reads below are diagnostics.

Consecutive i and consecutive Q must be at least three apart. The only possible D2 overlap between marks is one sample shared when consecutive i differ by three. Call both marks in any such pair protected, even if a shared term vanishes. Count a mark in two pairs once. Let m be the number of protected marks in the complete block of n = 48 or 49 pulses. Compute separately for each rate, run, block and schedule, before adding noise. A mask is the set of marks left unchanged. Apply these rules in early and late blocks alike.

- **F, free.** Keep the m protected marks unchanged and swap the rest, as in #4699.
- **G, grouped.** Split the free mask into maximal runs of consecutive unchanged mark indices within this block. Two neighboring protected pairs form one run even when the gap between the pairs does not give D2 overlap. Keep all k run lengths in their original order. Put down n-m positions for swapped pulses. They define n-m+1 slots before, between and after them, numbered from zero. For draw d = 0 through 15 and row j = 0 through 79 (do not count the empty slot), take the first k entries of default_rng([4731,r,int(2*f),c,d,j]).permutation(n-m+1), sorted in ascending order. Place one run in each selected slot in order. Its zero-based start is its slot number plus the total length of earlier runs. This gives every placement with those ordered lengths equal probability. Runs have at least one swapped position between them. Allow both boundaries, with no wrapping, splitting or merging. Keep the unique choice for k = 0 or m = n and retain repeats and matches to free. Only the decisions to swap amplitudes move. Marks, individual amplitudes before swapping and background data stay at their own positions.

Do not change the planted amplitudes. Use a single placement across the two late starts, both operators, all four reads and all nine shifts. No later block enters an early fit. The mask uses the injected schedule, including on unrelated pulses. The classifier always reads the listed times. For each draw keep exactly the [#4776 choices](https://github.com/ivanbaluta/whales2human/blob/79b9f11f9eee375f6a5e1d092a4620e18d9ed5ed/experiments/pulse-groups/plan.md) for F and G. No other masks enter the ordinary choices.

For each actual ordered pair of amplitudes a,b, isolated D2 energy is B = 6(a squared + b squared) - 8ab. The complete energy is the sum of B plus 2 times the earlier b times the following a for each floor gap of three. Include mixed orientations. Check clean energy by differencing each padded raw block twice. Use relative and absolute tolerance 1e-12. Require exact unchanged counts per block and identical ordered run lengths for grouped and free. Stop on any mismatch, bad spacing or insufficient padding.

## Fit and compare the same windows with ordinary normalization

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
- Compute the F and G early weights separately. Score both F and G late windows against each fixed set of weights. No information crosses the empty slot.

## Recover the listed score one mark at a time

Use unshifted reads for this decomposition. For each fixed early template w, late block and draw, evaluate the listed mark i as the dot product of w and its unit 15-vector before the average over marks. Define z_i as that term on late F minus that term on late G. Compare FF with FG and GF with GG, always at the same draw. Use all four read methods. Keep the 49 marks in each block until after labeling.

- Label O covers the union of both ends of all floor gaps of three samples on the complete late **listed** schedule before cutting windows. Count a mark in two pairs once, even at a window boundary where its neighbor falls outside. Label B covers every remaining mark. Use the same labels for raw samples, unrelated signals and noise at this rate. Only the pulse placement on the unrelated signal follows its own schedule.
- For each 48-mark window compute O = sum of z_i at O marks divided by **48**, and B similarly. Include empty groups as zero. Check both reconstructed listed levels against the ordinary window projections and O+B against their paired difference in every window, method, early placement, draw, stream and operator. Use absolute and relative tolerances 1e-12. Preserve the actual choices including the reversed alternatives. No thresholding individual terms or partitioning accuracy.
- Average each contribution over 96 windows, 16 draws, four methods and two early placements with equal weights within each record. Compute the fraction of mark occurrences per group and mean change **per mark** (sum of z_i divided by group occurrences over the whole record, including repeats, computed before averaging records). A missing denominator gives no per-mark estimate for that comparison. Never divide by the total score change.

## Restore each side separately

Keep the same complete early fit, late placement, draw, raw noise, time and labels for all four versions of each **listed** read. For mark j of the full 49-mark block use the following pulses at their original positions with their actual F or G orientations. The focal pulse stays in each version.

- S, isolated, contains j alone.
- P contains j and all earlier marks, indices at most j.
- N contains j and all later marks, indices at least j. This state label is distinct from N for nearest sampling.
- C contains all marks and is the ordinary full signal.

Always read at the listed time. On the unrelated schedule use the same ordinal j in the corresponding unrelated block to define the focal pulse and split. Its own pulse may miss the read. Include all contributing indices on each side, even if outside the current 48 or farther than one index from j. Do not shift, reflect or renumber the pulses. Noise alone is identical across states.

For the read at time t use the eight raw samples from i-3 through i+4 where i = floor(f*t). If the focal planted pulse begins at raw index p, the clean signal at indices below p belongs to earlier pulses and above p+1 to later pulses, since pulse starts differ by at least three. Keep each component that falls inside the span even if its partner falls outside. Add the selected signal once to the noise. Only then take D2 or I to obtain six centers, interpolate between the first and last five or select the nearest set and normalize each 15-vector before the dot product. Check the full normalized reads against the ordinary full pipeline at every mark, and S against constructing only the focal pulse.

Before unit normalization require C + S = P + N for every 15-vector under each operator and late read. After normalization, absence of one side in the raw span must make its restoration ineffectual in either order. The first mark has no earlier pulse, the last has no later pulse. Check floating point identities with absolute and relative tolerance 1e-12. Stop on failure or nonfinite data. Only the complete signals give actual choices and accuracy.

## Compare both orders

For each state measure the same late F minus G change z as above. Write S, P, N and C also for the resulting **O minus B mean changes per mark** in one record. Sum over all occurrences of each group in both 48-mark windows before dividing by its count, with equal weights for all 16 draws, four methods and two early placements. End marks occur once and the other 47 twice. A missing group in a record makes the comparison inconclusive. Keep empty windows.

- Earlier pulses contribute P-S if restored first and C-N if restored second. Let E be their average. Later pulses contribute N-S if first and C-P if second. Let L be their average.
- Compare E-L = P-N and check E+L = C-S = H. The interaction J = C-P-N+S is the second minus first change for either side. Check these identities at individual marks before averaging. Also check that J vanishes when either side is absent. Any interaction in a projected read may reflect the nonlinear normalization itself.
- Count unique marks, occurrences, empty windows, ties and listed spans touching earlier only, later only, both or neither. Count both potential samples of each pulse for this support check, including zero components.

## Reproduce the local noise scale

At each unshifted listed mark define R as the linear map from raw samples to the flattened 15-vector after D2 or I and linear or nearest sampling, before unit normalization. Let b be the original three-axis noise. For each operator, late method and mark compute d = ||R(b)||_2 once. Stop on zero or nonfinite d. Use no clipping, offset, centering or selection. Report the minimum d and maximum 1/d per operator and batch. Use the same d across S, P, N and C, F and G, both fits, placements, draws and injected schedules at this listed time. The eight-sample span and filtering order are unchanged.

- Ordinary reads use R(b+x) / ||R(b+x)||_2 as above, with x the retained clean signal and a zero vector left zero. On the fixed scale of #4931 (called local below), use R(b+x) / d for **all four** states, including C. No renormalization. Keep the very same ordinary training procedure on complete signals, including backgrounds. Only the ordinary pipeline supplies choices against reversed gaps, accuracy and nine-shift checks. Fixed reads are paired diagnostics for the listed score.
- With a fixed early weight w, the fixed F minus G term equals w dotted with R(x_F - x_G) / d. Use this cancellation directly. Check it against separately adding noise, filtering and dividing each placement by d. Check ordinary reads and fits against the original calculation. Use absolute and relative tolerances 1e-12 for numerical identities.
- Before any averaging require E+L = H and E-L = P-N on both scales, with zero J wherever either side is absent. On the fixed scale J must vanish at **every** term since R is linear and d is common. Stop if the maximum absolute fixed J exceeds 1e-12. Report its maximum magnitude, never infer a direction from roundoff. Check fixed E and L directly using only the earlier or later clean difference, excluding the focal pulse. For a pulse with fraction u the F minus G sample pair is (a,-a) with a = (0.5-u) times the difference in the two unchanged indicators. These checks do not decide whether either contribution is positive.

## Replace local weights while preserving their mean

Compute separately per record, rate, operator and late method. Use all 4,608 listed occurrences from the two windows per late block. Let a_i = 1/d_i be the local weight. Let A be the arithmetic mean of a over those occurrences. Each of the two ends of a block counts once and every interior mark twice. The single effective denominator is 1/A. Do not average lengths. Check the mean by both concatenating the two windows and using multiplicities. Report A and the two group means by late method. Use the same weights across all four pulse subsets, both placements, both early fits, all draws and both streams. Even the unrelated injection uses the listed times and O/B labels.

At each mark call the unscaled projection difference x = w dotted with R(x_F - x_G). Compare these three multipliers on x, applied before averaging. A common positive multiplier applies to all four states at a mark.

- Local uses a_i as in #4931.
- Equal uses A for the entire record at that rate, operator and late method.
- Group uses A_g, the occurrence mean of a over marks in the listed group g (O or B) within the same record and setting. This uses the labels only to explain the contrast. It cannot supply an accuracy estimate.

Equivalently multiply each local term by d_i and the desired multiplier. The independent computation will use separate noisy reads under the new multiplier. Verify E+L = H and E-L = P-N and require maximum absolute J below 1e-12 for local and equal terms before averaging. Stop on nonfinite inputs, invalid weights or a failed identity. If either group is absent from a record, mark the comparison inconclusive. Keep records with some empty windows.

For each of E, L and H take x to be the corresponding contribution without the late multiplier. Within each O and B group let M_g be its occurrence mean. Then the contribution to **local minus equal** is the sum of

1. local minus group = mean of (a_i - A_g) times (x_i - M_g) over that group (population covariance with occurrence denominator),
2. group minus equal = (A_g - A) times M_g.

Compute each part for O minus B, subtracting before averaging over the four methods. Check both identities separately by group, stream and method, allowing averaging over draws and early fits first because their weights are identical. Report the two parts directly, without dividing by the total effect. Repeat the main contrasts once per unique mark with both A and A_g recomputed on the 2,352 unique marks per record. These are diagnostics of the same simulations.

## Decisions before scoring

1. Reproduce [#4931](https://github.com/ivanbaluta/whales2human/blob/b183974e289a89e9875575edc3e42e0dcb52b799/experiments/pulse-scale/results.txt) on 160-191. In order 10 Hz D2, 10 Hz I, 12.5 Hz D2 and 12.5 Hz I, require local E = 0.1467871, 0.0095109, -0.0249055, 0.0022733 and L = 0.1228727, 0.0020158, -0.0343254, 0.0005414. Require H = 0.2696598, 0.0115267, -0.0592309, 0.0028147 and ordinary accuracy changes of 1.0869344, 0.0826518, -0.1721700, -0.0951131 percentage points. For accuracy take late F minus G at zero shifts, averaged over both fixed early placements, all four methods and all draws. Stop if outside 1e-7 for terms or 1e-6 for percentage points.
2. **Primary prediction** on 192-223 at 10 Hz D2. Require positive lower bounds for E, L and H under both local and equal weights, on listed records and after subtracting the paired unrelated comparison. If the local baseline passes, a negative upper bound for an equal-weight side both before and after control contradicts persistence. Otherwise an unmet condition leaves it unresolved. The nine ordinary noise and unrelated choice means must each lie in [45%,55%] with absolute D below 5 percentage points for each placement and method. Failed controls or missing group denominators make the comparison inconclusive.
3. **Primary sensitivity estimate** is H local minus equal. Report E, L and H for all three schemes, their local minus equal differences and both parts of each difference for listed, unrelated and listed minus unrelated data. Claim a direction only if the listed and control-adjusted intervals both exclude zero in that direction. Use individual paired two-sided 95% Monte Carlo t intervals within a batch, mean plus or minus t(0.975,31) times sample standard deviation (ddof 1) divided by sqrt(32). No simultaneous coverage claims or counting marks as trials. An unresolved interval cannot establish equality. The split describes an association and cannot attribute it to noise alone.
4. Give listed E, L and H by method for local and equal and show their O and B means. Report local, equal and local minus equal estimates by record, sign counts and range of means omitting each record once. Show counterexamples, ordinary accuracy changes and any protocol changes. Repeat separately on raw samples and at 12.5 Hz as diagnostics. No substitution for the primary test.
5. Regenerate both batches independently without importing the experiment programs. Compare the weights, local and equal state terms, contrasts and ordinary choices. No downloads. Run `OPENBLAS_NUM_THREADS=1 python3 -I experiments/pulse-weights/weights.py`.
