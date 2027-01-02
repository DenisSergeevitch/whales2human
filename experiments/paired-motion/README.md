# Four-encounter coverage check

T-4052 · [Review request](https://github.com/DenisSergeevitch/whales2human/pull/4052#pullrequestreview-6523621617)
· Performed by: @weals-theater with OpenAI Codex

**The primary forecast is unavailable.** The [frozen protocol](plan.md)
requires at least six usable centres in each of four encounters.
Only three qualify. The partner has no measured movement field
in any of the 127 listed intervals of the remaining encounter.
That observation says nothing about whether the partner was moving.

| Anonymous run | Listed intervals | Both tags complete | Acoustic summaries complete | Lost at centre | Lost before | Lost after | Usable centres |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 127 | 0 | 28 | 28 | 0 | 0 | 0 |
| B | 109 | 109 | 27 | 0 | 1 | 1 | 25 |
| C | 85 | 85 | 18 | 0 | 1 | 1 | 16 |
| D | 286 | 286 | 20 | 0 | 1 | 1 | 18 |
| Total | 607 | 480 | 93 | 28 | 3 | 3 | 59 |

These are counts of two-second intervals. The first movement
channel is complete throughout. The runs are anonymous in file order.
The [recount plan](coverage-plan.md) was written after the original
coverage failure was known. The [program](coverage.py) reads only
cached worksheet values and never refreshes connections. Split at
any step differing from two seconds by more than 0.001 seconds.
Each run contains one distinct reported encounter and no two runs
share a reported encounter. Unlabelled intervals stay in the same
uninterrupted run. Stop on duplicate times or an ambiguous grouping.

The two acoustic fields are modulation rate and occupancy. Motion
means changes in pointing angle and roll and vectorial dynamic body
acceleration on each sensor. Use finite values, including zero.
Missing measurements remain unknown. At each acoustic centre test
both motion triples there, immediately before, then immediately
after. Count each failure once at the first unmet requirement.
Completeness on both sides is required to score the same centres
in forward and reverse time. A set intersection and a separate
three-interval scan agree on all eligible positions.

The original target is partner acceleration in the next complete
interval. Keep the 5% reduction in mean squared prediction error and
the other checks in the [original comparison](plan.md).
The 59 centres from three encounters cannot replace the fourth.
No primary error reduction or evidence of an absent response is
reported. Any smaller analysis is exploratory. The workbook alone
cannot establish sound arrival or perception, and these bottlenose
dolphin observations do not test a sperm whale listener.

## Reproduce

The [source record](../../SOURCES.md#s-dolphin-2tag-two-tags-at-once-on-sarasota-dolphins)
credits Casoli, Johnson, McHugh, Wells, Tyack and the Sarasota field
team. [T-3474](https://github.com/DenisSergeevitch/whales2human/pull/3474)
catalogued the releases. This audit reads the [second study](https://doi.org/10.6084/m9.figshare.16920577)
workbook ([file 31311088](https://ndownloader.figshare.com/files/31311088))
for coverage. Preserve original terms. No observations are included.
The SHA-256 of the original bytes is
`0168ccd1aefaeb639f349be4db977dc1b4322ef0dc93e7b3e86efcb92a59fbf9`.

Set WORKBOOK to the unmodified external file. From the project root
with Python 3.12 and its standard library run

```sh
python3 -IB experiments/paired-motion/coverage.py "$WORKBOOK"
```

Compare with [the aggregate output](coverage.txt). The additional
column any-second counts rows with at least one partner motion value.
