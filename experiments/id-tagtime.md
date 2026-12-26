# Post hoc control on the same twenty seconds

[Plan](id-tagtime-plan.md) · Local supplement to tagprefix 9db36540a.
The earlier result of six exact offers per channel combines two
changes. It picks a different set of seconds and changes the second
peak pair within those seconds. Both matter. Evidence that the exact
gap location is special remains weak under the cluster control.

## Holding time selection fixed

Reuse each channel's frozen top 20 by h_(k+2). The first pair
is always ranks 1 and 2. Compare ranks k+1 and k+2 to ranks 3 and
4, and to the mean over breakpoints b=2 through 11 using b+1 and
b+2. No best breakpoint was selected. Exact requires four distinct
unique nearest worksheet marks within 2 ms and two homogeneous
opposite Focal pairs. Unmatched, tied and nonmixed offers count
as misses.

|Channel|Leading four on own shortlist|Leading four on boundary shortlist|Observed k on boundary shortlist|Mean over 10 b|Mean over 9 other b|
|---|---:|---:|---:|---:|---:|
|1|0|2|6|2.10|1.67|
|2|1|3|6|2.30|1.89|

Changing seconds first while keeping leading ranks adds two successes
on each channel. Changing ranks next adds four and three. These
are path-dependent bookkeeping differences. In reverse order, using
k on the leading shortlist gives three successes per channel. On
20 uniformly sampled eligible seconds the expected number for k
is 1.50 and 1.65, for leading ranks 1.65 on both.

|Channel and stratum|Seconds|Observed k|Leading|Mean over 10 b|Wins / losses against leading|
|---|---:|---:|---:|---:|---:|
|1 k=2|4|2|2|0.7|0 / 0|
|1 k>2|16|4|0|1.4|4 / 0|
|2 k=2|3|2|2|0.6|0 / 0|
|2 k>2|17|4|1|1.7|4 / 1|

## Within-cluster control

Permute observed k among the retained seconds of each cluster
separately. Every distinct assignment of each multiset is equally
weighted. Compute the distribution of total hits by combining
cluster distributions. Repeat on k>2 alone. A full enumeration
verified all four distributions.

|Channel and stratum|Movable seconds|Observed|Mean shuffled|Assignments reaching observed or higher|
|---|---:|---:|---:|---:|
|1 all|19 / 20|6|3.86|1800 / 18900 (9.5%)|
|2 all|20 / 20|6|4.21|8640 / 100800 (8.6%)|
|1 k>2|11 / 16|4|2.86|180 / 630 (28.6%)|
|2 k>2|16 / 17|4|3.27|1080 / 2520 (42.9%)|

In cluster order 0, 1, 2, 3, 5 the observed/leading hits are
3/2, 1/0, 2/0, 0/0, 0/0 on channel one and 2/1, 1/1, 2/1,
0/0, 1/0 on channel two. Omitting any cluster without refilling
leaves a positive paired difference. Yet using the observed mix of
breakpoints gives more matches by chance than a uniform b. The
shortlist itself depends on k, so these fractions are descriptive
and cannot establish exchangeability. The channels share one day
on sw061b. Worksheet flags cannot verify sources or identity.

## Local replay

Use the [cleaned #3442 ranks](https://github.com/alitsvin/whales2human/blob/f00c3743b0765293e10a420016862ed5ecda1f53/experiments/id-taggrid-decisions.csv)
from [S07](../SOURCES.md#s07-wham-clips), the original
[S19A](../SOURCES.md#s19a-retagged-deployment) worksheet and the
local [tagprefix decisions](id-tagprefix-decisions.csv).
The scorer uses the [same reconstruction](id-tagprefix.md) to
recover click times and Focal flags in memory. It checks all three
input hashes and the observed match patterns for 133 eligible seconds
per channel. All 266 score rows and the exact permutation counts were
unchanged. Python 3.11 standard library only.

```sh
set -eu
d=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
a="$d/id-taggrid-decisions.csv"
b=../inputs/S19A/dswp-2014-2016-retagged-maor-2025.csv
curl -fsSL "$base/f00c3743b0765293e10a420016862ed5ecda1f53/experiments/id-taggrid-decisions.csv" -o "$a"
p=experiments/id-tagprefix-decisions.csv
python -IB experiments/id_tagtime.py "$a" "$b" "$p" | cmp - experiments/id-tagtime-results.txt
python -IB experiments/id_tagtime_check.py
git diff --exit-code -- experiments/id-tagtime-*.csv
```

[All scores](id-tagtime-scores.csv), [paired comparisons and omissions](id-tagtime-summary.csv),
[assignment counts](id-tagtime-permutations.csv), [expectations](id-tagtime-results.txt).
