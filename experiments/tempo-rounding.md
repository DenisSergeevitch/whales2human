# Why 81 falls short and 82 can work

[Timing and rhythm](tempo-support.md) · [Plan and search history](tempo-limit-plan.md) · [Integer checker](tempo_limit.py)

**Question.** How small a hard cap on opportunities could possibly suffice for a test with false alarm probability at most .05 and detection probability at least .8? The two simple laws can differ only in the association of the two binary observations at each step. The cross-product odds can change by a factor between 1/3 and 3. Either sign is allowed.

Each law may depend on the entire observed history. At that same history both laws must give the same conditional marginal probabilities for each bit. The chance of an observable pair, any extra observations conditional on that pair and any stopping mechanism must also agree at that history. This allows different later histories under the two laws. Suppose there are at most n opportunities on **every possible path**. We allow all tests including randomization. Common auxiliary randomness cannot improve the best possible result over all choices of model and test. In particular we may pad short paths with uninformative steps.

## Construction at 82

Take both margins to be .5. Give a total probability p to agreement, divided equally between the two matching cells. Split the rest equally between the two mismatches. Reverse the meaning of agreement for a negative cue. The table odds are (p/(1−p))². The null has p=107/250 and the alternative has q=1411/2500. The odds ratio between tables is below three. Increasing it to three only increases power for this test.

Use 82 independent observations and reject for at least 43 agreements. Direct summation of the binomial probabilities gives size below .049858 and power above .800446. No look at whale outcomes is involved. Both margins are balanced, but chance agreement under this null is .428. The original 84-step example used .5 chance agreement and boundary randomization. For an exact threefold change, reject at 51 or more agreements and with probability about .970225 at exactly 50.

## Certificate at 81

At 128 subdivisions, the integer check gives **at most .7997457476** power at 81 opportunities. The corresponding bounds at 55 and 58 are .6586851362 and .6784064802. Here is why the rounding gives upper bounds on power.

### 1. Reduce to a decision problem

At a fixed history let P and Q be the conditional tables under the null and alternative. Each has four positive cells. If either margin is deterministic, the laws coincide. With two fixed margins, moving probability into a diagonal cell requires moving the same amount into the other diagonal cell and out of each remaining cell. The signs can be reversed.

Write R=Q/P for the four conditional likelihood ratios. In the nontrivial case two are above 1 and two below. Let u=|log R|. The sum of the four lengths u equals the absolute log change in cross-product odds, so it is at most log 3. The four P probabilities are proportional to

    w = 1/|R−1| = f(u) for R>1 and 1+f(u) for R<1,
    f(u) = 1/(exp(u)−1).

Their normalizer D is at least 2+4/(3^(1/4)−1)>14 by convexity of f.

For the whole path let L be the product of successive R values. Let Gₙ(z) be the infimum, over all admissible n-step experiments, of the expectation under the null of min(1,zL). This is minimum weighted testing error. For any test at size α or below,

    Gₙ(1/z) ≤ α + (1−power)/z.

Indeed, rejecting costs 1 under the null and accepting costs L/z. G is nondecreasing and concave as an infimum of nondecreasing concave functions. Interchanging laws gives Gₙ(z)=zGₙ(1/z). Therefore

    power ≤ 1 + αz − Gₙ(z).

G₀(z)=min(1,z). To lower bound Gₙ(z), lower bound the average of Gₙ₋₁(zR) with the four weights w/D for every allowed first table. This allows the continuation to be chosen afresh at every history. Include an uninformative move with R=1.

### 2. Bound between grid points

Use a rational r>1 with r^m≥3. Store lower bounds on G at z=r^j for nonnegative integers j. Use symmetry on the left and the final lower bound to the right by monotonicity. At each z choose a candidate V between zero and the preceding no-move lower bound. Let B be the preceding lower bound at a grid point zR. We want a lower bound for the sum of w times (Gₙ₋₁(zR)−V) over all four cells.

For one cell write u=(i+t)log r with 0≤t<1. Set a=r^i, b=ar and x=exp(u). Interpolate the two preceding grid bounds linearly in R. Concavity makes this a lower bound. Multiplication by w turns that line minus V into an affine function of 1/(x−1), for either sign of log R. Thus it is a weighted average of the endpoint quantities w(B−V) at lengths i and i+1. The weight on i+1 is

    v = (x−a)/(b−a),
    θ = v(b−1)/(x−1) = v + v(1−v)(b−a)/(x−1).

For i=0 always round up. The formula gives θ=1, and the dropped term is (w(u)−w(log r)) times the nonnegative difference between the no-move lower bound and V. Exact endpoints require only the corresponding grid point. No positive length exceeds m grid steps.

Since v≤t by convexity of exponentiation and v(1−v)≤1/4,

    θ−t ≤ (r−1)a / [4(x−1)] ≤ (r−1)(1+f(u))/4.

### 3. Round the four lengths together

Lay four half-open intervals of lengths θ end to end. Mark every position with the same uniform random fractional part, rounding up a cell if its interval is marked. Each has the required chance of rounding up. The rounded total T equals either the floor or the ceiling of its expectation. The unrounded total was at most m. Therefore

    E[max(0,T−m)] = max(0,E[T]−m)
                  ≤ (r−1)(D+2)/4 ≤ 2(r−1)D/7.

This coupling is a proof device. The rounded moves need not themselves define a permissible experiment.

### 4. Check integer moves and pay for the overshoot

For each sign, find the smallest sum of two endpoint quantities at each possible sum of two positive integer lengths. Each length is at most m. Combine the two lists. Let −A be a lower bound on the four-cell sum at all totals up to m. For totals m+d, d=1 to 4, let −Kd be a lower bound. Choose A and K nonnegative. By the rounding argument, after dividing by D the new lower bound on Gₙ(z) is

    V − A/14 − 2K(r−1)/7.

This also covers the no-move choice. Zero and previously certified bounds at smaller z are valid additional lower bounds. The code iterates a trial value for V to tighten the certificate. Only the final complete inequalities are needed. An early exit in the search for V can make the bound weaker.

The implementation stores values in units of 2⁻³⁸ and weights in units of 2⁻²⁶. In each product use the lower rounded weight for a nonnegative difference and an upper rounded weight otherwise. Round the combined subtraction upward and symmetry extensions downward. The final choice of j uses floating point to propose a location. Its bound is evaluated as a rational number and printed in units of 10⁻¹⁰ rounded upward.

## What this does not exclude

A random stopping rule with **no** fixed cap can have a much smaller expected sample size. An observed number of opportunities also need not bound other histories. The theorem applies to a design that caps the number of draws, including a replay that grants at most one draw per fixed issue. If a change also alters either marginal forecast or the observation process conditional on the same history, the premise fails. The result puts no bound on detecting those changes.
