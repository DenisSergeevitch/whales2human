# Could a missing coda rescue the 250 ms rule?

[T-3475](../../theories/failed/when-done.md) · [Plan](plan.md) · [Replay](README.md) · [Numbers under `missing`](expected.json)

**No assignment of the five recovered candidates rescued that rule on 23 May.** There is one tag that day, duplicate checks operate within a date, risk sets stay within a tag and the fitted models use older data only. Therefore even perfect repair on 20 May cannot make the 250 ms rule pass on both days. This argument does not bound all possible annotation errors.

## Change the denominator as well as the input

We replayed [@yesetsissenov's #1647](../../theories/current/missing-codas.md) via the [candidate recovery from #2015](../early-arrival/pool.py). On the 19 sheets with credited roles the audio search found 54 candidates. The second AI judge accepted 32 (29 yes, 3 probable). Neither the search nor the judgements establish that the calls are real. [#2015](../../theories/failed/early-arrival.md) checked 16 candidates on a **different**, 17-clip set of ticks, excluding sw140b 27 and sw143a 8. Here the question concerns [#3388's ranking](https://github.com/DenisSergeevitch/whales2human/pull/3388) on all 19 clips. Only five candidates are on 23 May, including one in sw143a 8.

Keep the old marks. Each new train can be absent, credited to other voices A or to the wearer B. A change to B can create a start, end an earlier wait and begin a new one. Changes to A can alter the history and cluster boundary. For each choice we rebuild the waits and their competitors before comparing models. Every model gets the **same** repair. The number of returns ranges from 105 to 108.

| Which repairs on 23 May | Choices | Passed, 250 ms | Passed, estimated from rank and age |
|---|---:|---:|---:|
| Three roles per candidate at the recorded times | 243 | 0 | 242 |
| Absent or A or B at −20, 0 or +20 ms per added row | 16,807 | 0 | 16,714 |

For 250 ms a pass requires improvement over its own baseline and its shifted control. For the new model we also require better full log scores than both full alternatives. The counts describe possible assignments. They carry no likelihood or sampling weights.

## What can happen between grid points?

For the hard rule, over all assignments with each added row translated independently anywhere in ±20 ms, the log gain against its own baseline is enclosed in **[−0.007897, −0.001528]** nats per return. Supplying the annotated end gives **[+0.005795, +0.011349]**. The upper bound for 250 ms without 2 March 2015 is −0.004439. These are outer bounds rounded outwards, not claimed attainable extrema. The shift is common to all clicks of each candidate. It is a stress assumption, not an estimate of the timestamp error.

For the new rule, all 93 grid failures credit the candidate in sw143a 8 to B while another B row is still running. Requiring no new B overlaps leaves **7,840 successes in 7,840 cases**. That looks decisive. It is not.

After seeing this result we varied the offsets in the least favourable non-overlapping assignment in steps of 1 ms. In sw143a 2, assign the first two search candidates in onset order to B and A, leave the third out, omit the one in clip 8, and add the one in clip 9 as A. Among 41³ combinations, 41 failed against the shifted control. The other three comparisons never failed on that sweep.

| Offsets for the three added rows, ms | Gain over the shifted model, nats per return |
|---|---:|
| −20, 0, 0 | +0.000009759 |
| **−20, −6, −20** | **−0.000003086** |
| −20, −6, omit the clip 9 candidate | +0.000152005 |

[Direct check](witness.py) from the original interval builder gives 106 returns in the counterexample. The clip 9 candidate was rejected by both AI judgements. Its median local signal-to-background level was 40.61 dB below the weakest marked wearer row in that clip. It is assigned to A here, so low level alone cannot reject it. The candidate credited to B in clip 2 was 5.05 dB above that clip's corresponding minimum.

**Conditional check after the sweep.** Keep exactly the second judge's four accepted rows. Allow every A/B assignment, including overlaps. For the 16 assignments and continuous ±20 ms offsets, the numerical lower bounds in nats are +0.0009239 against the baseline, +0.0012259 against the shifted control, +0.0072239 against 250 ms and +0.0000656 against the full age-only model. Changing which candidates are present voids this certificate. It does not cover 20 May, missing calls outside the recovered list or changes to existing labels.

## Calculation

The [grid](audit.py) sums competitor weights from each clip at each possible elapsed duration **before** taking a log. It never averages separately normalized clip scores. A [direct recalculation](check.py) uses the pinned ranking code on all 243 nominal assignments and selected endpoints. [Independent code](independent.py) rebuilds the prefix features, refits the ranking and checks bounds at the nominal times.

For the continuous check, first verify that ordering, cluster and 60 s censoring decisions are stable throughout a box. Bound visibility and the age of each click relative to the origin and to the return time. Include ties. The same shift cancels when an endpoint occurs on both sides of a comparison. A competitor whose membership can change may contribute the pair (0,0). The event itself must remain.

Let a possible pair of weights for competitor $j$ be $(a_j,b_j)$, one weight per model. For independent choices from finite sets $S_j$ with positive denominator sum,

$$
\max\frac{\sum_j a_j}{\sum_j b_j}\le t
\quad\Longleftrightarrow\quad
\sum_j\max_{(a,b)\in S_j}(a-tb)\le 0 .
$$

The [hard-rule calculation](envelope.py) keeps both weights together and relaxes consistency across competitors and across returns. This can only widen a valid enclosure. It pads logits and log ratios by $10^{-15}$, uses 60-digit Decimal arithmetic and integer weight bounds scaled by $10^{18}$.

For [the estimated probabilities](probability_box.py), between visible clicks the surviving continuation count cannot increase and the fitted end probability cannot decrease. At a new click consider the new rank separately. Subtract shared coefficients before bounding logit differences. Bound the exponential of the difference and vary the competitor's weight between its endpoints. Use a $10^{-10}$ logit and log-ratio pad with scale $10^{16}$. When an initial lower bound crossed zero, split the uncertain range into four equal closed parts, first on the first clip 2 candidate, then again there if needed. The two refined assignments took 4 and 16 leaves.

[Grid and boundary tests](validate.py) check zero-width boxes, membership ties, interior points and 500 synthetic ratio problems by enumeration. [Coverage checks](verify_box.py) verify the subdivisions, all 1,296 accepted-only grid cases and direct recalculations within leaves. These are numerical bounds on fixed fitted scores. The [Lean result](Endpoint.lean) is solely about squared error for row endings.
