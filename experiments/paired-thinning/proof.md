# How much can selection improve an otherwise useless cue?

[T-4136](../../theories/current/paired-thinning.md) ·
[Plan](screen-plan.md) · [Exact examples](proof.py) · [Output](proof.txt)

## Result

Let Y lie in [0,1], H be the information about B used for prediction,
and X be a cue from A. Suppose that before any selection

    E[Y | H, X] = E[Y | H].

The selection indicator S has P(S=1) = s > 0. No independence of S
is assumed. Among included rows, compare the two population conditional
means with and without X. Their reduction in squared error G satisfies

    G ≤ E[min(s_H, 1−s_H)] / (4s) ≤ min(1/4, (1−s)/(4s)),
    s_H = P(S=1 | H).

The last bound is attained at **every** s. On an interval of length L
multiply the right side by L². These bounds concern the best possible
conditional means for each information set. A badly fitted baseline can
lose much more. No bound on a relative improvement follows without a
lower bound on the baseline error.

## Proof

Within a stratum H=h let r=P(S=1 | h,X), m=E[Y | h],
u=E[Y | h,X,S=1], v=E[Y | h,X,S=0]. Set a missing conditional
mean to any value in [0,1] since its mass is zero. Then

    m = r u + (1−r) v.

For s_h>0 write c=E[Y | h,S=1]. The conditional reduction is
G_h=E[(u−c)² | h,S=1] by expanding both squared errors. It is at most
1/4 since u is bounded in [0,1]. Also

    s_h G_h = E[r(u−c)² | h]
            ≤ E[r(u−m)² | h]
            = E[r(1−r)²(u−v)² | h]
            ≤ E[(1−r)/4 | h] = (1−s_h)/4.

The first inequality uses the optimal constant c among selected cases.
The last uses r(1−r) ≤ 1/4. Strata with s_h=0 contribute zero. Weight
each G_h by the **selected** distribution of H. This is equivalent to
averaging s_H G_H under the original distribution and dividing by s.
Taking either of the two bounds through the expectation gives the last
inequality. In particular selection on X and H alone cannot create a
gain if it is conditionally independent of Y given H and X.

There is a useful sufficient condition involving the entire past. Let
W be B's complete recorded history, D all partner-side inputs and X a
function of D. If E[Y | W,D]=E[Y | W] and S is decided solely by W,D,
then E[Y | W,X,S=1]=E[Y | W] wherever defined. This follows by taking
another conditional expectation. Any additional randomization used to
select must satisfy the same condition, for example by being independent
of everything else. Controlling a summary H of W may lose this protection.
The assumption about the full inputs also need not hold for natural pairs.

## An independent-clock example attaining equality

The following is about the eligibility rule for **one** fixed bin.
Depth is constant. Each list has a separate random clock offset of
−0.02 or +0.02 seconds with equal probability, added to every mark.
All times below are before these offsets.

B has a fair private bit Y. In each of 30 seconds it marks phase 0.25
for Y=0 or 0.75 for Y=1. The time gaps, their spread, depth and slope
are identical for the two choices. At 30.25 seconds B begins an
eight-mark sequence. Its seven gaps are all 1 s for Y=0 or three
0.25 s gaps then four 2.5 s gaps for Y=1. The middle half of the log
gaps has width zero or ln(10). Dividing by ln(10) gives exactly Y.

Independently draw A's mode, setting b = min(s,1−s). Mode determines
the schedule during the same 30 s history.

| Probability | Phase within each second on A | B accepted | Width on A |
|---|---|---|---|
| b | 0.25 | Y=1 | 0 |
| b | alternating 0.69 and 0.81 | Y=0 | ln(14/11) |
| s−b | alternating 0.47 and 0.53 | Either | ln(53/47) |
| 1−s−b | 0.25 and 0.75 every second | Neither | 0 |

Both original histories and B's outcome always pass the count and gap
rules. Flag marks separated by at most 0.15 s across the two histories.
In an excluded pair all 30 of B's marks are flagged. In an included
pair **no mark is flagged at all**. Offsets can change the relative
clock by at most 0.04 s, so none of these decisions depend on them.

The included mass is s. B's raw summaries alone leave the two outcomes
equally likely. The width X of A's original history reveals the answer
in mass b, leaving the rest unchanged. Thus G=b/(4s), as claimed. At
s=1/2 the prediction is perfect with X, despite independent generation.
Knowing the phase of B's first click would already give a perfect
forecast without A. X has become a proxy for this omitted information.

## A design that recovers the original comparison

Draw an A history independently of a B block i, which includes its own
outcome. In the finite product let p(i,x) be the fraction of A histories
at cue level x that pass with B block i. Restrict B to the set I where
all p(i,x) are positive. That restriction alone preserves independence
because it is defined on B blocks. The selected mass for (i,x) is
proportional to

    P(B=i) P(X=x) p(i,x).

Weighting each survivor by 1/p(i,x) restores the original product on I,
hence zero gain for any summary of B. Computing p requires only A and
B histories once the pools have been defined. A missing outcome still
cannot be scored. A missing level at a B block cannot be restored by
weighting. The adjustment need not remove a genuine association in a
nonrandom design.

Weighting by H and X alone leaves the mean Y **inside each H,X cell**
unchanged. For example let H be constant, X and Y independent fair bits.
Select with probability 3/4 if X=Y and 1/4 otherwise. This can be done
from the past when Y is a hidden B phase as above. Every cue has
selection probability 1/2. Multiplying weights by two does nothing.
Selected means given X are 1/4 and 3/4, giving G=1/16. Weighting by
the actual block and cue restores G=0.
