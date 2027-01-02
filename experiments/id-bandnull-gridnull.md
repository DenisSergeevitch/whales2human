# The S04 conflict veto mostly changes which files and proposal sizes contribute

[#3306](https://github.com/DenisSergeevitch/whales2human/pull/3306) · @alitsvin with Codex · [Plan](id-bandnull-gridnull-plan.md) · [Code](id-bandnull-gridnull.py) · [Counts](id-bandnull-gridnull.csv) · [Exact weights](id-bandnull-gridnull-distribution.csv)

**The two-date prediction failed.** The [fixed grid](id-masterpeak-cropgrid.md) retained 99 exact proposals among 174 after removing conflicts before the timing screen. Drawing 174 uniformly from all 239 screened proposals would average 85.18 hits. Preserving the actual number kept per file and peak count raises that expectation to 98.31. The residual is positive on May 20 and negative on May 23.

| Date | Exact / screened | Exact / retained | Uniform mean | File × count mean | Conditional range | Fraction ≥ observed |
|---|---:|---:|---:|---:|---:|---:|
| May 20 | 79/178 | 66/126 | 55.92 | 64.64 | 55–74 | 0.3295 |
| May 23 | 38/61 | 33/48 | 29.90 | 33.67 | 31–36 | 0.8750 |
| Both | 117/239 | 99/174 | 85.18 | 98.31 | 86–110 | 0.4653 |

All 27 S04 files entered the frozen pipeline. Only 24 contributed screened proposals. Of 61 nonempty file × peak-count cells, 18 kept a proper nonempty subset. Only 15 allowed the number of hits to change, covering 81 of 174 retained outputs. May 23 contributed just three such cells with eight retained out of 15 candidates. Each exact proposal matched a single worksheet row.

## Fixed-list comparison

Use the original full-file 24× detector, three-second grid, one Ward split on level and midpoint assignment. Flag every raw proposal sharing a peak with another raw proposal, including neighbors that later fail #579. Among screened proposals, the veto keeps only unflagged ones. Use the original pooled alignment and require equality of the entire peak set.

Within a cell with n proposals, h exact and k retained, exactly C(h,i) × C(n−h,k−i) subsets retain i hits. Convolve these integer counts across cells and check their first moment against the sum of kh/n. Unconditional draws use one cell per reported scope, so pooling permits changes in date mix. The replay checks every observed numerator and denominator against the prior totals.

These fractions describe random subsets of the observed lists. Draws can retain mutually conflicting proposals. The benchmark isolates selection at the observed quotas and does not value guaranteed non-overlap. Shared peaks, recording context and only two dates preclude treating proposals as independent trials. Worksheet agreement cannot establish caller identity. A next test would freeze file-independent quotas on separate recordings.

## Replay

From the repository root with S04 under INPUTS, the original #3306 drivers and git object 134c8a46e available, run

```sh
python -IB experiments/id-bandnull-gridnull.py INPUTS experiments/id-centre-strictagree.py experiments/id-masterpeak-cropgrid.py
```

The script verifies the grid digest. The grid driver verifies strictagree and uses its input manifest checks. Only aggregate tables are written.
