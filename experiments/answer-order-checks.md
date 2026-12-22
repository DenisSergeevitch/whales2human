# Which responses could distinguish the two explanations?

[Main report](../theories/current/answer-order.md) · [Plan](answer-order-plan.md) · [Later challenges](answer-order-specificity-plan.md) · [Calibration](answer_order.py) · [Checks](answer_order_specificity.py)

## Count the paths

For each uninterrupted chain, fix B's two end signs, transition counts and any locked signs. Use all qualifying slots regardless of the presence of A. A path has the same probability as any other if B follows a homogeneous two-state Markov chain within that run and all other conditioning information carries no additional weight for the mutable signs. The product of its transition probabilities then has the same exponents on every path. This strong assumption can fail even without A influencing B.

Using exact decimal times, the retagged table has 3,933 rows, including 157 without usable credits on 133b. Restore 838 truncated 061b excerpt names from the other table by exact start. Use complete positive gaps through the declared count, with no positive tail. A partial row still supplies its stored positions and the larger of duration and summed gaps for overlap screening. Require an earlier call to end by the release guard. Exclude both conflicting wearer claims on different same-day tags as in the plan. This flags 37 on each 119 tag, eight on each 090 tag, eight on 091a and eleven on 091b. Use every call within the same REC as a potential source of competing clicks. Invalid B calls break chains. A preceding start means the previous row by time with a unique onset.

A positive B sign is a longer first gap. For a cue scoring agreement, add the B bit when A is positive and subtract it when A is negative. The difference from agreement is an additive constant. Omit fixed positions. Never locate the recorded assignment in the resulting distribution. To count paths keep the last sign, remaining positives, four remaining transition counts and running scores, distinguishing alternating cue ranks from the whole score. For each permissible next bit, decrement its counters and combine equal states by integer addition. Track whether each position can take each value via bit masks. Compare with direct enumeration for chains with at most twelve unpinned positions.

Convolve the chain histograms, taking a product reference law. The likelihood ratio is proportional to M raised to the agreement score, so taking the largest scores until 5% of reference mass gives the most powerful randomized test. Reverse the order for disagreement as a separate exercise. For partial addressing, retain the test while tilting only every other eligible sign by onset within its date, including fixed signs when assigning ranks. That test need not be optimal for a known mask.

* Earlier first and second lag bins go from 108 and 58 candidates to 16 and 57 after requiring A3. Dropping one earlier date leaves 22.40–36.64% power at M = 2. Tilting only alternating cues gives 14.62% or 17.29%. Tilting toward avoidance gives 40.40% with all cues.
* The alternate later panel has 171 slots, 44 chains and 14 opportunities, seven in each lag bin. Doubling avoidance gives 6.67%. Tilting alternating cues toward copying gives 7.50% or 8.33%. Removing 100b leaves 5% in each case. Its two variable signs otherwise let agreement vary, even with no variation in cue direction within a contributing chain.
* Change one rule at a time in the main panel. Allow any B size ≥3 (15 cues, 3,500 paths), drop the transition requirement while retaining endpoints, locks and numbers of positives (13, 400), tighten timing (9, 3) or additionally lock orders missing both alternatives in the earlier timing bin (13, 48). No eligible sign varies. The earlier bin exercise uses the earlier calls themselves and is descriptive there. An ambiguity screen cannot certify timestamps.

## Free even the endpoints

Post hoc. Keep only the total p of B positives in each chain of length n. Let a and b count the positive and negative A cues, respectively. Leave the opportunities as defined. Put B positives at positive A first and negative A last to maximize agreement. Reverse for the minimum. The score width is

    min(a,n−a,p,n−p) + min(b,n−b,p,n−p).

Only three main later chains have both B signs and any opportunities. Their (n, minority B count, opportunities, width) are (9,1,2,1), (5,2,3,2) and (4,1,1,1). Within each, the A cues point one way. The sum of widths is four across 293,388,480,000 paths. With both alternative tags the width is ten, uniform-path doubling power 23.68%. Counting these views together would reuse encounters.

The loose calculation holds eligibility fixed even if a swap would create a new cross-tag credit conflict. As a post hoc check, lock every retained B whose swapped gaps would match a wearer sequence on another tag of that day within the same 2 ms rule. Four rows on 091a and two on 091b can create a dispute before applying the path restrictions. None can change under the planned design. In the loose main panel this leaves 195,592,320,000 of 293,388,480,000 paths with the same width of four and uniform doubling power 12.89% instead of 13.12%. The alternate loose panel is unchanged. The REC comparison of available cue directions is unchanged as well.

For any reference law, weight each path by 2 to the power of its agreement count. If the width is R, the mean weight on rejected outcomes divided by the mean weight on accepted ones cannot exceed 2 to the power R. This includes any randomization. Thus the odds of rejection increase at most that much. Size .05 implies power ≤ 2ᴿ/(19 + 2ᴿ). This is sharp by putting null mass .05 at a maximum and .95 at a minimum. An 80% target requires width at least seven. This statement concerns this tilt. It does not impose a biological effect size.

## Hold a generic reaction fixed too

Let k of the B positives occur at eligible slots and j of these face a positive A. Then agreement equals b−k+2j. At fixed k the range for j is max(0,k−b) through min(k,a). The width is 2 min(a,b,k,a+b−k). Maximizing over the feasible k from max(0,p−(n−a−b)) through min(p,a+b) gives

    2 min(a,b,p,n−p).

This is a best case **before knowing k**. A recording needs both orders of the cue and room for both orders of response. Check by enumerating every composition up to nine slots. The #794 views 091a/100a, 091a/100b, 091b/100a and 091b/100b supply 13, 12, 15 and 14 opportunities. Pooling both totals within REC, even across chain breaks, gives zero width for each. Pooling both by date gives four. Even a single favorable A sign error then raises the width to at most six, which caps doubling power at 64/83. The same limits hold when allowing more sizes or tightening precision. Membership stays fixed within each error calculation. Missing calls, displaced boundaries and several wrong signs are different problems.

As a further check, hold B totals by chain and the generic response count only by day. Accumulate extrema over possible k totals by adding chain contributions at every split of the total. The maximum width is zero on every later view, including the size and timing challenges. Earlier it is 28 compared with 16 if both totals are local and 42 if both are daily. No observed eligible B total or agreement score is needed.

## Reverse influence can give a perfect false lead

Synthetic only. Start B every three seconds. Let A start .6 s before every B except the first. Choose gaps of 80 and 120 ms in either order, then two 100 ms gaps for B. This meets the clearance rules. In each of three independent chains of 20 calls B chooses one adjacent positive pair uniformly among starts 2 through 18. All other B signs are negative. Those 17 options are exactly the paths allowed by the fixed endpoints and transition counts of 16, 1, 1 and 1 for 00, 01, 10 and 11. **A copies the immediately preceding B. B never consults A.**

Each chain has 17 agreements out of 19. Hold A fixed and rearrange B. Agreement becomes 15 + 2X where X counts overlap between the two positive pairs in the eligible slots. At most one option yields X = 2 and at most two other options yield X = 1. Across three chains the probability of at least 51 agreements under that reference is at most 237/4,913, below .05. Enumeration verifies the bound for all 4,913 possible original triples. Every one rejects. The reference itself is wrong in this setting. Significance alone cannot tell which way the influence ran.

## A four-call counterexample

Set B starts at 0, 3, 6 and 9 s. Start an A at 2.4 and 5.4 s. Every B has five clicks. Its first two gaps are 80 and 120 ms in either order, then 100 and 100 ms. Use only the first three clicks on A. The relevant A starts precede B by 600 ms, the third click reaches the recorder 400 ms before B, and neither order collides with anything. Both interior B positions are eligible. Label the two orders 0 and 1.

Draw every B bit independently with equal chances. Each A gives the opposite bit to the B that just preceded it. **There is a B to A rule and no A to B rule.** With four B bits, fixed endpoints and fixed transition counts, the only nonsingleton classes are 0010 or 0100, and their complements. For one class the comparison is

| Realized B | Two A bits produced from earlier B | Realized agreements | Agreements on the other admissible B with A fixed |
| --- | --- | ---: | ---: |
| 0010 | 11 | 1 | 1 |
| 0100 | 10 | 2 | 0 |

Complementing every bit leaves both counts unchanged. Thus every chain is at its conditional maximum. Two of 16 equiprobable chains have a strict maximum. For n independent chains let K be the number with strict maxima. Then K has the binomial distribution with n trials and chance 1/8. The equal-path null assigns probability 2⁻ᴷ to reaching the observed maximum. Its nominal 5% randomized upper-tail test rejects with probability min(1,2ᴷ/20) conditional on K. Averaging this expression gives **79.06% rejection for 40 chains** and 99.22% for 80. The limit is one. Copying the preceding B instead gives the analogous avoidance artifact.

All clocks, B transition counts and available cue positions survive the comparison. The error is holding A unchanged while changing the earlier B that produced it.

## Shared drift alone

Keep the same schedule. Let A's two bits always be 0 and 1. Conditional on the time slots, let B draw its two interior bits independently of A with chances of a 1 equal to 1/3 and 2/3 respectively. Fix both B endpoints to zero. Within the ambiguous class, 0010 has probability four times that of 0100. Their two agreement counts differ by two, so this independent time trend **exactly mimics** the reference tilt of 2 per match. A random shift of the A stream can destroy that trend, making it a poor control.

## A separate sequential model

Even without the chain restrictions, assume common support and a factor in [1/2,2] between the two models' conditional match odds given the same preceding match history, at every opportunity. This does not follow automatically from a joint score tilt under dependence. It permits arbitrary baseline serial dependence and adaptive effects satisfying the history-specific bound. Histories where a match is forced under both models contribute affinity one.

For one bit, writing P odds as t and Q odds as ut gives conditional affinity

    (1 + t√u) / √((1+t)(1+ut)) ≥ 2u^(1/4) / (1+√u).

The minimum occurs at t=1/√u. The worst allowed ratio gives c = 2·2^(1/4)/(1+√2). Summing over the last bit and iterating gives joint affinity at least c^N for N opportunities. By Cauchy–Schwarz on the reject and accept pieces that affinity is at most √(αβ) + √((1−α)(1−β)) for size α and power β. For β≥α and c^N>√α,

    β ≤ (√α c^N + √(1−α) √(1−c^(2N)))².

At size .05 the bounds for 13 and 14 opportunities are .54334 and .56442 rounded up. Even 30 give an upper bound of .79699. At least 31 would be necessary under this model. This bound is conservative and applies to the specified response vector. No effect size or causal interpretation follows.

Here the opportunity list is fixed. Other transitions must have the same laws given the same preceding history. Extra evidence outside the response vector or an effect on eligibility could change the result. For a related design calculation with feedback see [#1478](https://github.com/DenisSergeevitch/whales2human/pull/1478).
