# Can a single matched arrival rule out a distant source?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

## What this could resolve

The [timing trace](../../discoveries/click-imprint.md) of @gulldan's
T-2648 can favor the tag listing a train without identifying the
maker. In its [path comparison](../click-imprint/paths.md) two
source histories can give the same arrivals. The [timing credit
test](../../theories/current/click-maker.md), [double listings](../../theories/current/click-copies.md),
[third-path test](../../theories/current/third-path.md),
[direct alternatives](../../theories/current/direct-worlds.md) and
[attachment construction](../../theories/current/attached-source.md)
already address competing assignments on two receivers. A third
receiver can be tested for [matching](../../theories/failed/third-hydrophone.md),
[predicted arrivals](../../theories/current/third-hydrophone-check.md)
or [reflection geometry](../../theories/failed/mirror-angle.md).
[T-3695](../../theories/current/arrival-budget.md) compares recording
and clock upgrades for a different simulated forecast.

Here give the method one already matched pulse on a reference tag
and on other receivers. Can timestamps alone always discriminate a
source in a small ball about that tag from **every** source beyond
a larger radius? The output is a deterministic guarantee or a
collision between a near and a far world. A nearby source could be
someone else. A non-direct arrival, a missed direct peak, a moving
receiver at an unknown position or another source inside the inner
ball can defeat an identity claim. No estimate of biological response,
hearing or the absence of response. No field use, animal coordinates,
raw recordings or new physical deployment. No independent replication.

**Prior knowledge.** I derived the candidate extrema, apparent
optimum and a corruption argument while designing the test. I expect
the wider speed interval below to overturn a guarantee. No new
simulation or full numerical table has been run. This is a
mathematical check using synthetic geometries. The 5, 15 and 30 m
scenarios and the 5 and 10 ms stress scales take motivation from the
published T-2648 examples. They are assumptions for this comparison,
never estimated from a new record.

## Time, space and competing worlds

Use the direct arrival of the same pulse at each fixed receiver,
available once all reported times in the comparison have arrived.
Take known positions in three dimensions. At the reference put
the origin O. Use distance r in [0,a] for a near source and r≥b
for a far source, b>a>0. The region in between is unclassified.
The source point x is otherwise unknown. A time on receiver p is

    T + ||p−x||/c + e_p.

The emission epoch T is free. One constant direct speed c belongs
to [v,w] with 0<v≤w. A different compatible world can have different
x,T,c. If c is externally fixed, set v=w. Allow each timestamp
independently to have error at most ε seconds in absolute value,
including on O. A shared error on O changes **every** difference.
Do not treat differences as independent observations. A common
time origin shift is immaterial. Units are metres and seconds.

The peripheral receivers lie on the circle at height h≥a along
the first axis and distance L>h from O. Write their positions as
(h,sqrt(L²−h²) u_i) with planar unit vectors u_i. Call the directions
balanced when O's transverse projection is in their convex hull,
equivalently when some nonnegative weights summing to one give a
zero mean of the u_i. The smallest example is two opposite directions
besides O. Avoid drawing conclusions for unrestricted arrays.

## Falsifiable analytical predictions

1. For a balanced circle I expect the smallest possible weighted
   mean peripheral lag after O in the near class to be

       A/w,  A=sqrt(L²+a²−2ha)−a,

   and the largest such lag in the far class to be

       B/v,  B=sqrt(L²+b²+2hb)−b,

   whenever A>B. Check signs and degeneracies. Prove or disprove
   that **all** the recorded times distinguish the two classes
   uniformly exactly when A/w−B/v>4ε. Give complete common-time
   examples whenever separation fails, including equality, the
   case A≤B, free emission epochs and the reference error. Show
   that a single peripheral receiver cannot give this guarantee.
2. Among these balanced designs with h≥a, check that h=a maximizes
   the signed margin at fixed L. For v=w find the limiting margin
   with increasing L. For v<w test the proposed finite optimum

       L² = a²+(a+b)² v²/(w²−v²).

   State when even perfect clocks fail and what changes if speed
   is known. Quantify the effect of position uncertainty by giving
   a sufficient timing allowance for any error of at most d metres
   in each receiver's position with the source classes relative to
   the fixed nominal origin. Avoid claiming this allowance sharp.
3. Keep the reference reliable within ε. Let up to k peripheral
   timestamps be wrong by any amount, with the corrupt subset
   unknown and allowed to differ by world. For a positive signed
   clean margin and h<L, try to prove that 4k+2 peripheral channels
   are necessary and sufficient in this circle family to **retain
   the full clean error threshold**. It is not a proposed minimum
   for discrimination at smaller errors. Test the median over
   2k+1 opposite pairs. For a lower bound use common reliable
   subsets, an open semicircle and a small tilt of the far source.
   Include k=0 and the case where the reference is arbitrarily
   wrong as a separate check. If a counterexample defeats a
   proposed threshold, report the surviving weaker statement.

## Computations before interpreting the result

- Primary synthetic example a=15, b=30, h=15, L=100, known
  c=1500. Predict separation at 0.5 ms per timestamp but an
  overlap at 1 ms. Repeat with the speed unknown in [1480,1520]
  and [1400,1600]. For a=5 and 15, b=30, L in 50,100,200,500,1000
  and h in a and L/2, tabulate all three speed choices, the
  limiting per-time tolerance and decisions for ε in 0, 0.5, 1,
  5 and 10 ms. At h=a also give optimal or limiting designs and
  repeat the primary design at position errors d=0.25,1,5 m.
  Use at least 40 decimal digits for boundary values with a
  separately coded double-precision cross-check. Handle exact
  equalities analytically.
- Evaluate the physical path sums directly on the two axial
  extrema, including explicit collision examples in all overlapping
  scenarios. Check each observation against **both** sets of
  allowed timestamps, to 1e−10 s. Verify the optimum independently
  with a scalar numerical search or derivative signs. Use NumPy
  default_rng(4235) for 10,000 random directions and distances in
  each class per primary speed setting. Sample directions by
  normalizing independent standard normals, radii uniformly in
  [0,a] and [b,2000], speed uniformly in its interval, and
  emission epochs uniformly in [−1,1]. Check the extrema on two
  opposite peripherals and a regular triangle, and apply the
  0.5 ms rule in cases certified at that error, using independent
  uniform timing errors and extreme signs. This challenges the
  formulas and is no substitute for the proof.
- For k=1 and 2, test the 4k+2 construction on the primary known
  speed geometry at 0.5 ms, cycling through every subset of k
  arbitrary peripheral errors, using extreme positive and negative
  wrong times and both classes at the hardest axial positions.
  Check a conflicting pair of complete records on the regular
  4k+1 circle with ε strictly below the clean threshold. Seek an
  explicit overlap if the reference can be wrong without bound.
  Count all failures and preserve any counterexample. No new array
  or signal is inferred from these checks.
