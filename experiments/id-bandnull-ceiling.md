# Reference counts cap the calibrated subset at three dates

All **46 losses among 50 calibrated omissions** occurred before edge clipping. Zero were lost to clipping. These are repeated omissions of partner buoys within 17 blocks on five dates. The original four eligible omissions covered two blocks and two dates.

In 30 losses no possible early pair has five late clicks per label. In 16 losses at least one other early pair clears the count gate. Within these 50 omissions the most optimistic ceiling is therefore **20 omissions in seven blocks on three dates**, still below the six-date requirement. It adds at most one date, January 11. One block on December 29 already has an eligible omission, so its two other omissions cannot add a block.

| Date | Calibrated omissions | Actual eligible | Losses with a count-qualified alternative | Blocks at ceiling / calibrated |
|---|---:|---:|---:|---:|
| 2023-12-11 |3|0|0|0/1|
| 2023-12-19 |12|3|3|2/4|
| 2023-12-29 |18|1|8|3/6|
| 2024-01-01 |6|0|0|0/2|
| 2024-01-11 |11|0|5|2/4|

Of the 46 failures, nine necessarily have both labels below five late clicks. Exactly one label fails in 23, and either pattern is compatible with the remaining 14. Among four blocks with a unique early pair (12 omissions), the failing member has no late marks in nine omissions and one to four in three. Missing labels could reflect track splitting, filtering or detection loss. They do not establish that a source stopped clicking.

[Plan](id-bandnull-ceiling-plan.md) · [Code](id_bandnull_ceiling.py) · [Counts](id-bandnull-ceiling.csv). The [frozen omission table](id-bandnull-buoy.csv) supplies calibration and edge statuses. The new calculation reads only the reference shards of @rskvazh's #2110 derived [WhaleSonic S09](https://doi.org/10.3929/ethz-b-000722140) data, Rychen et al., ETH Zürich, CC BY 4.0. [#3032](https://github.com/DenisSergeevitch/whales2human/pull/3032) evaluates the selected pair. Here pairs0, pairs1 and pairs2 count all unordered pairs with five early clicks per member by how many members retain five late marks. They count pairs once per block. The ceiling ignores alternative offset feasibility and possible edge losses. No substitute was selected or scored, and no partner detections were opened.

Run with Python 3 and local Git object 134c8a46e.

```sh
python3 -IB experiments/id_bandnull_ceiling.py
git diff --exit-code -- experiments/id-bandnull-ceiling.csv
```
