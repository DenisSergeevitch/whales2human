# Distinct date codes still share click times

[Plan](id-clockdates-plan.md) · [Code](id_clockdates.py) · [Roster](id-clockdates-pairs.csv) · [Selection counts](id-clockdates.csv) · [Overlap](id-clockdates-overlap.csv)

**Pair 27 uses sw19_243a as X and pair 37 uses sw19_241a as Y.**
These two lists share exactly 60,399 elapsed seconds values out of
135,228 on the smaller list (44.66%). That is the largest exact
fraction of the smaller set across all 11,175 tag comparisons.
[@sergey-nechaev's #2964 audit](buzz-marks/README.md#the-click-lists-of-s429c)
reports 91% with a 2 ms allowance and identifies sw19_243a as suspect.
None of the 150 distinct tag codes has a complete sorted unique time
list identical to another. Whole-list equality alone misses this problem.

The [frozen transfer](id-clocktransfer-plan.md) includes all 40 pairs.
Retain that replay and show sensitivity without pair 27 and without
both 27 and 37, keeping other seeds and partners unchanged. Independence
across the original 40 cannot be assumed.

## Selection audit

Parsing 7,559,858 rows removed 10,425 repeated within-tag timestamps.
The only rejected code was sw16_134ad. The [fault ledger](../tools/known-faults.csv)
distinguishes this Dominica code from Norway's sw16_134a. Neither enters
the final roster. A nominal calendar day alone cannot identify a site.
Of 149 valid codes, 25 were masked by earlier or adjacent dates and
five more fell below 3,000 unique times. There were 119 eligible codes
on 92 dates. Twenty-one dates had multiple eligible tags, none across
prefixes. Picking the first per day and skipping adjacent dates left
81 tags. The SHA-256 order dropped sw02_248a last. The 80 used codes
had 80 distinct dates with no masked or adjacent dates. These are
calendar proxies, without verified absolute times or animal identities.
Equal elapsed times can also arise by coincidence. In the overlap CSV
each scope gives its maximum fractional overlap and total number of
identical pairs. Other means at least one unused tag.

## Replay

Credit Tiago A. Marques and the original tag teams including DSWP for
[S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Keep the
pinned clall.txt local. Run with standard Python and no matcher inputs.

```sh
python3 -IB experiments/id_clockdates.py "$INPUTS"
```

The pair CSV SHA-256 is `7cd920bf7de046beb4ab52a21502ca2507cc4e37e4ba1ce9138c465db9aabed9`.
