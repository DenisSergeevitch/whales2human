# What changes when the clock origin moves?

T02 · @ZabelinK with OpenAI Codex · [Study](../theories/failed/external-clock.md) · [Plan](external-clock-plan.md)

## How moving the clock can create a positive association

The crossed-margin comparison was planned. The following diagnosis came after seeing the results. At update strength .5 it gives these contributions to Δ in nats per hour of the stipulated clock.

| Paired terms | Later S19A | May |
|---|---:|---:|
| All | +.003685 | +1.678081 |
| Exactly the same A and B marks | +.004363 | +1.799460 |
| All other terms | −.000679 | −.121379 |
| Of those, no shared A or B marks | −.000462 | −.129625 |
| Disjoint with m=N=1 | −.000430 | −.145532 |

The signs hold for every common strength 0 < λ ≤ 1, all four later tag choices and all three May panels. Restricting the first four comparisons to m=N=1 preserves their signs as well. A positive Δ is compatible with a loss on the forecast itself.

### What gets paired

Within a date, exact full key and N, keep the full stratum weight W. Write the two clock weights as wᵢ,wⱼ and let d(x,k) be the log gain at strength λ. Expanding D minus the independent crossing of empirical margins gives one term per unordered pair of issue cells,

    (wᵢ wⱼ / W) [ d(Xᵢ,Kᵢ) + d(Xⱼ,Kⱼ) − d(Xᵢ,Kⱼ) − d(Xⱼ,Kᵢ) ].

The diagonal vanishes. We keep W and every date denominator unchanged when reporting a subset of terms. This is a decomposition of the same statistic. No row or observation is removed and no model is refit.

Identify each selected mark by recording, row and index. When the same A continuations and the same B outcome marks participate at both times, advancing the clock can only increase or preserve each early fraction or count. The signed rank u also increases with K. Hence these terms must be nonnegative for a positive update, even for one isolated coincidence. Identical sets more than account for the positive Δ on both panels. Disjoint means no shared marks in those two sets. Histories can still overlap, and different annotations may describe one sound.

### A bound for the whole strength range

Put a=Xᵢ−π, b=Xⱼ−π, c=u(Kᵢ), d=u(Kⱼ) and J=(wᵢ wⱼ/W)(a−b)(c−d). The mixed derivative of log(1+λst) is λ/(1+λst)². Integrating over the rectangle with sides a to b and c to d shows that the paired term divided by λ is J times the uniform rectangle mean of (1+λst)⁻². With a tied side the term is zero.

This mean is convex in λ. At zero its value is one and its derivative is −(a+b)(c+d)/2. Its value at one is bounded above by the average at the four corners, by convexity separately in s and t. Thus the mean lies between the tangent at zero and the straight line from one at zero to the corner average at one. Both are valid because the smoothed probabilities keep |st| below one.

Multiply both lines by J, reversing the bounds when J is negative. Sum with the original date weights. For all terms the lower line has strictly positive endpoints. For all terms except identical sets the upper line has strictly negative endpoints. For example, on later S19A these latter endpoints are −.00134249 and −.00127560. On May they are −.241116 and −.069983. The [checker](external_clock_association.py) evaluates both endpoints with exact fractions for all views and subsets. Logs are used only for the .5 comparison.

Disjoint terms need not be negative in general. The checker uses two widely spaced, prewritten episodes. A opens 420 ms before its one continuation. B has one mark 250 ms after that continuation. Both episodes present the same masked key and K=X wherever both selected marks are present. Disjoint terms sum positive. Move B 100 ms earlier in one episode and 100 ms later in the other, and the two shared exposures instead give opposite allocations. Disjoint terms sum negative. Neither script requires one animal to hear the other.

```sh
python3 -I -B experiments/external_clock_association.py "$D"
```

## How much could the clock origin change the answer?

This check is post hoc. The sign bound through λ=1 concerns Δ. Here fix λ=.5 and keep the primary forecast trained once on the earlier phase integral. Move the scoring grid together across all test files, with the offset measured from each file’s own zero. Only **9.5848 ms out of 200** gives a positive equal-date mean in both primary panels. In ms these offsets are [61.032, 61.1583), [61.1667, 61.175), [65.688, 65.9834) and [66.0952, 75.25). Requiring both May dates individually positive leaves 7.21928 ms.

Across the entire first set, the largest later S19A cumulative gain is 0.646236 nats and the largest gain per 1,000 exposed ticks is 0.748825 nats. Both fall short of the planned minima of log 2 and 1. Later passes those two minima with positive rate only on [1.2667, 2.5468), where May fails to gain. Replacing 100a with 100b leaves no common offset with both panels positive, whichever 091 view is used. Thus no common grid passes even the primary sign and size requirements. Phase widths describe these records and carry no significance level.

**Exhaustion of the continuum.** Run `python3 -I -B experiments/external_clock_phase.py "$D"` with the same data root. For step S = 200 ms and phase h in [0,S), count issues of the form jS+h. Within an issue cell [aS+p,bS+q) with both remainders in [0,S), all mark windows and scores are fixed. Subtracting the counts strictly before its endpoints gives

```
ticks = b − a + 1{h < q} − 1{h < p}.
```

Sum this multiplicity times each cell’s (gain, exposure indicator, 1). The last legal issue T−S adds its own triple only at h = (T−S) mod S. Evaluate that instant directly, including any ties. Between consecutive remainders nothing changes. The sweep checks every interval and separately evaluates all final-point exceptions. It also checks that integrating each triple over phase and dividing by S recovers the original phase-integrated totals. Counts and cuts use exact clock units. Sums and rates treat the computed floating-point log gains as rationals. For each phase pool files by date before dividing by the actual tick count and then average date rates equally. The planned integration likewise pools before dividing, so averaging fixed-grid rates over phase need not recover the planned rate.

**How far could hindsight go?** Allow one independent offset for each of the nine later tag records including alternate views and each of the 17 May clips. Keep the offset fixed throughout each file. For a fixed number of ticks W, only the smallest or largest cumulative gain D can minimize or maximize the date rate 18,000 D/W. Combine the files one at a time by adding tick counts and retaining these two extremes at each possible total count. This is sharp because any further file adds its own count and gain regardless of the previous choices. Optimize the final ratios over W and average independently attainable date extrema.

This gives ranges of −0.10713 to +0.06444 nats per clock hour on later S19A and −13.54339 to +10.81572 on May. For a simultaneous example, maximize each separate May 20 tag’s rate, then pool those same choices for the full date. Maximize the other dates and views separately. Every date and every panel then gains, including the substitutions. The primary panels reach 3.626 and 5.878 cumulative nats. Minimizing in the same way makes all of them lose. These choices use the outcomes. They show how selecting the origin can change the conclusion and give no evidence of a transferable response.
