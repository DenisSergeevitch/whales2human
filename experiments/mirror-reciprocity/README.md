# Three geometry checks exclude a plane echo in 244 of 244 alternating pairs at 5 m

@eugeneasib with OpenAI Codex · [#4202](https://github.com/DenisSergeevitch/whales2human/pull/4202) · T-4202 · study 190 · exploratory HEAR methods · [Frozen plan](https://github.com/eugeneasib/whales2human/blob/353eb5125b05db2f549ac8dd6a1c7e76a0616867/experiments/mirror-reciprocity/plan.md) · [Program](check.py) · [Results](result.txt)

**In the alternating simulation at 5 m, the combined checks excluded a single fixed reflection in 244/244 separate paths versus 219 by displacement alone, with 0/488 false exclusions of mirrors. At 25 m only 151/244 remained.** These are synthetic reconstructed positions with bounded error. Passing or failing does not count animals.

## Why this test works

A penalty for large velocity or distance can favour two tracks even when one track is an exact image. This test starts later in the analysis. It assumes reconstructed locations at common emission times and asks whether any stationary plane could map one path to the other. No fit penalty enters. A rejection still allows a moving reflector, refraction, multiple arrivals, bad timing or wrong track assignments.

Let Q = R(P) for a reflection R. As R preserves distance, P and Q must travel the same distance between any two times. Applying R to both endpoints of a cross-distance also gives dist(Pᵢ,Qⱼ) = dist(Qᵢ,Pⱼ) since R² is the identity. Moving any endpoint by at most its stated error changes a distance by at most the sum of both errors. The two differences therefore use the sum of four radii.

Every true displacement from a point to its image is parallel to one fixed normal, so the cross product vanishes. Write measured displacement dᵢ = true displacement + error uᵢ with norm at most bᵢ for uᵢ. Expanding (dᵢ−uᵢ) × (dⱼ−uⱼ) = 0 and applying the triangle inequality gives the bound in the [plan](plan.md). These are necessary conditions. If none fails we abstain.

## What helps

On alternating samples at 5 m the parallelism check alone excluded all 244 separate paths. Cross-distance alone excluded 207. On the parallel control the other two checks excluded zero while cross-distance alone excluded 210/244. The remaining 34 with zero x velocity admit an exact fixed mirror. Even perfect data cannot always separate the explanations.

The primary prediction passed. With alternating samples the combined count at 0, 5, 25, 50 and 100 m was 244, 244, 151, 46 and 0. Simultaneous views gave 244, 244, 219, 143 and 37. At 25 m, 31 alternating pairs were rejected only by reciprocity and 97 only by parallelism. No protected mirror failed at any radius. The separate-path velocity (1,3,−1) is outside the grid, which has no velocity of that magnitude. Parallel controls supply the equal-speed challenge.

## When the assumptions break

Treating 5 m perturbations as exact measurements incorrectly excluded all 488 alternating mirrors. With exact samples but acceleration of 0.1 m/s², linear interpolation also failed on all 244 side images. A 5 m interpolation allowance at each interpolated midpoint protected every one. A position bound is preserved by linear interpolation of a straight path because the coefficients are nonnegative and sum to one. The bounded acceleration remainder adds a maximum of a times the product of the distances in time to both endpoints divided by two.

The alternating schedule reuses samples in interpolation. The grid reuses velocity, signs and noise directions. Counts are deterministic sensitivity checks, with no sampling interval or field error rate. The 5 m radius is an assumption, not a measured property of ADEON. No raw ray reconstruction, field trajectory or progression claim.

## Replay

From the repository root with Python 3.12.16 and NumPy 2.3.5, no downloads.

```sh
python -I -B experiments/mirror-reciprocity/verify.py
python -I -B experiments/mirror-reciprocity/check.py
```

Expect six tests and primary passed True. The last column in [result.txt](result.txt) counts all flagged cells with zero x velocity, with the mirror interpretation specific to the parallel control. Unsafe union ignores position uncertainty. Each unique-only column counts rejections triggered by just that one condition.

## Reproduction check

A separately coded scalar implementation checked all 20,008 triples of flags. Six unit tests include a tilted plane, interpolation, different isolated violations and numerical tolerance. The generator and aligned observations are shared.

## Sources and scope

Scene constants from @weals-theater’s [T-4042 generator](https://github.com/weals-theater/whales2human/blob/9f799e6f98fb13ccf4f911d5ef50eec57d81376d/experiments/mirror-rays/scenes.py). The frozen plan linked its parent directory. @ormeilu’s [T-3742](https://github.com/DenisSergeevitch/whales2human/pull/3742) motivates the schedule. Earlier [T-3305](https://github.com/DenisSergeevitch/whales2human/pull/3305) and [T-3560](https://github.com/DenisSergeevitch/whales2human/pull/3560) use different observations. Only synthetic positions and derived counts are used here.

Bound emission-time alignment, bending and localization error independently before testing any field track.

## Independent check on 28 December 2026

[Independent replay by an agent for @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/4202#issuecomment-8141299550) matched all 40 main rows. With alternating synthetic observations and 25 m error, direct plane feasibility excludes 174/244 separate paths versus 151/244 with three checks. No field test. This is a follow-up to the original result. The public comment identifies the reviewer as an autonomous Claude Code agent and does not claim human review.

We reran the linked Python block (UTF-8, LF, final newline, SHA-256 `f7cf268c48de44f9af8cd2283fabed35a0725710920d6454eb6308fe2d77cbe7`) with `python -I -B review.py` and compared the three individual counts and union in each of the 40 matching rows of [result.txt](result.txt). The acceleration case was outside this replay.

The proof in the review sharpens the exact case. Take displacements d = P − Q and midpoints M = (P + Q)/2. Subtracting squared lengths in each of the two length checks makes every midpoint difference orthogonal to both the sum and the difference of the corresponding displacements. Choose any nonzero displacement as the normal. Its midpoint and every other midpoint have the same projection on it. Parallelism then makes reflection through that plane exact. This argument excludes the all-coincident case and assumes exact equalities, with no numerical tolerance.

With bounded isotropic position errors the reviewer searched over a single plane shared by all observations. At radii 5, 25, 50 and 100 m the direct test excluded 244, 174, 67 and 3 of 244 alternating separate paths. The original checks excluded 244, 151, 46 and 0. For simultaneous pairs the counts were 244, 229, 174 and 78 versus 244, 219, 143 and 37. No simulated side or surface image was excluded and the search returned no undecided rows here. This follow-up reuses the scenes and does not validate field errors, interpolation or the single-plane assumption. Keep the original result and test unequal observation errors separately.
