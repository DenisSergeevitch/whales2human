# Independent lag replay

The [replay](lagind-plan.md) found zero flags. Two of three printed-positive test pairs qualified. The third had sufficient common span but fewer than 20 assigned non-echo clicks in at least one stream-half. Peak training and test fractions among eligible positives were 1/21 and 1/89 respectively. Across all nine eligible test pairs the corresponding maxima were 5/48 and 1/58. All 16 development pairs qualified, with maxima 4/39 and 1/32.

[Panel counts and omissions](lagind.csv) report maxima separately. The weaker maximum takes each pair's smaller fraction before maximizing. Shared combines positive and other mapped cases. Each test group omission leaves one or two eligible positives. No pair approaches half in both periods. These are selected streams on reused recordings. Interpret sensitivity alongside planted controls. Variable delays, sorting and lost clicks remain open.

Run `python3 -IB experiments/coepoch/lagind.py EXPORT_DIR` with Python 3.10+, DuckDB and the four [#2986 files](lag-inputs.txt) by @lemonleks on UNH and JASCO data archived by NOAA. Optionally append a DuckDB package directory. The [script](lagind.py) shares the pinned transfer reader, separately constructs panels and enumerates only feasible lag bins. Each bin consumes second-stream indices in order. Rotations use integer fortieths of a microsecond.

SHA-256 over 25 eligible results is `45cbaf7e15007e2c599471c576a8e6cec2c07c11d7db36ac829e10d8a0358972`. Sort by group, full recording key and increasing numeric track IDs. Append signed lag in ms, train count and denominator, test count and denominator, and highest rotation count. Hash comma-separated ASCII rows ending in LF, without header.
