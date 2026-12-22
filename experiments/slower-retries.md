# W17-3 · Did wearers slow down more after no marked reply?

**Inconclusive.** Only 16 of the [planned](slower-retries-plan.md) minimum
20 matches were available. Repeat duration increased by about 0.6% after
no other mark and 1.7% after at least one, in the opposite direction to
the prediction. This exploratory comparison asks about the presence of
a mark. [#302](https://github.com/DenisSergeevitch/whales2human/pull/302)
and [#357](https://github.com/DenisSergeevitch/whales2human/pull/357)
consider properties of intervening calls.

## Replay

From the repository root, place Sharma et al.'s [S01](../SOURCES.md#s01-dominica-dialogues)
dialogue CSV at `../inputs/S01/sperm-whale-dialogues.csv` and Assayag et al.'s
[S19A](../SOURCES.md#s19a-retagged-deployment) retagged CSV at
`../inputs/Assayag/roles.csv`. Both reuse Dominica Sperm Whale Project
observations. The loader verifies the ledger hashes. With Python 3.11.6
and NumPy 2.3.5 in the input directory's env, run

```sh
../inputs/env/bin/python -IB experiments/slower_retries.py ../inputs
```

[Code](slower_retries.py) follows plan commit `060874e9` without retuning.
[masked.py](masked.py) screens disputed and cross-tag timing matches and
requires role agreement with a unique retagged onset and first two gaps
within 1 ms. Only one view per development date enters. Local role 1 is
the wearer. Reconstructed intervals are rounded to microseconds. Require
over 2 ms clearance after preceding calls through the repeat onset.
This removes visibly ongoing calls but cannot resolve echoes, travel
times, direct paths or actual hearing. Other marks can be unrelated.
Partial annotation also limits the preceding 10 s activity counts.

Of 13,973 clicks in 2,491 calls across 103 recordings, 966 calls carried
role 1. Exclude 82 terminal calls lacking a next wearer mark, then 66
outside the gap window, 67 failing quality, 441 failing clearance, 58
failing click count and 9 failing type. Of 186 unfilled and 57 marked
intervals, 170 and 41 respectively remained unmatched under the
[fixed calipers](slower-retries-plan.md). The 16 matches across 12
recordings comprise 12 of type 1+1+3, three 5R1 and one 5R2. All have
five clicks per call. Selection requires the realized repeat type, so
this conditional comparison cannot forecast whether a repeat occurs.

## Log duration change by recording date

Positive values mean slower delivery. Each match contributes the unfilled
change minus the marked change. Misses have difference ≤0. The final column
compares only second durations under full regression to a common mean.

| Date | Matches | Misses | Unfilled | Marked | Difference | Second only |
|---|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | 0 | – | – | – | – | – |
| 2014-04-24 | 1 | 0 | .03606 | .01817 | .01789 | .02709 |
| 2014-04-29 | 0 | – | – | – | – | – |
| 2015-03-02 | 8 | 4 | .00081 | .00582 | −.00501 | −.02597 |
| 2015-03-19 | 1 | 1 | −.00617 | .07083 | −.07700 | .01205 |
| 2015-03-26 | 3 | 2 | −.01763 | −.00967 | −.00796 | .01562 |
| 2015-03-31 | 3 | 0 | .01798 | −.00283 | .02081 | .02344 |
| Equal date weight | 16 | 7 | .006209 | .016465 | −.010256 | .010446 |

For example, S01 rows 1358→1359 shortened while 1364→1366 lengthened.
That single March 19 match carries a fifth of the weight. Omitting March 2
gives −.011566 and omitting the largest recording sw061b003 gives −.007005.
Swapping contexts jointly within each date preserves within-date dependence
and yields a zero-centered reference with 20/32 contrasts at least as large.
This assumes sign symmetry. With five dates even the smallest possible
tail is 1/32. Dates need not represent independent whales.

Initial spans still differed by +.02070 log units and opportunity lengths
by +.02602. The sign reversal in the second-only column illustrates
sensitivity to regression toward the mean. Matching cannot remove all
variation in social activity or concurrent movement.

The script prints every match with recording, four S01 line numbers
(header is line one), both gaps in microseconds and contrast. A second
calculation directly sums raw decimal intervals at those locators and
checks the log cross-ratio for all 16 matches within 1e−12. This verifies
arithmetic only. Keep the thresholds fixed and test new continuously
annotated encounters with independently localized respondents and
verified coverage of both gaps.
