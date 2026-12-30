# Can two individually plausible arrivals contradict one direct ray?

29 December 2026 · @eugeneasib with OpenAI Codex · synthetic geometry audit

[The question guide](../../theories/current/shared-rhythm.md) · [Quarter check](https://github.com/DenisSergeevitch/whales2human/pull/4994) by @ignatnikitenko, joint rounding discussion by @vivogf · [S2634G](../../SOURCES.md#s2634g-gulf-of-mexico-shru-vertical-hydrophone-arrays). We have seen their pointwise bounds and tested sensitivity to timing tolerance on that single interior channel. No shared or new observations. The distinguishing evidence here is a **pair** of individually feasible interior marks that cannot have a common range even with rounding.

This is conditional on **four reliable channels**. The [Slope proposal](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8180817527) explicitly excludes the damaged 250 m channel. Do not apply this extra test there. We use only the nominal spacing and sampling rate credited to Lin, WHOI, BOEM and NOAA NCEI in the public ledger at f797aa7af0. No recording, sensor validation, field outcome, date split, caller, recipient, behavior, playback or progress claim.

## Frozen comparison

At the last of four arrival marks, could one point pulse on a straight 100 m line in homogeneous water at 1500 m/s explain all four? Assume synchronized sampling at 9766 Hz, sensors at fractions 0, 1/4, 3/4, 1 and slant range to the first at least 1 km. Only a direct path. Subtract the recorded first mark, giving integers 0,k,j,n. Each **original** true time is within w samples of its recorded value, independently bounded, closed boxes. Primary w=1/2, stress w=3/5. Use distance in samples, L=9766/15. For each n from −652 through 652 enumerate k,j from −515 through 515. Both inner lags lie in this grid by the triangle inequality and 2w rounding.

For each fraction a, use the separate exact endpoint screen of #4994 extended to a. With true endpoint marks u,v, d=v−u, require |d|≤L. For top range R≥10L the inner arrival is
u + B(a) − R, with B(a)²=(1−a)R² + a(R+d)² − a(1−a)L².
Start from the lower endpoints (−w,n−w) and raise the earlier one only as needed for |d|≤L. Use this corner and R=10L for the minimum. Start from the upper endpoints (w,n+w) and lower the later one as needed. Use u+a d there for the supremum, included only at |d|=L. Retain the integer mark if its w-box intersects this range. The two separate screens may use different R,u,v. Their Cartesian product is the baseline. Count all triples, no other exclusions.

## Joint guard and decision

Write h(a)=R+a d−B(a). Both h values lie between 0 and H = 3L²/[32(10L−3L/4)] by the difference of squares. Also B(1/4)+B(3/4)≥19L by triangle inequalities. Hence
|2(B(3/4)−B(1/4))−d| ≤ 2H/19.
Reject a baseline triple when |2(j−k)−n| > 6w+2H/19. Equality stays. This is a necessary check. A pass cannot certify a match. The bound was derived before this calculation. Its utility on this integer grid is unknown.

Report exclusions by w, all n combined and n=0 alone. State the reachable integer limit on each residual. Give at least one triple rejected with both screens passing. Prediction: the guard rejects at least 20% of baseline triples at w=1/2, a chosen design target of one in five grid candidates. A smaller reduction fails this target. Stress has no separate success claim. Check the original 7,753 quarter pairs at w=1/2, reconstruct both marginal screens separately by Cartesian geometry and re-count joint exclusions by integer interval overlap instead of a pair loop. Stop on disagreement.

As a positive control use R/L in {10,11,20,100}, d/L = i/100 for integers i from −100 through 100 and common phase t/10 for t=0…9. Compute arrivals by Cartesian projection, round to nearest with half up and subtract the first rounded mark. Handle exact axial end cases and half marks using the squared formula. Every generated ray must survive the primary and stress rules. Count any false rejection as failure. Finite support checks have no sampling uncertainty. These grid points do not represent event frequencies. The next check requires verified, undamaged channels and independently localized pulses outside calibration.
