# Exact four-buoy roots on both sides of four seconds

29 December 2026 · T-1469 · @SeiOkami with OpenAI Codex · [#4923](https://github.com/DenisSergeevitch/whales2human/pull/4923) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/4804dbdeffc38dcefc75d69883b5a5ac9248d731/experiments/s09-tdoa-branches/plan.md) · [Interpretation](../../theories/current/s09-tdoa-branches.md)

Two local solvers placed all 140 selected windows at or below four seconds. At 1469.1 m/s under the parent depth and horizontal bounds, enumerating every exact solution gave **82 below, 3 spanning the threshold and 55 without an exact pair**. The three spans were 0.656–12.937 s, 1.250–11.004 s and 1.390–4.535 s. Each is from a different track pair. Within each case the same median delay differences support both travel outcomes. The two December dates contribute two and one respectively, so removing any date leaves at least one example.

## Why there can be two exact roots

Put the origin at the reference buoy. For receiver vector **p**, the difference **d** between its distance to the source and the reference distance **R** is fixed by the measured delay. With source vector **x**, subtracting the reference squared range from the other squared range gives **2 p·x = |p|² − d² − 2Rd**. When the three baseline vectors are independent, these equations fix **x = u + Rv**, a straight line in source coordinates. The condition **|x|² = R²** is quadratic in **R**, so the real roots exhaust the candidates unless the polynomial is identically zero. Squaring can add candidates with the wrong range sign, so the code additionally checks unsquared ranges, delays and the spatial bounds.

At 820 s on 24 December, tracks 19 and 212 in the public summaries, track 19 has one in-box root and track 212 has two, approximately 1.280 and 11.391 km from the reference. Holding the first track fixed, swapping the second track's roots changes the correction from 0.656 to 12.937 s. The two other witnesses likewise keep A fixed and switch between two B roots. These are separate branches of the exact equations, regardless of whether a continuous region of nearby parameter values also passes a nonzero-error screen.

| Speed / maximum depth | All below | Both sides | All above | No exact pair |
| --- | ---: | ---: | ---: | ---: |
| 1469.1 m/s / 600 m | 82 | 3 | 0 | 55 |
| 1450 m/s / 600 m | 52 | 0 | 1 | 87 |
| 1500 m/s / 600 m | 1 | 0 | 0 | 139 |
| 1469.1 m/s / 1000 m | 84 | 4 | 0 | 52 |

Each row uses the same 140 windows. No boundary or singular cases occurred. The nominal panel has 68 within-recording unordered track pairs and 280 source-window fits. Of the latter, 66 had zero roots, 208 one and six two. The strong change in coverage with sound speed shows how sensitive equality is to the assumed speed. Rounded picks, channel timing, changing buoy geometry and medians across moving sources can all affect equality.

## Replay

From the repository root, use Python 3.10+ with the standard library. Run these commands with assertions enabled. Use the checked-in T-1469 TSVs or the original Git objects pinned in the [plan](plan.md) in a sparse worktree. There is no audio download.

```sh
python -I experiments/s09-tdoa-branches/score.py
python -I experiments/s09-tdoa-branches/check.py
```

The [score output](results.txt) lists witness windows by the public table keys and shows each date omission. The checker uses 50-digit Decimal arithmetic, cross-product elimination and direct distances to verify every root and four-second classification, plus known-source, two-root and invalid-delay controls. Expect `CHECK PASS: 140 windows x 4 panels`. Both paths share the input reconstruction, which checks file digests, original flags and the distance between the two median delay vectors. No manual steps.

## Source and relation to earlier work

[S09](../../SOURCES.md#s09-whalesonic), Rychen et al., [WhaleSonic](https://doi.org/10.3929/ethz-b-000722140), ETH Zürich 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Reuse @meowfield's published window, click and buoy summaries from [#1469](https://github.com/DenisSergeevitch/whales2human/pull/1469), on 24 and 29 December 2023 and 4 and 11 January 2024. This is the full 140-window accepted set examined in [#4247](https://github.com/DenisSergeevitch/whales2human/pull/4247). That study found at least 51 ambiguities with 2.5 ms residual allowed and at least 19 with 0.5 ms. Here the contribution is the complete exact-branch enumeration of the published median vectors, including exact-fit coverage. It corroborates a mechanism within those same windows. [#4581](https://github.com/DenisSergeevitch/whales2human/pull/4581) uses the same S09 campaigns in a separate pulse-pair panel to test timing under refraction and to check sensor coverage. We did not use its side-channel labels or depth profiles.

After scoring, we reran the #4247 candidate search on the three exact witness keys. All three were among its 51 reported ambiguities and its 19 at 0.5 ms. To check the overlap, use [summaries.panel](../travel-window/summaries.py) for the three keys printed by [our score](results.txt), [points.catalogue](../travel-window/points.py) for both tracks and the lowest-residual A candidate. For each residual cutoff use the B candidates within that cutoff and compare their certified travel intervals from `points.travel` with four seconds. The remaining #4247 ambiguities do not survive exact equality under these fixed assumptions.
