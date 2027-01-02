# Which extra timing observations could reject *every* delayed point?

Follow-up after the two-receiver doublet and the point-specific third-channel comparison. All positions are chosen with knowledge of the compatible tracks, depth orientation and arrival times. No extra instrument exists here. Test a sufficient array in this geometry, without claiming minimum size or an operating prescription.

* Keep the same eight hypothetical resolved flat-surface echoes. Place two hypothetical synchronized extra receivers at opposed horizontal positions in the vertical plane of A and B, at depth 0.5 m, first trying ±17 m. Can any underwater point, anywhere, produce a direct arrival at all these late times while emitting at or after the first click? Allow ±1 ms per physical arrival for the primary test. Include uncertainty in the moving receiver's position induced by time error. Seek a certified slack to hardware position errors. Report weaker or failed configurations.
* With one further receiver at (0,0,30) m, test any emission time including earlier. If both succeed, test whether one extra channel already excludes all delayed arrivals here at strictly synchronized ideal times. Do not select among rival physical sources using unobserved peak times.
* Subtract squared ranges from the virtual source and from a hypothetical second point. Comparing convex combinations of receivers at the same horizontal coordinates removes the unknown horizontal position. The sign of emission delay controls the remaining range term. Use interval bounds from verified trajectories, verify a sign conflict separately for each event and each timing regime. This must not rely on two animals sharing a displacement vector, literal simultaneity, acceleration limits on the alternate emitter or fitting the alternate trajectory.
* The device positions and virtual arrival times are conditional on one constructed first trajectory. Without that geometry the sign check has no field calibration. Align clocks, paths and pulse identities independently before interpreting any future result.
## A test against every location

All distances are in metres, all times in seconds. Use the specified emitter $S=(s_x,s_y,h)$, $h>0$ at the emission and its flat-surface image $S^*=(s_x,s_y,-h)$. A designated late time at each instrument is the arrival of the image ray there. A receiver $P_i=(x_i,0,z_i)$ is evaluated at that arrival, with $r_i=|S^*-P_i|$. The reference positions and late times are from the example. They are **not measurements**.

Suppose a competing emission from a submerged point $Q$ occurs $\lambda/c$ seconds after the original emission, with the time difference allowed to be negative. A direct arrival within $\tau$ of the target at each sensor requires

$$\big|\,|Q-P_i|-(r_i-\lambda)\,\big|\le \eta=(c+5)\tau+\rho.$$

Here $\rho$ bounds extra position mismatch at the candidate arrival relative to the nominal trajectory, and $5\tau$ bounds the original receiver's movement during the time error. The target times stay fixed. Clock errors, pick errors and any other timing offsets must fit the stated total budget together.

Let $F_i=|Q-P_i|^2-r_i^2$. Take the convex average of the two lateral receivers which matches the reference receiver's horizontal position. Denote this average by a bar and the reference by 0. Every receiver is in the same vertical plane. All unknown horizontal terms cancel in

$$\bar F-F_0=2(z_0-\bar z)(Q_z+h)\ge2(z_0-\bar z)h,$$

where $z_0>\bar z$. For a delayed emission, $\lambda\ge0$ and $r_0>\eta$. Feasibility implies $r_0-\lambda\ge-\eta$, hence $|r_0-\lambda|\le r_0$. Upper bound the averaged squared distances by averaging $(r_i-\lambda+\eta)^2$. Lower bound the reference squared distance by $(r_0-\lambda)^2-2\eta|r_0-\lambda|$. Subtract. This gives

$$\bar F-F_0\le-2\lambda(\bar r-r_0)+2\eta(\bar r+r_0)+\eta^2.$$

We have dropped $-2\eta\lambda$ in the delayed case. Whenever $\bar r>r_0$, the first term is nonpositive. For **earlier** emissions write $k=-\lambda>0$. Use the same squared inequalities with $r_i+k$ positive. The corresponding first term is $-2k(r_0-\bar r-2\eta)$ and the other terms are unchanged. Now we need $r_0-\bar r>2\eta$.

The verifier reports the lower bound on the positive range difference used in each sign check and on $2(z_0-\bar z)h-2\eta(\bar r+r_0)-\eta^2$, across **all eight** positions. Positive values of both prove a contradiction, even allowing a different underwater point for every late pair. Time boxes enclose A and B at the true reflected arrivals. This bound uses no assumption that the competing emissions are synchronized to each other or move smoothly.

| Extra stations used | Convex average / reference | Sign excluded | Time tolerance each | Position tolerance each | Smallest certified positive gap |
|---|---|---|---:|---:|---:|
| L at (−17,0,0.5) | L and B / A | delayed or simultaneous | 0.25 ms | 2 cm | 1.43 m² |
| L plus R at (+17,0,0.5) | L and R / A | delayed or simultaneous | 1 ms | 10 cm | 4.80 m² |
| D at (0,0,30) | A and B / D | earlier or simultaneous | 1 ms | 10 cm | 177.20 m² |

The second and third checks together reject any direct emission time under their assumptions. This is a sufficient configuration. No minimum number of instruments is asserted. For example, even with exact receiver positions, at 1 ms the opposed check fails its sign criterion at ±14 m and its gap criterion at ±22 m. See [all spans tried](separation_array.txt). Failure of a sufficient test does not certify a fit.

The tests require that the candidate direct rays be associated with the same secondary emission at every instrument and that the image times and geometry be known to the quoted tolerances. The positive gaps do not recover those quantities from two devices. A ridge mistaken for a peak, another surface or bottom path, or a missed event on one instrument can change the interpretation.
The position budgets in this table are displacements of the candidate direct receivers from the nominal trajectory at the time being checked. The **reference echo schedule is held fixed**. Moving that schedule as well would consume timing tolerance.
