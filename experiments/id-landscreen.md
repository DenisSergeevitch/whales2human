# Possible reflected paths within AMAR705

[Plan](id-landscreen-plan.md) · [Code](id_landscreen.py) · [Daily counts](id-landscreen.csv)

In 102 [BLE queries](id-landroster.md) the first 30 seconds supplied 548 AMAR705 groups and 1,676 unordered pairs. Of these, 244 passed the central angle and positive-sum requirements. **98 directed edges in 51 queries** also passed the within-recorder timing and delay checks. Shifting the higher series by +10 or −10 seconds modulo 30 yielded zero edges either way. Removing any one date left at least 55 original edges. November 2 accounted for 43, and six of eight dates had at least one.

The 98 edges connected 97 distinct lower groups to 97 distinct higher groups counted within queries. One lower group led to two higher groups and one higher group had two lower candidates. None occurred in both roles. We kept every edge. The CSV counts lower and higher endpoints separately and uses `both` for their intersection.

The edge rule combines [#3618](https://github.com/DenisSergeevitch/whales2human/pull/3618) geometry with [#3139 timing](id_bandnull_approach.py) on AMAR705 alone. Earlier cross-recorder matching selected the query windows. No AMAR384 times, lag estimates or rankings enter individual edge decisions. The two shifts test timing coincidence under fixed rotations. They do not prove which path was direct or reflected. The same [ADEON recordings](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and echo-derived tilt were used in earlier work. No source identity follows.

## Replay

Follow [roster instructions and credits](id-landroster.md#replay) for Python 3.11, DuckDB 1.2.2 and NumPy 2.3.5. Run `python3 -B experiments/id_landscreen.py "$INPUTS"`. The script verifies the four source tables, normalized roster digest and reconstructed AMAR705 directions. It writes daily counts beside the script and `screen.json` in the input directory. This local intermediate keeps every query key and zero-based lower-to-higher edges for original and shifted times. Its SHA-256 here was `2c32f3b9f570cba56b1826ddec85a2e0af39c30dcb25f537031a3b61a309bec8`.

A separate local geometry check used wrapped azimuth differences in a horizontal basis and the secant difference divided by the tangent sum. With the same timing helper it reproduced all 306 edge lists including empty ones.
