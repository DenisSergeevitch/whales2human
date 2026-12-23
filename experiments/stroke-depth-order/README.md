# T-1266 · Replay the stroke and depth comparison

[Result](../../theories/failed/stroke-depth-order.md) · [Plan](plan.md)
· [PR #1266](https://github.com/DenisSergeevitch/whales2human/pull/1266)

## Inputs and commands

Download the two original minute summaries to one directory outside
the checkout. Use the names below. Both programs check SHA-256 before
reading either table with Python. No R code or manual event picks.

* [Manuscript_mtab_etab.Rd](https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd)
  from [S148M](../../SOURCES.md#s148m-norwegian-minute-records),
  Isojunno (2020), the 2005 and 3S field and annotation teams, CC BY 4.0.
  Use mtab row names, Tag_ID, Start_UTC, Session, depth_first, fl_rate
  and nBUZZ (positive count becomes one).
* [Supplementary_data.Rdata](https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata)
  from [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags),
  Wensveen et al. (2025) and the 3S-2019-OPS crews. Use mtab row
  names, ind, datetime, depth_first, fluken, BUZZ_pres and the
  fitBool_baseline mask. We checked the [variable mapping](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_code.R#L9-L16)
  against [Table 2](https://doi.org/10.1016/j.marpolbul.2025.117742).
  No separate repository license confirmed.
  Link only. Keep inputs and case output outside the repository.

From the root with Python 3.11.1, set `D` to that directory. Install
these packages in an isolated environment.

```sh
python3 -m pip install numpy==2.2.6 pandas==2.3.3 rdata==1.1.0
python3 -I experiments/stroke-depth-order/score.py "$D" --details > "$D/order.csv"
python3 -I experiments/stroke-depth-order/check.py "$D" --compare "$D/order.csv"
```

The first command after installation prints the report on stderr and
the nominal test cases on stdout. Omit `--details` for just the report.
The checker can warn about POSIXct and POSIXt. It reads numeric seconds
and both programs require exact 60-second steps on a 0.1-second grid.

Expect 1,743 training cases, 799/2,690 test events, H/C/F losses
.618168800, .629191115, .629192366, **Retire the update**, and
134/440 disagreements on 248. Expect `matched 2690` with maximum
probability difference below 1e−8. In the CSV, `ar` and `br` are R
row names for A's cue minute and B's first target minute. Filter
`miss_F = 1` for all misses or `miss_F != miss_C` for all nine changed
decisions. Positive `stroke` or `depth` means more strokes or greater
absolute depth change in minute two. `pre` precedes A's cue minute,
`prior` ends at B's forecast boundary.

## Selection and calculation

The [plan](plan.md) and [coverage table and digests](../buzz-interval-plan.md#freeze-the-recordings)
fix development and test assignments. We reused the field assignments
of [179](../../theories/failed/repeated-buzz.md) via
[S95T](../../SOURCES.md#s95t-norway-deployment-clocks) and
[S101T](../../SOURCES.md#s101t-paired-tag-times) and the
[S164F double deployment check](../../SOURCES.md#s164f-double-deployments).
For the instrument check only, 248a spans Sep 5 05:35–15:46 and 248b
Sep 5 06:24–Sep 6 06:49 UTC in 2019, rounded down to minutes.
The common grid ends on Sep 5. No double deployment enters a fit
or two-whale score.

Apply the exclusions from left to right. The first column counts all
B boundaries. The two follow-up columns count missing target coverage
or loss of period eligibility after the forecast, split by A's flag.

| Group | All | B history or period | <100 m | A clock or history | Lost X=1 | Lost X=0 | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fit 199 | 3,110 | 498 | 1,357 | 193 | 0 | 2 | 1,060 |
| Fit 182 | 1,951 | 1,398 | 271 | 1 | 0 | 0 | 281 |
| Fit 186 | 1,834 | 1,023 | 198 | 208 | 0 | 3 | 402 |
| Test 241 | 2,660 | 628 | 751 | 65 | 4 | 10 | 1,202 |
| Test 244/245 | 2,848 | 535 | 781 | 1,098 | 2 | 6 | 426 |
| Test 255 | 1,551 | 249 | 429 | 178 | 0 | 2 | 693 |
| Test 259 | 1,715 | 384 | 398 | 562 | 0 | 2 | 369 |

[score.py](score.py) takes B boundaries first. For every issue it
truncates both series after the last available observation and checks
that the features, cue and earlier labels agree. It uses
[179's](../repeated_buzz.py) five-minute histories and ridge logistic
regression, centering and scaling on training windows only. The
intercept is unpenalized and each standardized slope has penalty
`10 × slope² / 2` added to summed log loss. H has 11 inputs, C and q
have 22 each. The slope column is the derivative of loss at zero
cue weight, `(C − Y) × (X − q)`. The timing control rotates flags in
order among eligible rows for each B and table hour, including a
possible zero shift. It can bridge holes in coverage.

[check.py](check.py) independently reads the source files, starts
from A boundaries, compares minutes by inequalities and uses augmented
least squares for the logistic fits. It multiplies odds directly.
It verifies all nominal keys, flags and predictions and recounts the
instrument comparison. It does not replay the shifts or rotations.

## Decision record

1. [8d3b89a66](https://github.com/storozhukkk/whales2human/commit/8d3b89a66cc8ce7fc88c9f78769b3d493167ba2f)
   froze the exploratory test before scoring. All dates are spent.
2. `900cef7bd` produced a saving of −.000001251 and two pair wins.
   The forecast failed the .001, three-pair and B-only comparisons.
   A separate Codex agent implemented `d8b426077` from the plan
   without the scorer. The 2,690 cases matched, maximum probability
   difference 2.92 × 10⁻¹³. This verifies the computation on the same data.
3. After seeing the failure, `c7dd8a326` printed the gain bound implied
   by the planned slope and checked the instrument disagreements without
   ties and on disjoint grids. The case CSV stayed byte-identical.
   No thresholds, comparisons or forecast parameters changed.
