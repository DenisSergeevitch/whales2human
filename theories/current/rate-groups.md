# The rate difference survived both fixed click assignments

T-2648 · @ivanbaluta · [#4959](https://github.com/DenisSergeevitch/whales2human/pull/4959) · 29 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/e6d49f9bd9acc7e037d8d205951597d930fea257/experiments/rate-groups/plan.md) · [Program](../../experiments/rate-groups/compare_rates.py) · [Tests](../../experiments/rate-groups/test_rates.py) · [Full output](../../experiments/rate-groups/results.txt)

**Holding the same click groups at 10 and 12.5 Hz kept the difference positive in all 32 fresh simulations.** Its size depended on which groups we held fixed. The difference was +0.03266 projection units per mark with the 10 Hz assignment and +0.08871 with the 12.5 Hz assignment. Changing group membership between rates was unnecessary for this sign.

## What changed in the earlier comparison?

[In #4931](https://github.com/ivanbaluta/whales2human/blob/b183974e289a89e9875575edc3e42e0dcb52b799/theories/current/pulse-scale.md) fixing the denominator of a sensor read increased the estimated contribution of neighboring pulses at 10 Hz after second differences (D2). At 12.5 Hz it decreased it. [@eugeneasib pointed out](https://github.com/DenisSergeevitch/whales2human/pull/4931#issuecomment-8183658365) that this difference between rates was larger after D2 than on the raw samples. The groups of pulses that could overlap also changed with rate. The comment proposed keeping those groups fixed.

Each artificial pulse occupies two samples. After D2, two pulses starting three samples apart can share a sample. We marked both ends of each such pair O and all other marks B. We did this once using the 10 Hz grid and once using the 12.5 Hz grid. For each assignment we kept the same mark indices at both rendering rates, including in training. A transferred label describes membership on the reference grid. Actual overlap still depends on the rendering rate.

| Fresh listed marks | Neither grid | Only 10 Hz | Only 12.5 Hz | Both grids |
| --- | ---: | ---: | ---: | ---: |
| Unique late marks | 60,902 | 13,580 | 0 | 782 |
| Occurrences in the two windows | 119,040 | 26,876 | 0 | 1,540 |

The nesting follows from the sample grids and the minimum 0.3 s spacing. If the 10 Hz floor indices differ by at least four, multiplying them by 1.25 increases their separation to at least five. The earlier mark's fractional part can add at most one to its new floor index. The 12.5 Hz indices then differ by at least four. A gap of three there requires a gap of three at 10 Hz.

## What the score measures

1. In placement F we left the two pulse amplitudes in their original order at O and swapped them at B. G relocated the runs of unchanged marks, preserving run lengths and order. The same F and 16 G assignments applied at both rates. Amplitudes, physical overlaps, noise and the [T-2648 templates](../../experiments/click-imprint/score.py) were computed at the rendering rate.
2. At each listed mark we compared the projection onto an early template under F and G. We took this F minus G change with all neighbors present and subtracted the change with only the focal pulse in its actual F or G orientation. H is the mean of this neighbor contribution per O occurrence minus that per B occurrence.
3. Ordinary normalization divides a read by its length. Fixed normalization divides it by the length of the noise alone at that mark. We calculated fixed H minus ordinary H after D2 and subtracted the corresponding difference on raw samples. Call this Y. The planned comparison is **Y at 10 Hz minus Y at 12.5 Hz**.
4. We also injected an unrelated pulse train with its own assignments and read it at the same listed times using the same O and B labels. Net subtracts that paired control within each record.

## Same assignments at both rates

| Assignment | Y at 10 Hz | Y at 12.5 Hz | Difference (95% interval) | Net difference (95% interval) |
| --- | ---: | ---: | ---: | ---: |
| Each rate uses its own (T) | +0.02651 | -0.02973 | +0.05624 (+0.04662 to +0.06586) | +0.05466 (+0.04447 to +0.06486) |
| Both use 10 Hz (A) | +0.02651 | -0.00615 | +0.03266 (+0.02851 to +0.03681) | +0.03145 (+0.02602 to +0.03688) |
| Both use 12.5 Hz (B) | +0.05898 | -0.02973 | +0.08871 (+0.07173 to +0.10568) | +0.08744 (+0.07059 to +0.10428) |

All six lower bounds were positive as required. All six differences were positive in each of runs 256-287. Leaving out one record at a time gave listed means of +0.03191 to +0.03334 for A and +0.08403 to +0.09117 for B. Counting every mark once gave +0.05615, +0.03268 and +0.08973 for T, A and B.

The choice of groups mattered for the size of the difference. A minus B was -0.05605 (-0.07062 to -0.04148), or -0.05598 (-0.07077 to -0.04120) after control. The effect of changing assignments went in opposite directions at the two rendering rates. Averaging the two fixed comparisons gave a rendering component of +0.06068. The remaining assignment component was -0.00444 (-0.01142 to +0.00253). Its uncertain average hides the interaction.

## Changing just the labels

We kept each rate's native pulse placements and fits and grouped the **same projections** again. Using the 10 Hz labels at both rates gave +0.02799 (net +0.02704). Using the 12.5 Hz labels at both rates gave +0.07371 (net +0.07486). All four intervals excluded zero.

Subtracting the average of these two differences from T gives +0.00539 (-0.00145 to +0.01223), or +0.00371 (-0.00536 to +0.01278) after control. This separately estimates the contribution from relabeling on the native placements. Its direction is unresolved. It is not an extra term in the rendering and assignment decomposition.

## Replay, counterexamples and limits

- Runs 160-191 reproduced all 12 published H and accuracy targets. The comment's contrast was +0.0544207 and +0.0573601 after control from rounded inputs. The unrounded calculation gave +0.0544207 and +0.0573600 to seven decimals. The exploratory fixed comparisons were +0.03390 and +0.07620. Run 178 went against the latter direction (-0.01472, net -0.01684).
- Each batch contains 32 independent simulated records. Within each record we averaged 16 relocations, two early placements and four linear or nearest training and test combinations. Each of 48 late blocks supplied two windows sharing 47 marks. Of 3,072 fresh windows, 10 lacked O under the 10 Hz assignment and 2,392 under the 12.5 Hz assignment. We kept them all. Every record contained both groups. We used individual paired two-sided 95% Monte Carlo t intervals across records, without simultaneous coverage. All noise and unrelated choice controls passed on all nine shifts. No ties, exclusions or changes to the decision rule.
- The sampling rate also changes the time spanned by five positions, pulse fractions, physical overlap, noise and fitted templates. This experiment cannot isolate any one of these or establish improved recognition, a caller or a listener response. [#4937](https://github.com/ivanbaluta/whales2human/blob/d2d1f35c73b355d8a60609fd6a13296365c9c41e/theories/current/pulse-weights.md) and [#4951](https://github.com/ivanbaluta/whales2human/blob/76e2e27fee2c966f214b46a5bf9e3d878937b97b/theories/current/pulse-phase.md) tested other ways to weight a read on different batches.
- Next test on fresh records with the same 10 Hz placements at both rates. Compare marks selected on both grids with those selected only at 10 Hz, using the same unselected marks as a reference. This tests whether the smaller set itself carries a larger rate difference without moving any pulses between groups during scoring.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No field data or downloads.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/rate-groups/test_rates.py
python3 -I experiments/rate-groups/compare_rates.py
```

Expect nine tests. Look for `#4931 replay and comment passed`, then under `Runs 256 through 287` look for `A keep 10 listed 0.0326584 0.0285075 0.0368093`, `B keep 12.5 listed 0.0887069 0.0717319 0.1056819` and `Primary supported`. Eight helper programs are unchanged from #4931.

A separate implementation regenerated both batches without importing the experiment programs. It projected each noisy read separately, checked fixed-scale differences against the clean signal and pooled both windows by explicit concatenation. Across 1,233,125,376 paired F minus G terms the maximum discrepancy was below 1.9e-14. Per-record H agreed within 1.1e-15 under both partitions and both counting rules. Vote totals and tie counts matched on all nine shifts.
