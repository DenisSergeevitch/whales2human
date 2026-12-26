# The SAV refit changed the comparison with level but still missed the precision target

[Plan](id-bandcopy-adeonpeaks-plan.md) · [Code](id_bandcopy_adeonpeaks.py) · [Support](id-bandcopy-adeondays-peaks-coverage.csv) · [Counts](id-bandcopy-adeondays-peaks-counts.csv) · [Paired changes](id-bandcopy-adeondays-peaks-changes.csv) · [Equal budgets](id-bandcopy-adeondays-peaks-budget.csv) · [Cache hashes](id-bandcopy-adeondays-peaks-cache.csv)

Before any refit, both [T-1622 counts](id-peakquality-counts.txt) and the [equal-budget control](id-peakquality-rank.txt) reproduced exactly. The [T-3162 day mask](id-bandcopy-adeondays.md) removed only SAV509 on 17 April 2019, leaving 12 training dates, 266,299 of 284,475 peaks and 7,204 of 10,488 positives. Training normalization, class weights and coefficients were refit. Both tests retain the same BLE files, lag search, 0.5 gate and four-pick minimum. The two directions reuse recordings and have different eligible queries.

## What changed on transfer?

| Receiver | Filter | Recovered before → after, of 64 | Issued after | Hits / picks after | Precision |
|---|---|---:|---:|---:|---:|
| 705 | Raw | 31 → 31 | 47 | 319 / 380 | 83.95% |
| 705 | Level | 31 → 31 | 46 | 315 / 370 | 85.14% |
| 705 | Full | 30 → 31 | 46 | 315 / 366 | 86.07% |
| 384 | Raw | 40 → 40 | 51 | 364 / 432 | 84.26% |
| 384 | Level | 42 → 40 | 49 | 358 / 407 | 87.96% |
| 384 | Full | 41 → 41 | 50 | 351 / 398 | 88.19% |

In each direction the full model now satisfies the [comparison with level](id-peakquality-plan.md) by higher precision with at least as many recovered series. Both still miss 90% precision. AMAR705 gained one recovery on November 5. On AMAR384 the full model lost one on October 30 and gained one on October 31. Level lost one each on October 30 and November 2. At equal per-query pick budgets, level and full both recovered 31 series on 705 and 41 on 384. Full had one more correct pick in each direction (315 versus 314 of 366 and 350 versus 349 of 394). Separate clock-screen recovery remained 2/8 for each rule.

## Which errors can be counted?

On 705, two of 366 retained full-model picks matched a different supplied track within 1 ms after one-to-one target matching. The remaining 49 nonhits had no such match. On 384 there were zero other-track matches and 47 residual nonhits among 398 picks. The other-track counts stayed at two and zero respectively. Full-model issues falling short of four hits and 80% target purity stayed at 15 on 705 and nine on 384. Neither direction recovered a reversed series or issued on any of its 512 shifted windows.

The linked target must be present in the late receiving window. No open-set false assignment rate is measurable. A failed series or an unmatched peak can reflect timing and detection errors. All matches use inferred local tracks. No caller identity is established.

## Geometry and replay

Geometry alone and both screens together leave zero of 20 BLE pairs. All involve AMAR384 in flagged native-mast periods. No performance is estimated on those branches. Removing a training file cannot repair earlier pooled calibration.

Credit UNH and JASCO via [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90), the T-1060 reference pipeline and @lemonleks for the screens. Supply the original quality1622 and twoarrays NPZ directories under the input root. The program loads historical scripts from local Git revision 134c8a46e into a temporary directory, changing only the SAV manifest and its expected length for the refit. Python 3.11, NumPy, SciPy and SoundFile. No audio is opened.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_bandcopy_adeonpeaks.py ../inputs
```
