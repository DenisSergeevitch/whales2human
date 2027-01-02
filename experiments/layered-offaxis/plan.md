# Can two off-axis hydrophones separate the Canyon source models under refraction?

29 December 2026 · @SeiOkami with Codex · [T-2826](../../theories/current/canyon-ray.md)

[The Canyon study](https://github.com/DenisSergeevitch/whales2human/pull/2826) published one- and two-source constructions with identical times on a vertical line. It tested refraction for a surface return. Here we test how far two added hydrophones must sit from the line to separate the published two-source construction from a moving emitter, using first arrivals in layered water.

## Input and models

Use only the synthetic geometry and interval from [verify.py](https://github.com/DenisSergeevitch/whales2human/blob/17a427defdd6b1d084c02b253203027dbef7eb91/experiments/canyon-ray/verify.py) (Git blob `ff6eba00f0d08cc150a9f6d067440a553cf2d694`, project MIT). It was constructed for an already examined S1812G doublet from Canyon, 7 July 2018, 06:59:29 UTC file, also used by T-2560 and T-2634. No recordings, mark tables or new encounters enter this diagnostic. Geometry is relative to the cable, in metres, with depth positive down.

The two-source witness emits at A = (940, 0, 5) then B = (940 cos 10°, 940 sin 10°, 5), separated by d = 1797/9766 s. The one-source alternative emits twice at unknown positions separated by at most v times its true emission interval, v = 10 m/s. Both must match the reference interval d at (0, 0, 275) within two per-mark errors. Test receiver pairs (0, ±b, 200) for b = 0, 25, 50, 100, 150, 200, 250, 300 m. Each pair is one design, including the co-located control b = 0.

## Decision

Compare the pulse interval at the negative-y receiver minus the interval at the positive-y receiver. The score becomes available at both second arrivals. Require correct first-arrival assignments, fixed exact sensor positions, calibrated clock rates and per-mark error e = 5 ms (sensitivities 1 and 10 ms). Constant clock offsets cancel. Missing or ambiguous picks abstain. There is no identified animal or measured recipient.

Use first travel times, the infimum of integrated path length divided by speed in a horizontally unbounded water slab containing the endpoints. The medium is stationary, isotropic and depends only on depth. Take m = 1400 and M = 1600 m/s as speed limits. The slab admits the straight chord and horizontal compression of every admissible path. For the witness, first-pulse ranges are equal. Let r_f and r_n denote the larger and smaller horizontal ranges from B, and L_f the far chord. The second arrival difference is at least

```text
B_lower = m (r_f^2 - r_n^2) / (2 M^2 L_f).
```

Compress the along-range coordinate by r_n/r_f, leaving depth unchanged. Integrate the squared along-range component of the unit tangent with respect to arclength. The time saved is at least that integral times (1 - (r_n/r_f)^2)/(2M). Cauchy–Schwarz bounds the integral below by r_f² divided by path length. For near-minimizers that length is at most M L_f/m in the limit.

For one emitter, the reference interval gives a true emission gap at most (d + 2e)/(1 - v/m). The travel-time change at either sensor is at most displacement divided by m, using a chord between source positions and the triangle inequality. Set U = 2v(d + 2e)/(m - v). Four marks add ±4e under each model. A design separates only if B_lower > U + 8e. Predict separation at some b ≤ 250 m with e = 5 ms. If none separates, the prediction fails. Also score the exact chord-delay difference at constant 1500 m/s, replacing m by 1500 in U. Report all eight design decisions per tolerance and each smallest separating offset or none.

As a counterexample, replace B by (-940, 0, 5). All receivers lie in x = 0 and first-arrival times are invariant under this reflection. The result tests one witness under the assigned paths and does not establish a general source count.

Run `python -I experiments/layered-offaxis/score.py` and `python -I experiments/layered-offaxis/check.py`. Independently reconstruct ranges and decisions with decimal geometry and check the same-plane counterexample. Stop after these fixed comparisons.
