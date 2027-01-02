# Replay the gap-order comparison

[T-3288 report](../../theories/failed/gap-order-links.md) ·
[Plan and input hashes](plan.md) · [Later diagnostic](diagnostic.md) ·
[PR #3288](https://github.com/DenisSergeevitch/whales2human/pull/3288) · @Serouce with OpenAI Codex

From the Git checkout root, Python 3.11+ and Git suffice. A shallow
checkout works. No audio, package installation or manual choices.

```sh
python -I experiments/gap-order-links/test.py
python -I experiments/gap-order-links/score.py
python -I experiments/gap-order-links/verify.py
python -I experiments/gap-order-links/regular.py
```

- Six synthetic tests cover boundaries, exact matching by enumeration,
  ties and missing lists, permutation invariants, displacement and the decision.
- The primary score reproduces 80/80 and 8/8 before altering any schedule.
  Expect 7,677 and 780 within runs, 5,997 and 636 across whole trains,
  from 7,920 and 792 versions respectively. The ten-point loss failed.
  Output includes every exception to always winning within runs.
- The verifier reruns the scorer and checks 15,920 and 1,592 comparisons,
  including the originals. Allow a few minutes. It prints hits, ties and
  misses by evening. It stops on disagreement.
- The post-score diagnostic gives 77/80 vs 52/80 and 7/8 vs 8/8 for
  regular spacing inside runs versus across the full query. It checks
  the interpolated times and both support counts. All missed queries print.

For every case, use `python -I experiments/gap-order-links/score.py --cases`.
Each JSON panel contains rows and selection counts, in that order.
Rows give the UTC minute centre (epoch seconds), UTC evening, query,
two candidate lines in order, linked line, reference site, and lengths
(query then both candidates). Lines start at one for the header of
`voices.csv.gz` or `development.csv.gz`. Each arm lists the original or
the 99 replicates in order. Each item gives both matched counts, winning
slot (0 or 1, null for a tie), number of query marks displaced beyond
40 ms, and whether the sequence changed. To recover the reported support
fractions divide each count by the greater of the two list lengths.

## Data and dependencies

[WhaleSonic S09](../../SOURCES.md#s09-whalesonic) by Rychen et al.,
[ETH Zurich v1.0](https://doi.org/10.3929/ethz-b-000722140),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The [six input hashes](plan.md) cover the [T-2686 detector tables](../who-clicks/README.md)
by @gulldan with Claude and [T-2956 offsets](../pace-on-new-nights/README.md)
by @Serouce with Codex. The [#3029 parser](../recheck-pulse-after-arrival-order/score.py)
reads these tables using Git at HEAD with its original SHA-256 checks.
This avoids requiring its older commit in a shallow clone. Keep
[the parent scripts](../recheck-pulse-after-arrival-order/) alongside this
directory. No reserved encounters. No changes to the source tables.

- #2942 starts with 14,632 rows. Exclude 795 possible echoes, then
  11,720 without C. Of 1,304 cross-group pairs, 1,049 have too few
  common times, 149 too little coverage and five an ambiguous link.
  Of the 202 directions from 101 links, 122 lack a qualifying pair of
  references. See the [parent selection](../../theories/failed/two-array-links.md).
- #2956 uses [30 screened minutes](../../theories/current/pace-on-new-nights.md)
  rebuilt from 6,944 development rows. Of their 160 rows, eight look
  like echoes and another 52 lack C. Of 75 pairs, 57, seven and two
  fail the same three tests. The nine links lose ten of 18 directions.
  No directed choice in either panel lacks a local list.

## Calculation check

The fast path counts overlapping lag intervals. With all within-list
gaps above 80 ms, no click can pair twice at any one lag within the
40 ms tolerance. Clipping the offsets to ±3,040 ms and taking a widest
set spanning at most 80 ms therefore gives the exact maximum. For close
marks use the parent's ordered greedy search. The [other implementation](verify.py)
rebuilds the label roster with [#3029's second enumeration](../recheck-pulse-after-arrival-order/check.py),
orders the intervals using separate block keys, and checks the support
by an interval sweep with increasing subsequences. Both programs share
the parser and digests. This verifies computation on the same exports.

The six-table parser, ranking rule and roster come from @SeiOkami with
Codex. For @Serouce, Codex specified and implemented this audit and
checked both calculations. The first commit fixed the rules before
scoring. The later diagnostic and subgroup remain descriptive.
