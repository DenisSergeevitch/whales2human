# Can measurement errors change the selected frequency?

This [exploratory extension](robust-plan.md) was specified after
the [first test](README.md). Keep the original measured windows,
coverage and spacing. Let either model change every corrected
pre-issue pitch sample independently by up to 0.095°. The alternative
and the planted mechanism may choose different errors. Each also has
the original 0.095° budget per output. The question concerns the
ideal models only.

## Stable histories

For each frequency j, H_j projects onto the extra two dimensions a
wave adds to a linear model. The least-residual frequency maximizes
xᵀH_j x on the pre-issue vector x. For winner j and rival k let
D=H_j−H_k. With n=160 readings and e=0.095°, perturbation u gives

    (x+u)ᵀD(x+u) ≥ xᵀDx − 2e ||Dx||₁ − n e² ||D||₂.

The cross term follows by bounding each coordinate. The last term
uses ||u||₂² ≤ n e² and the spectral norm of D. Requiring a positive
bound against **all** rivals fixes the selected frequency. With
L the projection onto lines, take D=H_j−0.2(I−L) for the improvement
screen. Its least eigenvalue is −0.2, so the final penalty uses
0.2 instead of ||D||₂. This preserves a positive line error and
the required 20% reduction. If M_j maps the past to the two harmonic
coefficients, their displacement is at most
b_j=e√n ||M_j||₂. Requiring the observed amplitude minus b_j to exceed
1° preserves the amplitude screen. All comparisons retain the
1e−8 numerical margin of the plan.

Of 292 windows, 191 are certified on frequency, 185 also on fit
and 183 also on amplitude. Failure to certify leaves the window
unresolved. It need not actually change. The retained set supports
558 comparisons across 71 cells, including 35 singletons. Group
pair counts are 1, 8, 10, 365, 167 and 7. A second calculation
centers the times and separates even and odd projections. Across
frequencies the even and odd directions stay orthogonal. Within
each parity the difference of projections onto two unit vectors
a and b has norm √(1−(aᵀb)²). On their span the difference has
trace zero and its square has trace 2(1−(aᵀb)²). The larger
value across the two parities agrees with
the full spectral calculation. All screens agree window by window.

## Error of the planted wave

Write δ(θ)=arcsin(d sin(φ−θ)). The generator takes a complex
coefficient of modulus A and phase θ to one of modulus A/(1+d)
and phase θ+δ(θ). For 0≤d<1, |δ′| ≤ d. Radial and tangential
unit vectors are mapped into orthogonal directions with lengths
1/(1+d) and |1+δ′|/(1+d), both at most one. Integrating along
the segment between two nonzero coefficients proves a distance
bound whenever the segment misses zero. At zero the map is
continuous and scales radii by 1/(1+d), so splitting a segment
there gives the same conclusion. Projecting on any time-specific
direction preserves the bound. Thus the planted output can move
by at most b_j. This is a contraction in **two coefficient
dimensions**. It need not be a function of one instantaneous angle.

Apply the original alternative's sample-specific cost and then
subtract b_j from the half excess of each pair. The two histories
have the same frequency. Their two output penalties each enter
with factor one half. No perturbation is shared across histories
in this bound. Its variation in preferred phase still comes solely
from the original planted outputs on the measured fits.

On the retained set the fourth-group lower bound is 0.44524° on
exact inputs and 0.32145° if only the alternative has uncertain
inputs. For both sides the spectral coefficient allowance ranges
from 0.13472° to 0.14648°. The minimum of the resulting **lower
bound** lies in [0.17755°, 0.18032°]. This calculation fails to
certify separation at 0.19°. It does not show that the ideal models
can coincide. Each group omission also fails with this allowance.
See the [full output](robust.txt) and [program](robust.py).

## Sharpening that bound without changing windows

The [next plan](box-plan.md) was written after seeing this
inconclusive certificate. I suspected that replacing the error
box by its enclosing ball had lost enough precision to change the
answer. The 183 windows selected above, their measured inputs
and all group and scoring rules remain fixed.

The largest displacement of the fitted coefficient is

    max_{|u_i|≤e} ||M_j u||₂ = e max_{||v||₂=1} ||M_jᵀv||₁.

The norm on the left is the maximum projection onto a unit
direction v. Swap the two maxima. For each v, choosing the sign of
each input error to agree with its projected coefficient attains
the largest projection. As v turns around the circle, these signs
change only at normals to the columns of M_j. Sample one direction
between successive changes and take the greatest **length** of the
resulting coefficient vectors. This attains the maximum. If an
optimal direction is at a change, either adjacent interval supplies
signs attaining the same projection, hence the maximum length.

For an independent upper bound, any nonzero vector has a direction
among 4096 equally spaced ones giving at least cos(π/4096) times
its length in projection. Divide the largest grid support by that
cosine and add 1e−8°. The [calculation](box.py) uses these upper
bounds in the pair score. They exceed the sign sweep's maxima by
less than 0.000000046° across frequencies. The maxima range from
0.121229° to 0.127797° rounded outwards.

The [new score](box.txt) has a minimum between 0.19656° and
0.19933°. The lower endpoint clears 0.19° by only 0.00656°.
This certifies separation even if both competing models start
from their own perturbed readings. It is the coefficient bound
that is sharp. The group score still uses a sufficient bound,
which need not give the true closest approach of the two models.

This last certificate is fragile. Holding the four-group rule,
only omission of group 1 retains it. Omitting group 3 gives an
upper endpoint of 0.18994° after rounding upwards. Omitting any
of 2, 4, 5 or 6 gives less than 0.06531°. None of these failures
construct an overlap. Nothing here changes the failure on the
real earlier windows or checks the effect of reselecting windows.

Run from the [same directory and inputs](README.md#inputs-and-replay).

~~~sh
python -IB robust.py "$PRIOR" "$S19A" "$S06"
python -IB box.py    "$PRIOR" "$S19A" "$S06"
~~~
