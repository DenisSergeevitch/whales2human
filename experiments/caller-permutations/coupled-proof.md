# Coupling the directional intervals

Exploratory tightening after the first projection bounds.
Write $s=1/M_{xx}$, $\beta=M_{xy}/M_{xx}$ and $h=M_{yy}/M_{xx}$.
The scatter guard gives a strictly positive denominator. Given
$L_r\le V(y+rx)\le U_r$, the normalized constraints are

$$L_r s-2r\beta-r^2\le h\le U_r s-2r\beta-r^2.$$

There exists a common $h$ exactly when every lower endpoint is at
most every upper endpoint. For $r>t$ this means

$$\frac{L_r-U_t}{2(r-t)}s-\frac{r+t}2 \le \beta \le
\frac{U_r-L_t}{2(r-t)}s-\frac{r+t}2.$$

The original ratio calculation bounds $s$ separately on each side.
[The optional refinement](coupled.py) starts from that rectangle,
$s\in[1/U_x,1/L_x]$ and the earlier slope interval. Clip its edges at
each displayed half-plane using rational intersections. Every feasible
scatter triple survives. The minimum and maximum slope are attained
at vertices. Check existence of a common $h$ again at each final
vertex. This does not claim that every remaining triple is realizable.

Run with the same two arguments as [bounds.py](bounds.py). With
the [joint fixed quotas](joint-proof.md), S01 tightens from
[.406675, .667744] to [.406782, .665884] and S19A from
[.551928, .679390] to [.552824, .678498]. Training ranges become
[.374841, .681823] and [.536469, .761442]. These optional refinements
do not decide any biological question.
