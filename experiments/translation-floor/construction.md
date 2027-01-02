# How to verify a positive example

Time is in physical seconds and distance in metres. The checked four inputs and link selection are described in [README](README.md). [trajectories.py](trajectories.py) takes explicit rounded controls. No fitted track is used in the proof of impossibility.

## Receiver motion

Let h be the saved step in ms divided by 1000. Number intervals by the floor of physical time divided by h. Start at the smallest such index in the pressure data, through the largest, inclusive. Use the first four controls for the first interval, moving one control forward per interval. Controls are signed integer micrometres or nanometres as named. A six-coordinate control contains x,y,z of A then B. In the initial four-coordinate version expand each $(x,y,p,q)$ to $(-x,-y,p,x,y,q)$. For interval fraction u the cardinal cubic weights divided by six use numerators

$$(1-u)^3,\quad 4-6u^2+3u^3,\quad 1+3u+3u^2-3u^3,\quad u^3.$$

Check positive depths and upper separation using the convex hull of controls. Check the first and second successive control differences divided by h and its square against the velocity and acceleration limits. The differentiated splines are convex mixtures of those vectors. Check each pressure measurement individually, preserving the binary values of the original floating samples as exact rationals. A constant horizontal displacement inherits the speed, acceleration and depth bounds.

A lower separation cannot be checked just at knots. Convert each relative cubic to its four Bernstein vectors. Form the seven Bernstein coefficients of squared distance minus 16. In coefficient k average the dot products of controls i and j for $i+j=k$ with weights $\binom{3}{i}\binom{3}{j}/\binom{6}{k}$. Nonnegative coefficients suffice. Where necessary recursively subdivide at the midpoint up to 16 times. Failure to prove positivity rejects that proposal. This scalar test is independent of the earlier vector projection code.

## Arrival verification

The B clock is affine in local time. Any constant-offset sensitivity moves every B pressure and sound observation in physical time. At each credited pair, for each receiver, take both endpoints of the allowed window strictly inside ±0.5 ms in local time. We numerically propose an emission between the latest lower and earliest upper emission estimates using seven iterations of the range equation and a 1 ps grid. The decisive test is exact. For that fixed emission e and position S, $c(t-e)-|R(t)-S|$ must be strictly negative at the early endpoint and strictly positive at the late one. Since receiver speed is less than c, there is exactly one arrival inside. For a reflected path use a receiver mirrored across the horizontal water surface. All square roots used in comparisons are enclosed outward to one picometre by integer square root.

For free pairs reduce absolute time difference as much as possible by shifting the two local marks by equal opposite amounts within their budgets. Let $a,b$ be the resulting arrivals and $D=|B(b)-A(a)|$. Check $D>c|b-a|$. Place the source on the segment from A to B at distance $(D-c(b-a))/2$ from A. This gives both direct ranges and a unique time for the proposed emission. Sort all emission enclosures and check strict gaps. The free emitters have no continuity requirement. A solution in this class cannot be used to count the animals.

## Search history

The [initial narrowing](first.md) used the earlier four-column symmetric horizontal representation. Freeing the horizontal control points of A and B independently and using tighter interior window endpoints produced 3.204591 m. Finer units permitted smaller pads around speed and acceleration limits. With 50 ms knots and controls rounded to nanometres the search reached 3.202523 m. Subdivision to 25 ms and four more passes gave **3.202075 m**. The final strict checks use ±499.9999 µs in local time. A search near an active limit can move a result by much more than the final rounding increment.

For each pass use linear interpolation of controls in the uniform cubic basis. Constrain velocity and acceleration control norms and the receiver separation upper bound with second-order cones. For the separation floor and free pair ranges project onto the direction from the previous iterate. For each credited pair solve the A travel time for its two opposite window corners, linearize changes to the emission from the previous solution, and check the B range against that time. A convex upper bound uses a norm constraint and a lower bound uses the previous unit direction. Minimize the offset with weak squared-distance regularization, or keep it fixed in a sensitivity. Float arithmetic, sampling, solver status and guessed directions select candidates only. We ran Clarabel 0.11.1. All saved examples are independently checkable without a solver. Search paths are not claimed unique or optimal.
