# Prefix alignment disagrees less often but retrieves fewer catalogue partners

The [planned comparison](id-bandcopy-pathcandidate-plan.md) **failed**. Among 452 eligible queries, maximum alignment support selected the catalogue partner 344 times, disagreed five times and withheld 103 ties. The count and duration rule selected 394 catalogue partners and disagreed 58 times. **On the 349 jointly answered queries** alignment won 17 head-to-head disagreements and lost two. Both matched 327 and both disagreed on three. The common-query comparison conditions on the alignment rule choosing to answer.

## Same supplied bout, no absolute clock

Each cell under a method gives catalogue matches / choices issued. Uniform expectation sums the reciprocal of the usable roster size on just the alignment rule's issued queries.

| Date | Eligible / linked | Alignment | Ties | Uniform expectation | Count then duration |
|---|---:|---:|---:|---:|---:|
| April 29, 2014 |92/94|71/72|20|6.67|89/92|
| March 19, 2015 |26/27|21/21|5|4.09|26/26|
| March 31, 2015 |254/254|196/200|54|15.64|213/254|
| April 1, 2015 |70/70|49/49|21|5.70|56/70|
| May 12, 2016 |10/10|7/7|3|1.57|10/10|
| Total |452/455|344/349|103|33.68|394/452|
| Without March 31 |198/201|148/149|49|18.04|181/198|

Uniform expectation across all 452 choices was 41.37. Requiring at least one other B row with alignment support of two or more left 413 queries. Alignment matched 305/310 issued versus 357/413 for the baseline. In a post-score tie audit the catalogue row shared first place in 99 of 103 ties. No tie was resolved with withheld clicks.

For [2678/2748](id-bandcopy-pathcandidate-example.csv), the three-mark A prefix and four-mark B prefix reached three matches. This uniquely topped 23 candidates. The count and duration rule chose another row. This is compatible with the earlier [alignment sensitivity](id-masterpeak-pathshift.md) and does not verify the physical correspondence.

## Selection and implementation

Use the 455 links unique at both endpoints within tag pair, lexicographically orient tags, and take every B row with the supplied partner's Tag, REC and Bout. Of 8,437 roster slots across queries, 42 have fewer than two marks after removal. Repeated slots count each appearance. Two linked pairs have both prefixes too short and one other query lacks a competitor. No needed prefix interval is invalid. Catalogue membership does not filter candidates.

Remove the last two original marks on each side and accumulate only the retained positive intervals from zero. For each distinct lag as a possible minimum, allow a 2 ms inclusive range. Match in order, skipping the earlier incompatible mark. Taking the first compatible pair preserves the largest possible count because replacing the first pair of an optimum with it leaves the later indices available. Check each potentially improving window by a longest strictly increasing subsequence on candidate pairs, sorting equal left indices by descending right index. Only a unique best row with at least two matches issues. The baseline minimizes absolute differences first in prefix length and then in prefix duration.

**Selection leakage is substantial.** The [#3074 catalogue](https://github.com/lemonleks/whales2human/blob/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.md) uses aligned clocks and full timing evidence, including clicks removed here. It requires three or more aligned clicks covering at least 60% of the shorter row with lag spread within 5 ms. The query inventory and the correct bout are given. Repeated rows and overlapping candidate sets preclude independent trials. These results concern retrieval of catalogue links. An independently paired set would be required to test physical attribution.

[Code](id-bandcopy-pathcandidate.py) · [Support](id-bandcopy-pathcandidate-support.csv) · [Results and controls](id-bandcopy-pathcandidate.csv). Run `python -IB experiments/id-bandcopy-pathcandidate.py ../inputs` using [the pinned inputs](id-bandcopy-pathorder.md). Exploratory [#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) analysis for @alitsvin with Codex, Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale Project observations and @lemonleks' pairing catalogue. No input tables redistributed.
