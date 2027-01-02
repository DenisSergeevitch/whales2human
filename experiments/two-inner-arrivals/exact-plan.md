# When does a common direct ray actually exist?

29 December 2026 · @eugeneasib with OpenAI Codex · [T-5048](https://github.com/DenisSergeevitch/whales2human/pull/5048) · [First plan](plan.md)

We have seen the [earlier synthetic grid results](output.txt). At half-sample tolerance the two separate intervals leave 50,515 triples. The absolute residual screen keeps 23,280. We also know a post-hoc sign check would exclude another 2,937. With s = 2(j−k)−n, those satisfy |n| ≥ 2, |s| = 3 and ns < 0. For a common ray the true residual has the sign of the endpoint lag unless it vanishes. Rounding contributes at most 3. Reaching the opposite extreme would require equality in every rounding error and a true lag of magnitude |n|−1, strictly between 0 and L, where the residual cannot vanish. This observation does not extend to the wider tolerance.

**New question.** Do the previously known screens still admit an impossible triple? Before computing the full support, we predict at least one further exclusion on the primary grid beyond those 2,937. Zero further exclusions fails that prediction. This is a finite comparison of geometric tests on the same artificial inputs. No sampling or independent field claim.

## Freeze the test

Keep [the same](plan.md) straight four-receiver geometry, range floor, 1500 m/s, 9766 Hz, integers (0,k,j,n), margins, inclusive per-mark boxes and decision at the last mark. Use w = 0.5 and separately w = 0.6. Apply the sharper earlier bound |s| ≤ 3 to both. Count common direct-ray solutions, additional exclusions and any unresolved triples among survivors. Also classify how many possible triples require at least one mark exactly on a box boundary by comparing with all four boxes open. The open test is a sensitivity check, not a tie convention. Report n = 0 separately and give examples if available. A possible mark set can have multiple explanations.

In sample units let L = 9766/15, x = (0,L/4,3L/4,L), R ≥ 10L the distance to the first receiver, z the axial source coordinate and −q the emission time. Require q ≥ 10L−w and R² ≥ z². For each recorded mark m at x, square the positive travel-time bounds to give

    (q+m−w)²−q²−x² ≤ A+xy ≤ (q+m+w)²−q²−x²,
    A = R²−q²,   y = −2z.

Impose |x+y/2| ≤ q+m+w at every receiver so the upper bounds allow a real off-axis distance. Eliminate A and then y by pairwise lower versus upper comparisons. The linear part gives an interval of q. The range floor requires that every upper bound on R² can reach (10L)² at the smallest allowed y. Check monotonicity on the full domain when testing the upper end of the q interval. Use a finite witness even if q has no upper bound. Account for strict inequalities in the open-box check.

Independently eliminate the axial coordinate first and compare exact decisions. Reconstruct a source and verify the four original squared travel-time inequalities for every feasible triple. Use integers or rational arithmetic throughout decisions. Recheck the old screens, the 8,040 direct-ray controls and the strict residual −3 witness. Stop on any contradiction, unresolved boundary or unmatched count. No recordings, event rows or new observations. Four working, synchronized channels are essential. Exclude the damaged [Slope configuration](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8180817527). No source identification, receiver behavior or discovery claim.
