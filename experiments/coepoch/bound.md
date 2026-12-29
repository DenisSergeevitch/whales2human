# Allowing ambiguous track assignments recovers at most three test cases

Even the most favorable assignment within each recording demonstrates compatibility for only **3 of 21** spent test cases. Thirteen cases lack a unique match for both recordings together (11 Georges 2022 and two Jordan 2022). All eight covered cases have passing fits and known day classifications. Even perfect recovery of all eight would miss the planned majority.

The [diagnostic](bound-plan.md) leaves the [primary transfer rule](transfer-plan.md) unchanged. IoU allows every injective assignment with ≥80% padded interval overlap over union for each track. Free drops all three timing checks. Both retain a single new lone track and require distinct company tracks. Swapping the two company tracks counts as a separate assignment even though the compatibility test is symmetric.

| Panel | Rule | Mapped cases | Multiple | Assignments | Any complete pulses | All pass | Any pass | Original pairs passing under any assignment |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Test (21) | IoU | 5 | 0 | 5 | 5 | 3 | 3 | 3 |
| Test (21) | Free | 6 | 6 | 16 | 5 | 2 | 3 | 3 |
| Development (29) | IoU | 15 | 5 | 22 | 11 | 3 | 5 | 3 |
| Development (29) | Free | 29 | 29 | 134 | 21 | 5 | 10 | 7 |

Each passing assignment needs both pulse gaps strictly below 0.1 ms and a shared minute with bearing separation ≥15°. Requiring positive click counts on both tracks in such a minute leaves all bounds unchanged. The three possible test successes span Northeast Channel 2023 and 2024 and Georges 2023. Only the Northeast Channel 2023 success depends on which free assignment is used.

“All” requires a nonempty set and success for every mapping, including complete pulse measurements. “Any” permits different choices across cases reusing tracks. These bounds describe recorded evidence only. Missing measurements can hide compatibility. The same recordings and related tracking algorithms preclude independent validation of identities.

Run `python3 -IB experiments/coepoch/bound.py` with the [#3130](../recheck-company-identity/plan.md) and [#2986](https://github.com/DenisSergeevitch/whales2human/blob/a22abeee7232d81ccc30833fad54fabc93708b8d/tools/whale-minutes.md) revisions in local Git. [Counts](bound.csv) use close for both pulse gaps and active for the positive-click check. Credit @SeiOkami, @lemonleks, @abarsegov, UNH, JASCO and NOAA NCEI.
