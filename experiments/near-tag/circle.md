# Exact separation on a balanced circle

The [first plan](plan.md) asks about a single direct pulse with
known matching across channels. The reference receiver is at O.
All m peripheral receivers have the same distance L from O and
the same projection h on the first axis, with 0<a≤h<L. In
coordinates they are (h,ρu_i), where ρ=√(L²−h²) and u_i are
planar unit vectors. Assume nonnegative weights summing to one
such that the weighted mean of the u_i is zero. For example,
take two opposite directions. A single peripheral channel will
be considered separately.

The source is either at distance r≤a from O or at distance r≥b,
with b>a. There is no decision requirement in the intervening
shell. One constant direct speed belongs to [v,w] in each possible
world. Emission time is unknown. Every timestamp can be wrong by
at most ε. Assume known positions and allow every error sign.

## The threshold

Define lengths A and B and a signed time gap S by

    A = √(L²+a²−2ha) − a
    B = √(L²+b²+2hb) − b
    S = A/w − B/v.

**The two classes have disjoint possible observations exactly
when S>4ε.** This statement concerns the whole set of timestamps,
even though a single weighted mean suffices for the decision.

For the near class put the source at (s,y) with s²+||y||²=r².
At fixed s the weighted mean of distances to the peripheral
receivers is a convex function of y with zero gradient at y=0.
Its minimum is √((h−s)²+ρ²). Since s≤r≤a≤h, the mean distance
minus r is at least √((h−r)²+ρ²)−r. This decreases with r, giving
A at r=a. The axial source (a,0) attains it on every channel.

For the far class the mean distance is at most the root mean
square distance, √(L²+r²−2hs). Since s≥−r, subtracting r gives at
most √((h+r)²+ρ²)−r. Its derivative is negative. The maximum B
is attained on every channel by (−b,0), and B>0.

When A>B, the weighted mean lag of peripheral arrivals after O
therefore has near minimum N=A/w and far maximum F=B/v.
The error in that mean is at most 2ε. One ε comes from O and
affects all differences together. For S>4ε, a threshold halfway
between N and F gives disjoint answers, with larger lags favoring
the near class. This does not classify the intervening shell.

Conversely the following are complete pairs of explanations.
In each, choose the emission epoch so the stated reference arrival
is correct before its measurement error.

- If A≤B, take speed v in both worlds and a common reference
  arrival. The far axial source has lag B/v. A near source on
  the positive axis at distance (L²−B²)/(2(h+B)) has the same
  lag on every channel. This distance is in [0,a] because the
  axial distance difference decreases from L to A.
- If A>B but A/w≤B/v, use the two extrema at speeds w and
  wB/A respectively. Both speeds are allowed and the lag vectors
  coincide even with zero error.
- If 0<S≤4ε, give the near world a true reference arrival −S/4
  and the far world +S/4. Use the two axial positions at w and v.
  At O report zero. At every peripheral receiver report (N+F)/2.
  Each individual timestamp error is S/4 in absolute value.
  In particular equality gives overlap.

With one peripheral receiver, compare a source at O and one
arbitrarily far away on the ray opposite that receiver. The
distance difference is L in both worlds. Adjust the emission
epoch and even an exact common speed cannot distinguish them.

## A longer baseline has a cost if speed is uncertain

Within the stated family S decreases with h at fixed L, making
h=a optimal. Write y=√(L²−a²) and C=a+b. Then

    S = (y−a)/w − (√(y²+C²)−b)/v.

For known speed v=w this increases towards (b−a)/v as L grows,
without attaining the limit at finite L. If v<w, its derivative
with respect to y is 1/w−y/(v√(y²+C²)), strictly decreasing
through zero. Thus

    L_opt² = a²+C²v²/(w²−v²)
    S_max  = b/v−a/w−C√(w²−v²)/(vw).

If S_max≤0, no design **in this family** can always distinguish
the two classes, even with exact time. This bound permits different
speeds in two compatible worlds because the true common speed
has not been observed. It does not apply when the same known
speed is imposed independently. The [line layout](line.md) breaks
the equal-distance symmetry.

If each position, including O, is uncertain by at most d metres,
with both classes defined relative to the nominal O, each travel
time changes by at most d/v by the triangle inequality. Replacing
ε by ε+d/v is sufficient. This treatment need not be sharp.

## One wrong channel and beyond

Assume S>0. Suppose O is reliable within ε and up to k peripheral
timestamps may be entirely wrong. To retain **every** tolerance
ε<S/4 in this circle family, the minimum number of peripheral
receivers is **4k+2**.

**Sufficiency.** Place 2k+1 opposite pairs. Each intact pair has
the preceding two-receiver guarantee. At least k+1 pairs are
intact. Take the median of their observed pair-mean lags, including
the possibly wrong pairs in the median. Compare it with (N+F)/2.
The common error on O still counts only once per pair. Above
or at the clean boundary the exact axial collision already applies.

**Necessity for that full tolerance.** If m≤2k, split the
peripheral receivers into two sets of at most k each. Match O
by the free emission time. On one set report the near times,
on the other the far times. Each world needs at most k bad channels.

If 2k<m≤4k+1, an open semicircle contains at least ceil(m/2)
directions. Cut the circle by a line avoiding its finitely many
directions and keep the larger side. This contains at least
m−2k directions. Choose that many to be reliable in both worlds.
There is a planar unit vector s with sᵀu_i>0 on the chosen set.
Leave the near source at (a,0). Tilt the far source from (−b,0)
to (−b cos θ,−b sin θ s). Its squared distance to receiver i is

    L²+b²+2hb cos θ+2ρb sin θ sᵀu_i.

At zero the derivative is positive on the whole chosen set.
For small enough positive θ the new true lag gaps S_i between
near and far are all strictly between 0 and S there. Choose
ε=max_i S_i/4 on that set. Give O true arrival −ε for near and
+ε for far. The two predicted times at each shared receiver
differ by S_i−2ε in [−2ε,2ε]. Report their midpoint and zero at
O. Split the other 2k receivers as before. Both worlds can
explain the complete record at this strictly smaller error.

This lower bound is about keeping the **clean threshold**, not
about the minimum needed at a particular smaller ε. A reference
that can itself be arbitrarily wrong destroys the guarantee.
Every peripheral receiver gets an identical ideal lag on either
axial extreme. Choose epochs to align the peripheral times and
let the unreliable reference absorb the whole difference.
