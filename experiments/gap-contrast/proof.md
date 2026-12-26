# Why this contrast removes unequal gap variances

Take a cell of calls with the same number of gaps. Let $z$ be one row of log gaps after subtracting the column means. Remove that row's own mean to give $x_i=z_i-\bar z$. With $m\ge4$ gaps, put

$$
W=\sum_i x_i^2,\qquad B=x_1^2+x_m^2,\qquad
L=\sum_{i=1}^{m-1}x_i x_{i+1},\qquad
Q=L+\frac{W-B}{m-2}.
$$

The [#2955](../../theories/current/cross-ocean-coda-adjacent-gap-corr.md) score for a row with nonzero energy splits exactly as

$$
\frac{L}{W}+\frac1m =
\frac{B/W-2/m}{m-2}+\frac{Q}{W}.
$$

If only the first gap fluctuates, take $z=(1,0,\ldots,0)$ or its negative. The original score is $(m-2)/(m(m-1))$, or **1/6 for four gaps**, while $Q=0$. The endpoint term above is an algebraic contribution, not an estimate of noise. The original exchangeable permutation identity still holds. Position-specific variation can break exchangeability.

## The signed comparison

Let $u_i$ be 1 at interior positions and 0 at the ends. Substituting $x_i=z_i-\bar z$ and collecting terms gives

$$
Q=\sum_{i=1}^{m-1}z_i z_{i+1} -
\frac{(\sum_i z_i)(\sum_i u_i z_i)-\sum_i u_i z_i^2}{m-2}
=\sum_{i<j}\left[\mathbf{1}_{j=i+1}-\frac{u_i+u_j}{m-2}\right]z_i z_j.
$$

There are **no squares**. For any position, its coefficients with all others sum to zero. Indeed the number of neighbours is $1+u_i$, equalling $((m-1)u_i + m-2-u_i)/(m-2)$. Any common shift of all log gaps cancels. Neighbour coefficients are nonnegative and sum to $(m-1)-2(m-2)/(m-2)=m-3$. Other coefficients are nonpositive with the opposite sum. Dividing the row sum of Q by $(n-1)(m-3)$ thus compares two weighted averages of **sample covariances**. For four gaps the entire quadratic is $(z_1-z_4)(z_2-z_3)/2$. The middle pair's direct coefficient is zero in that case. A positive contrast need not imply positive covariance at every neighbour, or even positive covariance in the neighbour average if the other average is more negative.

[The primary implementation](audit.py) checks every coordinate vector and every sum of two different coordinate vectors for m = 4 through 30. The former fix all diagonal entries, the latter the mixed terms. These checks also verify the signs and the one-end example. The [independent calculation](check.py) uses the covariance form. Dividing each row by its **own** W before averaging would lose this expectation argument.

## What the null allows

Suppose within a fixed cell a log-gap row is a position template plus an arbitrary common shift plus zero-mean deviations. Assume the deviations are uncorrelated between calls. Then the expected sample covariance of deviations is the average of their within-row covariances, even with unequal variances. Common shifts cancel algebraically, even if related to deviations. Under uncorrelated gap errors the contrast has zero expectation. With nonpositive neighbour covariances and zero non-neighbour covariances its expectation cannot be positive.

In particular, take a fixed sequence of positive gaps, jitter its click times independently, and allow an arbitrary common scale on the resulting call. Assume jitters are independent across calls, have the same distribution for each given click position across calls and preserve strict time order without filtering. Two neighbouring log gaps share one jitter. Given that jitter their other errors are independent. Their conditional means increase and decrease respectively in the shared jitter, so their covariance is nonpositive. This follows by multiplying their oppositely signed differences between two independent draws and taking half the expectation. Non-neighbours use separate jitters. The code also checks the quadratic for a unit perturbation of a single endpoint and opposite unit perturbations of the log gaps flanking one interior click. The analytical sign follows for opposite changes of any magnitude.

A fixed error in seconds on calls at different speeds need not give a constant mean log error by position. Conditioning on a form selected from the same gaps can couple errors. Missed clicks, shared picking conventions, overlapping calls, persistent caller differences and mixtures of templates remain possible.

**After scoring**, compare two alternating profiles of log deviations. A linear profile $(-3,-1,1,3)$ and a two-block profile $(-\sqrt3,-\sqrt3,\sqrt3,\sqrt3)$ both give Q = 6. Mix each with its negative in equal proportion. Multiplying the profiles by any small constant multiplies both contrasts by its square. Thus the same positive score can come from smooth drift or two fixed levels. It does not identify a timing mechanism.
