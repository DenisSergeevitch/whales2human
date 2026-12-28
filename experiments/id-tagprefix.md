# Ranking the first two peaks after the gap helps a short review list

[Plan](id-tagprefix-plan.md) · [Frozen proposals](id-tagprefix-budget.csv) · [Decisions](id-tagprefix-decisions.csv) · [All omissions](id-tagprefix-summary.csv)

**The full directional test failed.** Using the first two peaks after
the height drop gave 10 and 11 exact sets against 11 and 11 for the
leading four. At the single prespecified budget of 20, ranking the
boundary offers by their weaker additional height retained six exact
sets on each channel. Random selection expects 1.50 and 1.65. Four
of the six successes are the same seconds on both channels. The
remaining 14 proposals per channel lack support for this grouping.

## Rules and accounting

In 139 tag seconds from #2280 with 1–12 entries, 133 on each channel
had k between 2 and 11 inclusive. Use ranks 1 and 2 as one group
and the indicated additional pair as the other. The top 20 for each
rule are ordered by the last selected rank's absolute height. No
worksheet access at selection. A match requires a unique nearest
mark within 240 native samples (2 ms). Exact sets require four
distinct matches with the first two and last two each homogeneous
and opposite by Focal flag. The 52 seconds with two available marks
per role included 50 meeting k eligibility on each channel.

|Channel|Additional ranks|Issued|Balanced|Exact|Expected exact|Unmatched peaks|Tied peaks|
|---|---|---:|---:|---:|---:|---:|---:|
|1|k+1, k+2|133|10|10|10|239|2|
|1|3, 4|133|13|11|11|72|3|
|1|12, 13|133|1|1|1|264|2|
|2|k+1, k+2|133|11|11|11|238|2|
|2|3, 4|133|12|11|11|73|3|
|2|12, 13|133|0|0|0|268|2|
|1|k+1, k+2|20|6|6|1.50|24|0|
|1|3, 4|20|0|0|1.65|0|0|
|1|12, 13|20|1|1|0.15|35|0|
|2|k+1, k+2|20|6|6|1.65|23|0|
|2|3, 4|20|1|1|1.65|0|0|
|2|12, 13|20|0|0|0|36|0|

There are six refusals at full issuance and 119 at 20. Both boundary
shortlists contain five nonmixed seconds. Nine and eight mixed offers
respectively lack a unique match for every peak. One more on channel
two is unbalanced. Four and five exact offers were left out. All six
retained successes per channel had Focal 1 on the first two peaks.
When k=2 the boundary proposal itself equals the leading four.
This occurred in two of six retained successes on each channel.

After dropping clusters 0, 1, 2, 3 and 5 and reranking, channel one
retained 3, 6, 5, 6 and 8 exact boundary offers and channel two
4, 7, 6, 7 and 8. Each exceeded the corresponding exact random
expectation (20 times the eligible exact proportion). This is a
descriptive enrichment on a reused deployment. The flags can
reflect level and annotation choices, and earlier experiments already
used this day. No claim of independent channels, source or identity.

## Reproduce

Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips) and
Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment)
provide the recording and annotation sources respectively.
Use the [cleaned peak grid from #3442](https://github.com/alitsvin/whales2human/blob/f00c3743b0765293e10a420016862ed5ecda1f53/experiments/id-taggrid.md)
and the original S19A file listed in [the manifest](stereo-caller-label.sha256).
The script checks SHA-256 for the grid, frozen choices and S19A
(`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`).

Freeze proposals before opening S19A. For sw061b, start at TsTo
and add up to 40 successive positive ICIs, stopping at nClicks or
the first missing or nonpositive interval. Round each cumulative
time to the nearest 120 kHz sample, then split it into whole seconds
and offsets. Order by offset within seconds, preserving worksheet
order on ties. Use Focal only in seconds with both flags.
The scorer and check share this in-memory reconstruction. The output
patterns describe matches in peak rank order. Original click offsets
and worksheet flag arrays stay local. The check independently uses
matrix distances and stable sorting for all 36 groups. All 3,990
decisions were unchanged. Use Python 3.11.6 with NumPy 2.3.5.

```sh
set -eu
d=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
a="$d/id-taggrid-decisions.csv"
b=../inputs/S19A/dswp-2014-2016-retagged-maor-2025.csv
curl -fsSL "$base/f00c3743b0765293e10a420016862ed5ecda1f53/experiments/id-taggrid-decisions.csv" -o "$a"
python -IB experiments/id_tagprefix_freeze.py "$a"
python -IB experiments/id_tagprefix.py "$a" "$b"
python -IB experiments/id_tagprefix_check.py "$a" "$b"
git diff --exit-code -- experiments/id-tagprefix-*.csv
```

## Selection versus cutoff

The [post hoc comparison](id-tagtime.md) held the 20 seconds fixed.
Using the first four peaks on that shortlist gave two and three
exact groups instead of zero and one on their own lists. The observed
cutoff gave six on each channel. [Within-cluster permutations](id-tagtime-permutations.csv)
gave means of 3.86 and 4.21. Selection itself depended on the cutoff,
so this comparison cannot isolate a causal effect.
