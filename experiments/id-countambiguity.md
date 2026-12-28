# The runner-up gap did not improve complete-time predictions

[Plan f025d75a1](id-countambiguity-plan.md) · [Per second](id-countambiguity-decisions.csv) ·
[Counts, date groups, omissions and weights](id-countambiguity-summary.csv) ·
[Training slopes](id-countambiguity-results.txt).

**The prediction failed in both transfer directions.** All 2,657
eligible [#2262](https://github.com/DenisSergeevitch/whales2human/pull/2262)
seconds had 13 positive peaks and a unique largest log height ratio
between consecutive ranks. Its rank k already predicts the count.
M is the largest log ratio and D its excess over the second largest.
The model adding D had higher Brier error than M alone even though
the standardized training slopes on D were positive (+.121 trained
on S04 and +.506 on Remote).

| Test | Full timing | Training fraction baseline | M | M + D | k alone | M + k | M + D + k |
|---|---:|---:|---:|---:|---:|---:|---:|
| Remote |603/1510|.28928|.20609|.20647|.22178|.18063|.17931|
| S04 |713/1147|.28462|.20304|.21886|.23635|.19689|.19825|

Lower Brier is better. Fit on all eligible seconds in the other
corpus. The target requires equal count and all sorted times within
2 ms. Neither features nor model fitting change the picks. The sample
already requires 1–12 worksheet marks. Results say nothing about
unmarked seconds, actual animal counts or identification.

## Sensitivity

Dropping one Remote date group at a time leaves M + D worse than
M alone in 22 of 23 cases. The single exception omits CETI23-203
and lowers Brier by just .0000495. On each S04 date, M + D raises
error by about .016. Both models beat the training fraction after
every omission. Some Remote groups are filename proxies. Filters
share boundary samples between adjacent seconds. Neither seconds
nor date omissions are independent replications.

Adding categorical **predicted** k to M lowered pooled error on both
panels. Adding D on top of that helped only on Remote. The comparison
is sensitive to weighting and the planned composition check fails.

| Weight | Remote M + k | Remote M + D + k | S04 M + k | S04 M + D + k |
|---|---:|---:|---:|---:|
| Equal file |.17721|.17823|.19311|.19636|
| Equal predicted k |.14801|.14793|.18042|.17789|
| Seconds excluding k=1 |.18302|.18112|.21363|.21395|

### Which predicted counts improved?

This is an after-the-fact observation on reused recordings.
**Predicted counts 2 and 4 were the only groups where adding D to
M + k reduced Brier error on both panels.** Remote improved at
2, 3 and 4. At 2 and 4 its scores fell from .23833 to .22789
and from .24193 to .23567 respectively. The table shows all eight
improving S04 groups. The largest S04 gain came at 2, the largest group.

| Predicted k on S04 | Seconds | M + k | M + D + k |
|---|---:|---:|---:|
| 2 | 218 | .23099 | .21472 |
| 4 | 162 | .23673 | .22831 |
| 7 | 36 | .28890 | .27700 |
| 8 | 29 | .15028 | .13959 |
| 9 | 17 | .24576 | .24319 |
| 10 | 13 | .09440 | .08478 |
| 11 | 15 | .12601 | .11292 |
| 12 | 12 | .07315 | .06898 |

The S04 losses at 1, 3, 5 and 6 outweighed those gains when each
second counted equally. At 5 alone, error rose by .0319 over 155
seconds. Giving each predicted count equal weight instead puts
more weight on the six small groups at 7–12 and reverses the
pooled comparison. Whether the gains at 2 and 4 recur needs a test
on new recordings. The planned comparison of M and M + D still failed.

## Replay

Credit Project CETI, DSWP and University of Haifa
[S62R](../SOURCES.md#s62r-remote-codas) and Gubnitsky et al.
[S04](../SOURCES.md#s04-may-recordings). Use the cleaned
[#2262 decisions from #3455](https://github.com/alitsvin/whales2human/blob/b3059b60fa736a8dd8c743c054b7a9c1ef67389d/experiments/id-gapcount-decisions.csv)
with SHA-256 `abbb160399c14906fe60c82d6bcd2fc6fc23a709527e87fde03051799bd38f57`.
The scorer recomputes k, M and D from peak heights and reads the
full-recovery outcome from gap_full. The check uses scalar log
differences, an independent BFGS fit and separate grouped averages
to verify all test probabilities and scores within 1e-7.
With the optional worksheet directory it also verifies the source
hashes and reconstructs all 2,657 outcomes in memory. All outcomes
matched and both result tables were unchanged.

Use Python 3.11, NumPy 2.3.5 and SciPy 1.17.1. The optional
worksheet check also needs xlrd 2.0.2 and the original Remote
and S04 worksheets under the paths in the repository manifests.

```bash
set -eo pipefail
tmp=$(mktemp -d)
table="$tmp/id-gapcount-decisions.csv"
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/b3059b60fa736a8dd8c743c054b7a9c1ef67389d/experiments/id-gapcount-decisions.csv" -o "$table"
python3 -IB experiments/id_countambiguity.py "$table" | cmp - experiments/id-countambiguity-results.txt
python3 -IB experiments/id_countambiguity_check.py "$table"
# Optional check against the originals
python3 -IB experiments/id_countambiguity_check.py "$table" ../inputs
git diff --exit-code -- 'experiments/id-countambiguity-*.csv'
```
