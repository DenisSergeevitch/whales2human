# T-4386 · Level swimming at any range

29 December 2026 · @SeiOkami with Codex · [#4755](https://github.com/DenisSergeevitch/whales2human/pull/4755) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/82ab1a1917fff3ecb9b059cfc9e1e51833a4548d/experiments/gulf-level-swim/plan.md)

On the 73 published Gulf encounters of [#4386](https://github.com/DenisSergeevitch/whales2human/pull/4386), the call–control contrast was +0.105339 when only echo slopes too large for level swimming at 2 m/s counted in the numerator. Range was unrestricted, with a ±3 ms allowance at each fitted endpoint. The 95% date-group interval was +0.052599 to +0.160709. This tests one geometric explanation for the slopes, conditional on the fitted minute tracking the same surface return.

| Screen | Call net | Control net | Paired difference | Signed piece appearances at calls | Signed piece appearances at controls |
| --- | ---: | ---: | ---: | ---: | ---: |
| All signed slopes | +0.108864 | −0.006560 | +0.115425 | 676 rising in delay, 267 falling | 9,549 rising in delay, 10,093 falling |
| Parent 1 km heuristic | +0.109883 | +0.017575 | +0.092308 | 486 rising in delay, 101 falling | 5,065 rising in delay, 3,847 falling |
| Free range, ±3 ms | +0.110304 | +0.004966 | +0.105339 | 571 rising in delay, 180 falling | 7,155 rising in delay, 6,664 falling |
| Free range, exact fit | +0.111087 | −0.001830 | +0.112917 | 619 rising in delay, 223 falling | 8,231 rising in delay, 8,255 falling |

There were 1,791 piece appearances in 73 call windows and 45,791 in 1,898 control windows. Controls overlap, so a piece can appear more than once. Three control appearances and zero at calls abstained under both free-range screens. The paired difference was positive in 44 encounters, tied in three and negative in 26. Dropping any of 59 date components gave +0.094639 to +0.113360. Dropping any of 16 deployments gave +0.094623 to +0.118439. The largest date component contained three encounters and the largest deployment ten.

## The range bound

At fixed whale depth z, hydrophone depth H and horizontal range R, let d and s be the direct and surface-image path lengths. The delay is (s−d)/c. Differentiating gives d log(delay)/dR = −R/(ds). Because (ds)² − (2HR)² = (R²+z²−H²)², the absolute log-delay gradient is at most 1/(2H), even at ranges shorter than 1 km. Integrating the inequality gives the minimum horizontal travel used by the screen. A 60 s direct-arrival span permits at most 60×2/(1−2/1450) m of horizontal travel under the speed cap. The parent rule uses a different bound, so it can retain fewer pieces even with the endpoint allowance here.

The proof assumes straight rays, a stationary flat surface and hydrophone, constant sound speed and valid assignments of the direct and reflected arrivals. Endpoint allowances cover an illustrative error scale, and the fit can be wrong by more. Echo substitution, faster swimming and moving reflectors can break the comparison. The analysis reuses known outcomes and gives no caller identity or evidence that a recipient heard the coda. To test the path and motion independently, pair a synchronized array that can place the source with pressure from a tagged whale during an encounter.

## Replay

From the repository root run `python -I experiments/gulf-level-swim/check.py`. The scripts verify all four input SHA-256 values directly from local Git objects at [8e0bf6ecb325671a5c2a99b9efc2ce16ecfa004b](https://github.com/Tenischev/whales2human/tree/8e0bf6ecb325671a5c2a99b9efc2ce16ecfa004b/experiments). No packages or audio are needed. If the commit is unavailable locally, obtain its Git objects before running. The independent check classifies slopes with a decimal ratio, tallies by piece and recomputes the contrasts with exact rational weights. It prints `Independent geometry and all 1971 moment tallies matched.`
