# Can both mechanisms start from uncertain past measurements?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory extension.** I know the results of the [initial plan](plan.md).
The lower bounds for the clean generator on 292 fixed windows exceed
0.5016° with exact inputs and 0.3776° with an uncertain alternative
at a fixed frequency. The earlier real windows already break the
common-map assumption. This extension tests the ideal resolution only.
It preserves those scores and every window, mark, group and time rule.
No frequency-stability counts or scores below have been seen.

Allow **both** mechanisms their own changes of at most 0.095° per
reading in the measured pre-issue pitch. Ask if the two ideal mechanisms
must still be distinguishable with the original 0.095° output error
per model. Keep the same depth and coverage, measured anchors and
spacing, without claiming that the selection itself survives. The
perturbations model errors in already corrected pitch. A new sensor
repair, a different recording interval or a continuous-frequency fit
is outside this comparison.

For the 160-vector x let L be the projection onto lines and P_j
the projection onto the four columns at candidate frequency j.
Use H_j=P_j−L and M_j the two rows mapping x to the harmonic
coefficients as in the original plan. Compare each selected j to
**every** other grid frequency k. Retain the window only if for
each D=H_j−H_k the following lower bound is greater than 1e−8
in squared degrees, with e=0.095 and n=160.

    x' D x − 2e ||D x||_1 − n e² ||D||_2

The last norm is the spectral norm. This bounds the quadratic form
uniformly over the input box by expanding it about x. Also require
the same bound for D=H_j−0.2(I−L), using 0.2 in place of its norm
in the last term since its least eigenvalue is −0.2. Strict positivity
ensures positive line error and the required improvement. Finally
require ||M_j x||_2−b_j>1+1e−8 degrees, b_j=e sqrt(n) ||M_j||_2.
Report counts after frequency, improvement and amplitude screens in
that order, and retained groups, cells, singletons and pairs. Keep
the original group labels and four-group rule even under thinning.

At d=0.5 prove or refute that the generator on complex coefficients
contracts distances weakly for every preferred angle. Check its
radial and tangential derivatives and the origin. If true, every
planted output can move by at most b_j. Subtract b_j from each
same-frequency pair's half excess **in addition** to the earlier
sample-specific input cost of the alternative, before truncating
at zero. If false, stop and explain. On the screened set report
the original, one-sided and new two-sided bounds separately.
Use the initial grid, phase refinement, allowance and fourth-group
criterion for each. Check the frequency and improvement screens by
separate even and odd projections and the score by sorting or
direct pairs. Give the group omissions for the two-sided version.
An enclosure wholly above 0.19° certifies separation. A lower
score or an insufficient number of groups means this conservative
test has not resolved the uncertainty. It does not construct an
overlap. There is still no empirical listener interpretation.
