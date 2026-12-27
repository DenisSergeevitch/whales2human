### Why even a decisive comparison would leave the source of steps open

Post hoc identification check. The noise assumptions matter for more than precision. For a call let $D$ take successive differences, $N=D\,\mathrm{diag}(s)D^T$, and $A_j=3t_j e_j e_j^T$. Take any $0<q<\lambda_{\min}(N)$. Compare two constructions. For each call independently, choose j uniformly from the three boundaries. Condition on this choice. All contributions below are independent and centered Gaussian in successive differences of log gaps.

* A call has one random tempo jump with covariance $A_j$, plus Gaussian measurement noise with covariance $N$.
* A call has independent Gaussian changes at **every** boundary with covariance $qI$. The recording or annotation process changes between three noise regimes. In regime $j$ its error has covariance $N-qI+A_j$.

The latter covariance is positive definite by construction. In both cases the conditional covariance is exactly $N+A_j$. The three successive differences have the same conditional law before pairing and normalization. The two constructions therefore give the same distribution of all scores conditional on a fixed roster and pairing. Even exact agreement on the first and last click cannot rule this out. For true positive gaps $g_i$ and an error draw $z$, set $h=(0,z_1,z_1+z_2,z_1+z_2+z_3)$. Make the observed gaps

$$
g'_i = \frac{g_i e^{h_i}\sum_k g_k}{\sum_k g_k e^{h_k}}.
$$

They stay positive and have exactly the original duration. Successive differencing cancels the common factor and yields $D\log g'-D\log g=z$. No start-time or total-duration error is required.

This is an algebraic counterexample. It requires correlated, varying errors and says nothing about how often they occur. It shows why comparison against a *fixed* noise model can identify a distributional shape without assigning its source to an animal. Independent measurements of the same clicks across sensors and annotators, with timing errors calibrated separately, could constrain the second construction.

### A measurement that can break this equivalence

The [fourth-moment contrast](challenge.md) suggests an observable target if the **same physical clicks of each pair** are independently measured twice. Use unnormalized, centered contrasts, before removing magnitude or discarding apparent zeroes. Let the two views be A = X + E and B = X + F for the same true vector X. Assume the errors have conditional mean zero, are independent between views given X, and have constant coordinate variances given X. Coordinates inside a view may have strongly correlated errors. Work within a homogeneous stratum with finite fourth moments.

For different boundaries i and j, use the cross-view statistic

$$
\operatorname{Cov}(A_i^2,B_j^2)-2\operatorname{Cov}(A_i,B_j)^2.
$$

Conditional on X, the two squares are independent and their means are the respective true squares plus constants. The first covariance therefore equals the covariance of the true squares. The second covariance is the true cross-coordinate covariance. Subtracting twice its square cancels the contribution of any independent Gaussian component with fixed covariance. Under the exclusive model applied to X the statistic is $-t_i t_j/2$. Under independent activation or the all-boundary Gaussian source of the counterexample it is zero. With four views whose errors are conditionally independent and centered, the first covariance can instead use products $A_i B_i$ and $C_j D_j$. Each product has conditional mean equal to its true square even if measurement variance varies with X.

The validity of this proposed check depends on identity, calibration, independence, fixed pairing and controlled selection. Repeated versions of one annotation do not provide independent errors. Mixing callers or strata with different parameters, sharing propagation or detection errors, or selecting observations using either measurement can invalidate the interpretation. No cross-view measurement is claimed here.

[Small numerical check](test-equivalence.py) verifies the construction and the two-view contrast over all three boundary pairs.

~~~sh
python3 -I experiments/step-mixture/test-equivalence.py
~~~
