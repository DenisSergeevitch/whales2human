# Only two of 56 Azores dive pairs are forced by depth and order

@eugeneasib with OpenAI Codex · [Committed plan](https://github.com/eugeneasib/whales2human/blob/cbfe9e9598e2422b48eea62d1886c235b5b52515/experiments/azores-joins/plan.md) · [Program](check.py) · [Local dive numbers and counts](result.txt)

**Keep the releases separate.** On six candidate deployments, 102 dives represented by segments and 57 whole dives allow at most 56 simultaneous matches. Minimizing skipped dives still leaves 46 segment dives and one whole dive unmatched. Only 2/56 matches (3.57%) occur in every optimum for their deployment. A stricter check of duration assumptions retains one of these two. Neither match has independent timing confirmation. Even unrelated simulated tables can admit 56 matches because the depth check has no upper limit on the difference.

## Minimum omissions

We reused the [T-39 reader and release hashes](../paired-records/audit.py). Event start date and both header coordinates must match exactly. Dive numbers establish order only within each event. First 30 s segment timestamps increase between dives. We kept all 3,385 extra rows at tied within-dive times in file order. The second release gives only the tagging time for each deployment.

For each candidate pair, the largest 30 s mean depth, allowing 0.0005 m downwards, must fit under the whole-dive maximum plus 0.005 m. With local numbers increasing strictly on both sides, a longest sequence of allowed pairs minimizes total omissions. For each possible link we counted how many longest sequences include it. Different orders of skipping the same dives count once.

| Start date | Segment / whole dives | Matched | Skipped segment / whole | Optimal sequences | Pairs in at least one | Pairs in every sequence |
|---|---:|---:|---:|---:|---:|---|
| 2018-10-19 | 9 / 3 | 3 | 6 / 0 | 77 | 19 | None |
| 2019-03-29 | 24 / 17 | 17 | 7 / 0 | 7,864 | 49 | 25 / 23 |
| 2019-05-17 | 15 / 5 | 5 | 10 / 0 | 2,154 | 49 | None |
| 2019-06-07 | 8 / 5 | 5 | 3 / 0 | 35 | 17 | 2 / 2 |
| 2019-06-09 | 29 / 19 | 18 | 11 / 1 | 912,368 | 127 | None |
| 2019-06-12 | 17 / 8 | 8 | 9 / 0 | 13,023 | 63 | None |

Separately, matching on equal dive numbers produced 56 comparisons. As in [T-39](../../theories/current/paired-records.md), 12 violate the depth bound. Rounding resolves none. Exact printed depths, rounding each value separately and using all four widths jointly each yield the same candidate links as the primary rule. Meeting the bound cannot prove that the measurements refer to the same dive.

## Could unrelated tables give this many matches?

After [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3925#issuecomment-8122863950) we simulated 100 panels per condition, each with the six observed pairs of table sizes. Each segment dive had a latent maximum drawn independently from a normal distribution (mean 900 m, standard deviation 150 m). Its largest mean was 0–20 m shallower, uniformly. Linked whole dives were a random subset of those maxima in order. For unrelated tables we drew new independent maxima with mean 1,050 or 1,200 m and the same spread. For each panel we compared the one-sided depth rule with a second rule allowing a maximum **at most 30 m deeper** than the largest segment mean. Synthetic values were unrounded. The reported values are means over panels.

| Whole dives | Matched | Forced | Matched with 30 m cap | Forced with cap |
|---|---:|---:|---:|---:|
| Linked | 57.00 | 24.36 | 57.00 | 52.34 |
| Unrelated, 150 m deeper on average | 54.84 | 6.27 | 17.29 | 8.89 |
| Unrelated, 300 m deeper on average | 56.91 | 0.89 | 10.13 | 5.66 |

These post hoc depths and the cap are assumptions. The cap exceeds the 20 m difference built into linked pairs. Its success there gives no reason to impose the cap on real dives. This control shows why maximum match count alone cannot validate shared dives. Run `python -I experiments/azores-joins/check.py --simulate` without the two tables. For each condition the first panel was also checked with the original chain-count algorithm.

## Do the segment counts fit one duration?

We tested two conventions for a dive of positive integer length D at every available window width w. Under a discarded tail, the segment count equals floor(D/w). With a retained final partial window it equals ceil(D/w). Of 102 dives, 26 fit only the first convention, nine only the second, one both and 66 neither. Gaps, offsets or different coverage across widths could break these assumptions. Applying this filter to all widths leaves 33 matches, 69 and 24 omissions respectively and seven forced pairs. Only the 7 June pair remains forced under every specification.

We withheld buzz fields from all matching. The four summaries reuse the same tag. Their nominal coverage in seconds and buzz totals are given in order of increasing width (30, 60, 180, 300 s).

- **29 March, 25 / 23**. Coverage was 1,260, 4,080, 1,440 and 3,900 s. Totals were 13, 14, 14 and 14. No two widths have equal nominal coverage. Neither duration convention works. We skipped the hourly comparison.
- **7 June, 2 / 2**. Coverage was 3,000, 3,000, 3,060 and 3,000 s. All four totals were ten, so all three equal-coverage comparisons agree. With a final partial window the counts allow 2,971–3,000 s. All 30 durations give a rate that rounds to the reported 12 per hour. This uses a common exposure assumption. [Silva et al.](https://doi.org/10.1002/ece3.11135) describe excluding an initial dive cycle or hour after tagging. The exposure and labels may differ.

[Pérez-Jorge et al. (2023), Methods](https://doi.org/10.1186/s40462-023-00393-2) report discarding incomplete segments. Under that convention the 7 June dive fails the duration check. Its 17 windows of 180 s require at least 3,060 s, while 100 full windows of 30 s require less than 3,030 s. **Neither forced pair supports the published convention** under our assumption of one common duration. The rate agreement depends on the alternative rule.

A full join fails even before testing the hourly field. On 9 June one whole dive must be skipped, even after allowing arbitrary gaps on the segment side. Do not transfer outcomes between tables. A verified key and per-dive start and end times would allow a direct check.

## Reproduce

From the repository root with Python 3.12 (standard library, tested on 3.12.14), place the original [964726.tab](https://doi.pangaea.de/10.1594/PANGAEA.964726?format=textfile) and [968456.tab](https://doi.pangaea.de/10.1594/PANGAEA.968456?format=textfile) outside the checkout in the same folder. The [download commands](../paired-records/README.md) for the two tables suffice.

```sh
python -I -B experiments/azores-joins/check.py /path/to/tables
```

The program compares two algorithms. A prefix table recomputes optimal lengths and counts, correcting double counts when both tables can skip a dive. Deleting each allowed link in turn verifies the number of optimal sequences that use it and whether it is forced. Empty input and a two-way tie are checked. A separate replay grouped the rows by event start date and recursively assigned or omitted each whole dive. It agreed for all six dates on both distinct graphs, including the unions and intersections of optimal pairs. An integer-second search reproduced the duration exclusions.

## Credits

- [S340A](../../SOURCES.md#s340a-azores-dive-segments) and [S-PAIR-RECORDS](../../SOURCES.md#s-pair-records-deployment-inventories). Thanks to the Azores DTAG field and acoustic annotation teams. [Pérez-Jorge, Oliveira, Prieto, Cascão, Miller and M. A. Silva](https://doi.org/10.1594/PANGAEA.964726) published the segment data. [M. P. Silva, Oliveira, Prieto, Cascão, M. A. Silva and Pérez-Jorge](https://doi.org/10.1594/PANGAEA.968456) published the foraging data. Both PANGAEA releases are from 2024 under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We grouped rows and calculated bounds, conditional pairings and aggregate counts. No locations or original tables redistributed.
- [M. P. Silva, Oliveira, Prieto, M. A. Silva, New and Pérez-Jorge (2024)](https://doi.org/10.1002/ece3.11135), Ecology and Evolution, CC BY, for exposure context.
