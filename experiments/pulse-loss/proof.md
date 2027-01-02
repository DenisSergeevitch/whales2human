# The exact loss bound for one train

28 December 2026 · T-4516 · @weals-theater with OpenAI Codex
· [Results and replay](README.md)

## Statement

Take two nonempty, strictly increasing lists x and y of recorded
arrival times. Their clock origins are free. Their time units are
the same. A source and two receivers have arbitrary continuous
motions with speed at most v<c, where c is the constant propagation
speed. Emit point pulses at distinct times. Each reaches each
receiver by its direct path. A receiver may miss any pulse and
otherwise marks it exactly once within ±σ seconds of true arrival.
No minimum pulse spacing, range bound or relation to another
train. Marks carry no pulse identity beyond these observations.

Let

$$
a=\left(\frac{c-v}{c+v}\right)^2,\qquad
\kappa=\frac{1-a}{1+a}=\frac{2cv}{c^2+v^2}.
$$

For a proposed common mark use listed times x,y, lag d=y−x
and midpoint t=(x+y)/2. Among strictly order-preserving partial
matchings take the largest size K satisfying, between **every**
earlier and later matched pair,

$$
|\Delta d|\le 2\kappa\,\Delta t+4\sigma. \tag{1}
$$

**Then K is the maximum number of common detections in a physical
history.** The minimum number of absent counterparts for lists of
lengths n,m is n+m−2K. If up to b marks may instead be false,
that minimum becomes max(0,n+m−2K−b), with σ fixed. These are
counts on two lists, without an upper bound on pulses absent
from both.

### Why strict order matters

For an emission at e and receiver at time t, the distance from
the emission position to the receiver minus c(t−e) strictly
decreases in t and eventually becomes negative. Thus arrival is
unique. Later emissions arrive strictly later, since moving the
source between emissions can shorten the path by at most v
times the intervening time. Independent clock errors can reorder
the **recorded** marks. Sort the true arrivals on each side and
assign them in order to the sorted measurements. This preserves
the error bound. Indeed swapping two inverted assignments within
equally wide ordered windows puts both in their own windows.
No information beyond the two lists fixes such assignments.
The common pulse count is unchanged.

## Necessity and the timing allowance

For two matched pulses with elapsed emission time u and elapsed
true arrival time X on one receiver,

$$
c|X-u|\le v(X+u).
$$

The path length change cannot exceed the combined movement of the
two ends. Apply this also on the other receiver with elapsed time Y.
Both X and Y lie between (c−v)u/(c+v) and its reciprocal-factor
upper bound. Consequently a X≤Y and a Y≤X. On either clock an
elapsed time can be wrong by up to 2σ. Thus

$$
a\,\Delta x-\Delta y\le 2(1+a)\sigma,\qquad
a\,\Delta y-\Delta x\le 2(1+a)\sigma.
$$

Rearranging yields (1). The factor 4 multiplies an error in seconds
per **individual arrival**. Both κ and a are dimensionless.

## Sufficiency in three steps

### 1. Correct both clocks without reversing a gap

For a nonempty matching satisfying (1), set

$$
D_i=\max_j\{d_j-2\sigma-2\kappa|t_i-t_j|\}.
$$

This is a 2κ-Lipschitz function of the midpoint. The term j=i
gives the lower bound d_i−2σ and (1) gives the upper bound d_i+2σ.
Take true paired arrivals t_i−D_i/2 and t_i+D_i/2. Both move by
at most σ from their listed times. **Each gap is at least
(1−κ) times the positive midpoint gap**, even at equality in (1)
and even when the listed gaps are shorter than 2σ. Thus both
sequences increase strictly. Their elapsed times X,Y satisfy
a X≤Y and a Y≤X.

For the remaining marks on each side interpolate the signed
correction linearly between adjacent matched times on that
recorder's **listed** axis. Extend it constantly beyond them.
The new arrivals increase strictly because the corrected endpoint
times do, and all errors stay in bounds.

### 2. Construct one source and two receivers on a line

Write A=c−v and B=c+v. For consecutive matched emissions with
true elapsed arrivals X,Y choose

$$
p=\max(AX,A^2Y/B),\qquad q=\max(AY,A^2X/B).
$$

Then AX≤p≤BX and AY≤q≤BY by the two ratio inequalities.
Also Ap≤Bq and Aq≤Bp by construction. Set the elapsed
emission time and signed displacement of the source to

$$
\Delta e=(p+q)/(2c),\qquad \Delta S=(p-q)/2.
$$

These satisfy Δe>0 and |ΔS|≤vΔe. At each matched pair, write
x',y' for its corrected arrival times and prescribe the receiver
positions at those times as

$$
U(x')=S(e)-c(x'-e),\qquad V(y')=S(e)+c(y'-e).
$$

Choose the first emission sufficiently early that every U is
strictly left and every V strictly right of **all** source
positions. This is where unlimited range and free origins enter.
Between consecutive pairs ΔU=p−cX and ΔV=cY−q. Hence the two
receiver speeds are bounded by v. Interpolate all three paths
linearly on their own time axes and keep positions constant
outside. The prescribed direct arrivals are exact.

### 3. Supply unmatched pulses

The maps sending time t to ct+U(t), ct−V(t), ct+S(t) and
ct−S(t) are strictly increasing onto the line, since each path
is slower than sound and has constant tails. For a left arrival
x', solve ce+S(e)=cx'+U(x'). For a right arrival y', solve
ce−S(e)=cy'−V(y'). These equations give a unique emission for
each unmatched arrival and a unique arrival on the other side.
The strict separation in step 2 guarantees positive travel times.

In a **maximum** matching, an extra coincidence of emission times
on the two lists is impossible. It would extend the matching,
and necessity would give (1) for the extension. Emit at the
union of the inferred times and leave every unpaired counterpart
unrecorded. This attains n+m−2K. A smaller matching can similarly
be included in a history, potentially with additional coincidences.

With false marks, the common true detections among the remaining
rows still form a compatible matching in the original lists.
Their number cannot exceed K. The stated lower bound follows by
counting. Attain it by declaring up to b unmatched marks in the
maximum construction false and omitting their emissions. Keep
the same trajectories. Additional fully missed emissions can
be inserted at arbitrary other times.

## Ties and computation

**Do not silently extend the test to repeated timestamps.**
For σ>0 take lists (0,0,D) and (0,0,E) with D>0 and
E=(D+2σ)/a+2σ. All three rank pairs pass (1). A true
three-pulse history would have to attain both the longest
possible elapsed time D+2σ on the first receiver and the
shortest E−2σ on the second from **each** of the first two
pulses to the last. Thus the first two arrivals coincide on
both receivers, impossible for distinct emissions. Dropping
one copy on both sides instead gives a strict, attainable pair
at exactly the boundary. [check.py](check.py) includes that
strict case and shorter and longer gaps.

[fit.py](fit.py) computes the largest matching by keeping
reachable corrected lag intervals for paths ending at each
index pair. A new pair with both indices larger expands a
previous interval on both ends by 2κ times the midpoint gap,
then intersects it with the new d±2σ. This is exact by the
one-dimensional bounded-change rule. Consecutive bounds imply
the full Lipschitz inequalities. At the same endpoint we discard
an interval contained in another of at least the same path
length. Every continuation remains possible. Lag and midpoint
quantities use integer units after clearing denominators.

[check.py](check.py) instead forms a graph of candidate pairs.
Two vertices are compatible when their indices increase together
and a times the larger listed elapsed time minus 2aσ does not
exceed the smaller elapsed time plus 2σ. A clique is precisely
a compatible matching. Search recursively, bounding the size by
remaining candidates and remaining rows and columns. Agreement
is checked on every link and setting. [paths.py](paths.py)
takes the computed maximum and checks rational path lengths,
velocity bounds, strict orders, every supplied arrival and each
missing counterpart. Input parsing is shared.

## Boundary and scale checks (post hoc)

[edges.py](edges.py) enumerates contiguous fragments paired in
order, so only the beginnings and endings can be missing. It
tests (1) on each candidate fragment. If the largest common
fragment is shorter than K, all histories attaining **minimum**
loss omit an internal pulse on at least one side.

For equal list lengths a lossless fit must use ranks. Its least
per-arrival error is the positive part of the largest
(|Δd|−2κΔt)/4. If the second clock may have a scale s>0, replace
Δy by sΔy in the two inequalities in the necessity proof, with σ
in reference seconds. Intersect the following intervals for
every two ranks, also intersecting with the allowed scales.

$$
\frac{a\,\Delta x-2(1+a)\sigma}{\Delta y}
\le s \le
\frac{\Delta x+2(1+a)\sigma}{a\,\Delta y}.
$$

A common positive scale suffices by the same constructions.
An arbitrary increasing time warp is different. For strictly
increasing equal lists it can always map one set of ranks
exactly to the other. With no constraint on propagation-speed
variation, the fixed-c proof also ceases to apply.
