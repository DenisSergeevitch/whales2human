# Two turns, the same ideal tag readings

[Plan](plan.md) · [Numerical check](motion.py) · [Scope and field test](README.md)

This proof concerns a rigid point sensor in a uniform gravitational
and magnetic field, with no gyro. It does not require a clock error,
a loose attachment, a defective compass or sensor noise.

## Which information is missing?

Let $R$ take body coordinates into world coordinates, $e=(0,0,1)$
point up, and let the known unit field be $h=(c,0,s)$ with $c>0$.
An ideal accelerometer measures specific force $f=R^T(a+ge)$ and
the magnetometer measures $m=R^Th$. Write $q=a+ge$.
Grant even the exact vertical acceleration from a twice differentiable
depth trace. Then

$$
 q_z=g+a_z,\qquad
 q_x=\frac{m\cdot f-sq_z}{c},\qquad
 q_y^2=\|f\|^2-q_x^2-q_z^2.
$$

A negative square is inconsistent. A positive square gives two
directions for the same force. For either direction the ordered
vectors $m,f$ have the same lengths and inner product as $h,q$.
Normalizing the first vector, orthogonalizing the second and taking the
cross product completes each pair to a right-handed frame. Mapping
one frame to the other gives a unique proper rotation. Thus the two
solutions are genuine attitudes. Simply reflecting a body frame would
give an improper rotation.

A zero square leaves one attitude when the two vectors are independent.
If they are parallel, rotations around the field remain free. A vertical
field also leaves a free azimuth when consistent. The construction
below uses neither degeneracy. Continuity may link choices over time.
A pointwise ambiguity alone does not prove two complete motions.

## Make the two choices persist and reunite

Use $g=9.81$ m/s², $c=\cos(-38°)$, $s=\sin(-38°)$.
Write $U(u)$ for a right-handed turn by $u$ about $h$. Let $R_0(t)$
be a nominal orientation. Define

$$
 D=s^2+c^2\cos u,\qquad
 R_\pm=U(\pm u)R_0,\qquad
 q_\pm=(g/D)\,U(\pm u)e.
$$

Rodrigues' formula gives

$$
 a_\pm=q_\pm-ge
   =\frac{g}{D}\big(cs(1-\cos u),\ \mp c\sin u,\ 0\big).
$$

Both have constant depth and exactly the same body-frame readings,
$(g/D)R_0^Te$ and $R_0^Th$, at **all** times. Treating the direction
of the first reading as up and projecting the field horizontally
would give $R_0$ in both cases. The sign cannot be recovered from
the length of the acceleration vector either.

Let $H_{b,w}$ be a raised cosine centered at time $b$ with total
width $w$, equal to $\cos^2(\pi(t-b)/w)$ inside and zero outside.
Specify the full four-lobe pulse

$$
 W=H_{2,.8}-H_{4,.8}+\frac{40}{51}(H_{4.7,.6}-H_{1.3,.6}).
$$

Choose $u$ by setting $g c\sin u/D = y = A W$, where $A=.20$
m/s². The small solution follows by writing $z=\tan(u/2)$.

$$
 z=\frac{y}{gc+\sqrt{(gc)^2-(s^2-c^2)y^2}}.
$$

The lobes have disjoint interiors, area $w/2$ and first moment
$bw/2$. The complete pulse has zero area and first moment
$-.8+.3(4.7-1.3)40/51=0$. The transverse velocities and positions
therefore reunite after five seconds when both start with velocity
$(1.5,0,0)$ at the same position. The x accelerations are identical
pointwise, and the y velocities are opposites. Thus the two speed
magnitudes agree exactly. There is a small common change in x velocity.
The motions reunite with **each other**. Neither has to follow an
unaccelerated reference path. Their angular velocities differ by
$2\dot u R_0^Th$ in body coordinates. An ideal rate gyro distinguishes
them during the slopes even though the angular rates coincide at the
two lobe peaks.

## Turn comparison and bounds

Take $R_0=U(\phi)$, with $\phi=3.3°(H_{2,2}-H_{4,2})$. From second
2 to second 4 the apparent net rate is 3.3°/s. The actual rates are
$3.3\pm u_{\max}$ in degrees per second, with $u_{\max}=1.482210°$.
No rotation wraps by 180°. One rate exceeds 3.7°/s and the other
falls below it. A control turning at 3.7°/s net can be constructed by
taking $u=0$ and changing 3.3 to 3.7 in the nominal curve.
All pre-event rotations in this example are zero.

The bounds below cover continuous time. The numerical check on 6,001
samples is additional. With $D_*=s^2+c^2\cos u_{\max}$, use

$$
 X=\frac{g|cs|(1-\cos u_{\max})}{D_*},\quad
 B=A\pi\max(1/.8,(40/51)/.6),\quad
 V=\frac{B}{gc(c^2+s^2\cos u_{\max})}.
$$

Then $|a_x|\le X,\ |\dot y|\le B,\ |\dot u|\le V$, the last by
differentiating $y$ to get $gc(c^2+s^2\cos u)/D^2$ per radian.
The absolute derivative of $a_x$ is at most
$g|cs|\sin(u_{\max}) V / D_*^2$.

| Quantity | Bound |
| --- | --- |
| Translational acceleration | $\sqrt{X^2+A^2}<0.201$ m/s² |
| Jerk | Combine the two derivative bounds in quadrature, below 0.822 m/s³ |
| Angular speed | At most $3.3\pi/2$ °/s plus $V$ converted to degrees per second, below 11.28°/s |
| Forward speed component | Between $1.5-4X$ and $1.5+4X$ m/s |
| Transverse speed magnitude | At most $.4 A$ m/s from the largest partial signed area |
| Speed magnitude | Above 1.493 and below 1.509 m/s |
| Angle of forward axis to velocity | At most $3.3°+u_{\max}+\arctan(.4 A/(1.5-4X))<7.85°$ |

The taper gives continuous angular velocity and continuous
translational jerk. The second derivative of the angle is piecewise
continuous. Arbitrarily smooth versions are possible. Compress each
curve very slightly about second 3 and convolve with a narrow,
symmetric, smooth kernel of unit area inside the remaining margin.
Apply this to $W$ and the nominal angle before solving for $u$.
The zero moments persist, and the strict bounds and ranking persist
by continuity.

This is a kinematic example. No anatomy, propulsive force law or
distribution of body turns was fitted. Independent limits on
sideslip, transverse acceleration or heading relative to the path
can narrow the choice. A known velocity **direction** throughout
would add information that a speed magnitude does not.

## A sufficient extra measurement

This design calculation follows the construction. A full attitude
reference is unnecessary for a **relative** turn. Let the unit field
in the body frame be $m(t)$ and body angular velocity be $\omega$.
For a fixed world field, $\dot m=m\times\omega$. The vector
$v=\dot m\times m$ is therefore exactly the part of $\omega$
perpendicular to $m$. A synchronized single-axis rate gyro measuring
$r=b\cdot\omega$ for a body axis $b$ gives

$$
 \omega=v + m\,\frac{r-b\cdot v}{b\cdot m}
$$

wherever the denominator is nonzero. Integrating body angular velocity
from the identity recovers the relative turn. The unknown initial
orientation cancels. A gyro on an axis perpendicular to the local field
throughout the episode misses precisely the unresolved component.

For exact $m,\dot m$ and $|b\cdot m|\ge\eta>0$, a rate error bounded
by $\epsilon$ gives angular velocity error at most $\epsilon/\eta$.
The relative error rotation starts at identity and has angular speed
equal to the norm of that difference. Its net angle cannot exceed the
integral, so the error in net angle **per second** is also bounded by
$\epsilon/\eta$. In the example the forward axis gives $\eta=c$.
If both the control and call use such a gyro, an error below 0.42°/s
on each would keep their order in both worlds. The smaller margin is
over 1.08°/s and $2(0.42)/c<1.07$. This illustration assumes a
continuous field record without noise or drift. A real instrument
would need its own test of field, sampling, mounting and clock errors.
