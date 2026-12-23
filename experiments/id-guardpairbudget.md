# No earlier-gallery second can support two disjoint reference quartets

[Plan](id-guardpairbudget-plan.md) · [Support](id-guardpairbudget-support.csv) · [Code](id_guardpairbudget.py)

Stop before predicting. Of 257 complete S07 seconds, 63 contain
exactly two catalogue labels. Both labels have earlier enrolment
in 32. None of those 32 contains four clean marks of each label
even before peak selection. Two separate 2+2 assignments therefore
cannot both be verified against disjoint clean references here.

| Pool | One 2+2 | One 4+2 in either order | Two disjoint 2+2 |
|---|---:|---:|---:|
| Wide 13 |13|5|0|
| Wide 13 plus rank 14 |13|5|0|
| Wide 13 plus guardreview short offer |13|5|0|
| Narrow 13 |18|8|0|
| All clean marks |21|10|0|

Counts refer to earlier-gallery seconds with hindsight selection
and no loss to cut boundaries. The five 4+2 cases with guardreview
span February 3 (four) and February 7 (one). That weaker check
would reuse evidence. Removing the earlier-gallery condition
leaves only three 4+4 opportunities before detection, components
64, 98 and 100 on January 23. Only 64:1 survives either top 13.
These are upper bounds for fully supported verification.
An algorithm can still agree on two assignments involving
unmarked events, with no way to validate their membership here.

Unlike #2179's overlapping deletions and splitagreement's shared
inputs, the proposed veto requires new marks on both sides.
Namecomb varied marks under supplied names. This audit never
evaluated a prediction or changed a threshold.

A different control could ask whether allowing a single catalogue
label for all four peaks reduces invented second labels on the
one-label S07 seconds. Compare a one-label versus distinct-label
cost at matched issuance against the two-label margin, using only
earlier days to calibrate. First audit the overlap with existing
one-row split controls and count usable two-label dates. Better
direct evidence for disjoint confirmation would require new
annotated paired recordings with four isolated marks per label
and enrolment on earlier dates.

## Replay

Run after [guardreview](id-guardreview.md) using Python 3.11.
The earlier tables come from #2144, #2303 and #2296.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$tmp/id-sharedmarks-anchors.csv"
curl -fsSL "$base/17c2129dd2a442cdb48f44c38c1df6c7f828df88/experiments/id-nameguard-marks.csv" -o "$tmp/id-nameguard-marks.csv"
curl -fsSL "$base/7eec8b9a7271ecbbabbf53e8c1600e4131c33bc6/experiments/id-namedaypool-decisions.csv" -o "$tmp/id-namedaypool-decisions.csv"
python3 -IB experiments/id_guardpairbudget.py "$tmp"
git diff --exit-code -- experiments/id-guardpairbudget-support.csv
```
