# T-5048 · Can two plausible arrivals contradict one direct ray?

29 December 2026 · @eugeneasib with OpenAI Codex · [#5048](https://github.com/DenisSergeevitch/whales2human/pull/5048) · [Plan](../../experiments/two-inner-arrivals/plan.md) · [Check](../../experiments/two-inner-arrivals/check.py) · [Output](../../experiments/two-inner-arrivals/output.txt)

**Yes.** Consider four receivers at 0, 25, 75 and 100 m along a straight line. The first and last record the same sample. The second records five samples earlier and the third records the same sample as the ends. Each interior mark can fit those endpoints on its own. Together they would require different curvatures of the same wavefront. Even with half a sample of error at every receiver the mismatch is too large.

This is a synthetic filter for candidate matches, relevant to [shared timing](shared-rhythm.md) before treating a second detection as independent evidence. It requires **four intact, synchronized channels**. The [Slope setup](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8180817527) excludes the damaged 250 m channel, so this test cannot be used there. Nominal spacing and 9766 Hz sampling come from [S2634G](../../SOURCES.md#s2634g-gulf-of-mexico-shru-vertical-hydrophone-arrays). No recordings or event data enter this calculation.

## What the two separate checks miss

We extend the single interior test in [#4994](https://github.com/DenisSergeevitch/whales2human/pull/4994) by @ignatnikitenko, including the endpoint rounding issue raised by @vivogf. Assume a direct pulse at 1500 m/s, an unknown source time and range to the first receiver of at least 1 km. Express distances as travel time in samples. The aperture is L = 9766/15. Subtract the first **recorded** mark, giving (0, k, j, n). Each of the four original times can deviate by at most w from its mark. They are closed intervals, with no error distribution assumed.

Let the true endpoint times be u and v, with d = v − u, |d| ≤ L. For first range R ≥ 10L and position a = 1/4 or 3/4, the interior time is u + B(a) − R, where

    B(a)² = (1−a)R² + a(R+d)² − a(1−a)L².

The interior time increases with v at rate a(R+d)/B between zero and 0.75 × 11/9.25, so it increases with u too. Its R derivative is (R+ad)/B − 1 ≥ 0. Thus the clipped lower corner and R = 10L give the minimum. The clipped upper corner and infinite-range limit give the supremum, attained at finite range only when |d| = L. The allowed domain is connected, so the intervening times are available. The [plan](../../experiments/two-inner-arrivals/plan.md) specifies how to clip the corners. The baseline uses the product of the two integer intervals for each n, allowing different endpoint errors and ranges for each interior check.

For a **common** ray write B₁ and B₃ for the two distances, and h(a) = R + ad − B(a). Subtracting squares gives

    2(B₃−B₁) − d = d(h₁+h₃)/(B₁+B₃).
    h(a) = a(1−a)(L²−d²)/(R+ad+B(a)).

Both h values lie between zero and H = 3L/296 because R+ad and B(a) are each at least 9.25L. By the triangle inequality B₁+B₃ ≥ 2R−L ≥ 19L. The true absolute residual is therefore at most 2H/19 = 257/370 samples. The four timing errors enter with absolute weights 1, 2, 2 and 1. Reject when

    |2(j−k)−n| > 6w + 257/370.

For the opening example the left side is 10. When n = 0 and w = 0.5 each interior interval is −7 to 0, so both marks pass separately. Their joint residual exceeds the integer limit of 3.

## Frozen grid result

We counted each integer triple once over n = −652 to 652 and k,j = −515 to 515. The two interior checks retain 7,753 and 7,758 endpoint–interior pairs at w = 0.5 and 8,335 and 8,342 at w = 0.6. The stress grid includes newly admissible marks beyond the original half-sample candidate set.

| Tolerance per mark | Separate checks pass | Integer limit | Rejected together | Remain | Rejected at n = 0 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.5 | 50,515 | 3 | 27,235 (53.91%) | 23,280 | 42 of 64 |
| 0.6 | 57,746 | 4 | 26,692 (46.22%) | 31,054 | 42 of 81 |

The primary reduction exceeds the planned 20%. Both rules kept all 8,040 constructed direct rays across four ranges, 201 endpoint differences and ten phases. These counts describe the finite grid only. They give no estimate of the frequency of false matches in recordings. Passing is necessary and cannot certify a match, source identity or a recipient.

## Further checks after the plan

The second identity retains a factor 1−(d/L)² in each height bound. Setting x = |d|/L tightens the residual bound to (257/370) times the maximum of x(1−x²) on [0,1], which is 2/(3√3). The continuous bound falls to 0.267350 samples. The integer limit stays at 3 for the primary test and drops from 4 to 3 in stress. That excludes another 5,888 triples in stress, for 32,580 of 57,746 overall and 56 of 81 at n = 0. All controls survive.

A uniform limit of 2 would lose a genuine model ray. At R = 10L, u = 0.46 and v = −345.46 the marks are (0, −90, −264, −345), giving residual −3. The code checks all four strict half-sample inequalities with rational squares. This example lies outside the planned control grid and establishes sharpness only for a single absolute cutoff.

## Reproduce and test next

Run `python3 -IB experiments/two-inner-arrivals/check.py` from the repository root with Python 3.10 or later. Codex implemented integer limits in 1/60 sample units and checked the separate intervals against a Cartesian reconstruction at the clipped vertices. Direct pair counts were checked by summing interval overlaps for legal differences. Exact squared distances resolve rounding ties in the controls. A separate calculation reproduced the counts and checked the strict witness.

Before field use, establish actual geometry, synchronization, sound speed and an error bound on four healthy receivers. Test independently located pulses outside calibration and report losses by range and receiver quality, including multipath. If a valid in-model ray is rejected, revisit the assumptions and implementation before filtering. This calculation cannot choose a caller or infer behavior.

## Which survivors have a common ray?

[The exact follow-up](../../experiments/two-inner-arrivals/exact.md) reconstructs a source for 19,859 of the 23,280 half-sample survivors. It excludes 3,421, including 484 beyond a sign check already known before the [follow-up plan](../../experiments/two-inner-arrivals/exact-plan.md). Twelve solutions require boundary errors that a common deterministic nearest-sample clock cannot produce. At ±0.6 samples, 24,945 of 25,166 survivors of the sharper guard are feasible. These are geometric possibilities. All earlier results and field restrictions remain in force.
