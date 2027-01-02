# Replay the LISTEN clock audit

[Question and result](../../theories/current/turn-forecast.md#recovering-clicks-without-the-row-links)
· [Plan and dated extension](plan.md) · [Sources](../../SOURCES.md#s1916g-listen-tracking-arrays)

From the repository root, Python 3.10+ standard library. Use a directory
outside the checkout. The first command downloads and checks the three
small [GC14 files](../turn-audit/gulf.py) from NOAA. The two new counts
each verify the CSV again. No manual matching.

```sh
python3 -I experiments/turn-audit/gulf.py /tmp/gc14
python3 -I experiments/listen-clocks/audit.py /tmp/gc14
python3 -I experiments/listen-clocks/check.py /tmp/gc14
python3 -I experiments/listen-clocks/archive.py
```

- `gulf.py` reproduces 3,224 incompatible rows under T-1916's assumptions.
- `audit.py` reports each UTC date. After the four timestamp and window
  counts, read five numbers for forward, then five for reversed order.
  These partition the GC01 windows into unpaired, ambiguous, overlapping
  and kept, then count the subset of kept windows individually within
  ±1 s. The last three columns count forward starts linked in the CSV
  and give the daily lower and upper offset limits in ms. Dashes mean
  no forward match. A lower limit above the upper means contradiction.

```text
total 8370 13744 1883 5461 994 3 674 212 161 1862 1 8 12 6 143
days {'unsupported': 15, 'within': 15, 'extends outside': 4, 'empty': 1}
forward minus reverse 200 delete one 148 200
```

- `check.py` parses the two columns directly, compares integer gap
  bounds and checks index conflicts instead of timestamp sets. Expect
  identical daily limits and retained counts. For dates with matches it
  prints three groups of seven counts (forward, forward with no aligned
  pair on a published row, reverse). Each gives retained, linked starts,
  individually within ±1 s, missing next gap, gap outside range, next-gap
  hits and first-gap control hits. The last two share the denominator
  retained minus missing minus outside.

```text
total 212 143 161 1 31 170 18 63 0 16 0 10 49 3 12 2 6 0 1 3 6
next minus first, delete one 104 152
```

- `archive.py` repeats the live NOAA ISO, bucket and map queries.
  On 27 December 2026 the ISO record gave the unavailability notice,
  the five bucket objects all belonged to the GC14 detection product,
  and metadata and cloud links were empty for 759231/759232 (GC14) and
  759181/759225 (MR03). Sampling and quality gave the same intersections.
  Compare manually with the [2026 report](https://doi.org/10.25923/6jdg-jw85),
  §2.2, Table 1, §3.1.3 and §4.2. These checks cover named public routes,
  not every possible holding or an order. The map can change.
