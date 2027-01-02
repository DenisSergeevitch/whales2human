# Keep the opening and closing means together

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**After the first run.** The [original plan](plan.md) gives positive
gain bounds on both main samples and the larger S01 uncertainty set.
For S19A with all 320 linked rows optional it gives −0.008003 to
+0.173664. Neither prescribed one-pass search found a nonpositive
gain. The candidates had gains +0.053951 and +0.055018. This case is
unresolved by that calculation. No new sample or original decision.

The original rectangle lets different training rows drive the opening
and closing means. I will try to tighten just the lower gain bound
in this one case. As before, for a given test row let a = y−ȳ
and v = b(x−x̄) for training slope b. Then

```
|a| − |a−v| = min over s in {−1,+1} of |a| − s(a−v).
```

For each fixed s and b, bound the latter expression from below by
(t−s)a + sv with t from −1 to +1 in steps of 1/8. This linear form
uses the test value of z = (t−s)y + sbx minus the **single** training
mean of z. Subtract the largest possible training mean of z by the
original sorted-prefix rule, requiring at least two rows. Take the
best lower bound over t, then the worst over s and the two training
slope endpoints. Endpoints suffice by concavity in b before relaxing
the means. Use the higher of this and the original lower bound on
each test row, keeping the previous upper bound and aggregation.

If this lower bound exceeds zero, the extended sign is certified
by the new argument. Otherwise report unresolved or any explicit
counterexample. Check on all subsets in the earlier enumeration
and give the original result beside the revised bound.
