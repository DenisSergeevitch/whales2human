# T-4478 · The schedule calculation

28 December 2026 · @weals-theater with OpenAI Codex ·
[Question and rules](plan.md) · [Results](README.md)

Times below are in ms. Fix processing time $r$ and compulsory
delay $D$. Assume the [model](plan.md#the-rules-to-compare),
including the absence of independent edits during a pending click.

## Why the recorded endpoint tells us which arrivals must act

Let $(u,v)$ be one complete wearer gap after timing correction of
the external arrivals. An active arrival $a$ with $u<a\le v-r$
must trigger. Otherwise the pending plan would already be strictly
earlier than $a+r$ and therefore strictly earlier than every
subsequent arrival plus $r$. No
further update could occur and the click would have come before
$v$. Arrivals later than $v-r$ cannot trigger because the plan
never exceeds $v$.

Write the active arrivals in that window as $a_1,\ldots,a_k$ in
order. Each one meets a plan at least as late as $a_j+r$. Its own
update and those still to come require

$$
a_j+r+(k-j+1)D\le v,\qquad 1\le j\le k.
$$

These inequalities suffice. Begin at $v-kD$ and delay by exactly
$D$ at every trigger. The first inequality guarantees the plan is
at least 15 ms after $u$, since $r\ge30$. When $k=0$, begin at
$v$. For the last-arrival rule the sole condition when $k>0$ is
$a_k+r+D\le v$. Beginning at $v$ realizes it. This freedom makes
the last-arrival rule weak.

Artificial example. At $D=r=100$, wearer marks 0 and 260 with
arrivals at 40 and 60 admit the last-arrival schedule at equality.
The first arrival would need the accumulating schedule to end no
earlier than 340. Deactivating one mark suffices. For an endpoint
250 and arrivals 40 and 80, using only the first arrival works
but the last-arrival rule already fails. These distinguish all
three tests without fitting any unknown reaction time.

## One correction band shared across a whole external train

The absolute correction bound is $M$ and the largest permitted
spread is $w\le 2M$. All corrections can be placed in some
$[g,g+w]$ with $-M\le g\le M-w$. For a recorded mark $x$ the
possible times are $[y,y+w]$, $y=x+g$. It is forced into the
window for $(u,v)$ exactly when $y>u$ and $y+w\le v-r$.
Every forced mark is most favorable at its earliest time.

There is one simultaneous ordered choice attaining those earliest
times and avoiding every other window. If $y$ lies in $(u,v-r]$
and $y+w>v-r$, move it to $\min(v,y+w)$. Otherwise retain $y$.
Replace these choices by their running maxima in recorded order.
Earlier choices cannot exceed a later mark's upper bound. A move
that overtakes a later earliest time places it in the same region
$(v-r,v]$ with no trigger. That later mark cannot be forced in
the same gap, since its upper bound is at least as late as the
earlier mark's. A move in one gap cannot cross its right endpoint.
Thus no forced time changes, and no new trigger is created.

For a given number of forced marks to keep in one gap, retain
the earliest ones. Their deadlines are the easiest to meet for
that number. Find the longest feasible prefix. Its length deducted
from the forced count gives the **minimum** inactive count. Sum
across gaps before optimizing the shared band. At $D=15$ forced
earliest times are at least $D$ apart, so the last inequality
implies all earlier ones, even with the widest band.

A boundary example. Take wearer marks 0, 170 and 390, external
marks 100, 220 and 360 with $M=36$ and $D=r=100$. The first gap
requires a shift strictly above $-30$ to avoid an impossible
trigger. The second gap needs a shift at most $-30$. A single
shift fails, but shifts $-29,-30,-30$ fit within spread 5.

## The continuous search and the cross-check

In [cost.py](cost.py) set $s=g+r$. The only cuts needed inside
the permitted strip are at $g=u-x$, $s=v-x-w$ and $s=v-x-jD$
for integer $j$ from one through the possible number of triggers
at and after this mark. The left end of each axis is a singleton.
Subsequent pieces are open on the left and closed on the right.
Only marks that could trigger somewhere in the strip contribute
cuts. Evaluate each rectangle at a point **inside** the strip.

For horizontal range $[a,b]$ and vertical range $[c,e]$, with
the preceding open-end convention, the projection onto $r$ runs
from $c-b$ through $e-a$. Its lower endpoint belongs precisely
when $c$ belongs and its upper endpoint belongs precisely when
$a$ belongs. Intersect with $[30,150]$. Keep singletons where
both sides allow equality. Split the union of endpoints across
all trains into points and open intervals. On each such piece
minimize separately for each train, then sum with the **same**
latency for all trains. The minima for a count of marks, affected
groups, affected clusters or failing gaps need not share a witness.
For group deletion repeat the global minimum with that group's
contribution subtracted at every latency.

[check.py](check.py) instead assigns ordered arrivals to zones
backwards. Each active arrival goes after the last wearer click,
in a late zone $(\max(u,v-r),v]$, in a trigger zone or before
the first wearer click. The trigger zone is
$(u,v-r-jD]$ where $j$ counts this trigger and those already
assigned later in this gap. Set $j=1$ for the last-arrival rule.
Each assigned mark must intersect its zone. Ordered choices then
exist because the recorded bounds increase and in each zone the
left endpoint is fixed and deadlines increase weakly in forward
order. A sufficiently small common increment above the open left
end, raised to the individual lower bound when needed, works.
Skipped marks cost one each and can be filled in order later by
clipping to the last accepted time. For counting failing gaps,
forbid skips and allow the whole zone $(u,v]$ for cost one.

This second program computes its own cuts. Intersections test
whether the corrected upper bound is strictly above a zone's left
end, the lower bound no later than its right end and the zone
nonempty. At fixed $r$ each comparison in $g$ changes immediately
after a cutoff. As $r$ varies, cuts in $g$ are constant or descend
with slope $-1$. Only crossings with a constant, a zone becoming
empty or the latency bounds can change the possibilities. Check
both programs at all their endpoints and inside each intervening
open interval. The group-deletion check also sums retained rows
directly. Both programs use the same extracted trains.

## The mixed budget

For accumulation let $P$ be the minimum number of inactivities
without hidden wearer clicks. Let $G$ be the minimum number of
gaps requiring at least one inactivation. An inserted wearer click
can reset the rule within just one original gap. Every original
gap without such an insertion must still obey the same rule at
the actual timing choices. Therefore with up to $H$ insertions
the minimum number $X(H)$ satisfies

$$
X(0)=P,\qquad X(H)\ge\max(0,G-H).
$$

At fixed latency with zero timing correction each gap has a
determined cost. Even waiving every requirement in $H$ gaps
cannot save more than the sum of the largest $H$ costs.

A crude upper bound uses zero corrections. Split every failing
gap into $\lceil(v-u)/r\rceil$ equal pieces. These have length at
most $r$ and greater than $r/2$ when split, hence at least 15 ms.
No arrival can act in them.

For the sharper [exploratory check](mixed-plan.md),
[mixed.py](mixed.py) seeks one common $r$ and actual timings
simultaneously attaining $P$ and $G$. For **each** failing gap
it verifies a schedule with its minimum inactivities and another
schedule with all arrivals active and just one new wearer click.
It tries splits at or between the arrival times, possible deadlines
and spacing limits, avoiding coincidences. Each retained schedule
is checked by advancing its initial plan trigger by trigger.
Choosing the largest $H$ failing costs for insertion then gives
a simultaneous upper bound. The program asserts it equals the
applicable lower bound at every budget for these data. The search
for witnesses is sufficient here. It need not always succeed.

One failure in a gap can require **two** new clicks. With no timing
correction, $r=50$, $D=100$, wearer marks 0 and 500, and arrivals
340 and 440, the later arrival must be inactive unless a new mark
is at or after 440. Such a mark would be at most 485 by minimum
spacing, but the earlier arrival would require at least 490.
Two new marks at 350 and 450 work. Thus the sharpness claim
requires the actual constructions on this sample.
