# The third click varied more than the second in two archives

T-851 · [#851](https://github.com/DenisSergeevitch/whales2human/pull/851)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/1038a819b48a3cc79d6fa6f8c5705352df52af96)
· [Replay](../../experiments/README.md#third-click-disagreement)
· [Independent check](../../experiments/tick_lock_check.py)

**The proposed local minimum fails.** Within matched four-click
codas, the third click differed less in time than the average
of its two neighbors. But the second click alone was more stable
in both the Mediterranean and Pacific collections. A long and
variable ending can raise the neighbor average.

## The arithmetic behind the apparent minimum

Align each pair of codas on click one. For each of the remaining
clicks calculate the absolute difference between its two elapsed
times. All measurements below are means in ms. No normalization
by total duration. The [earlier screen](https://github.com/weals-theater/whales2human/tree/cde0b4382d7695c8b778d13a7824195451250794/experiments/sequence-tests/field)
selected this question after seeing the first row's 29.18 vs
35.85 and a positive difference in 15 of 16 years.

| Collection and grouping | Second | Third | Fourth | Neighbor mean | Third after re-pairing |
| --- | ---: | ---: | ---: | ---: | ---: |
| Mediterranean within type | 16.50 | 29.18 | 55.21 | 35.85 | 25.00 |
| Pacific within type | 33.27 | 62.12 | 91.16 | 62.22 | 47.60 |
| Mediterranean ignoring type | 33.96 | 66.61 | 107.76 | 70.86 | 53.61 |
| Pacific ignoring type | 60.12 | 115.53 | 186.06 | 123.09 | 92.03 |

The apparent 6.67 ms Mediterranean advantage over the average
shrinks to 0.10 ms in the Pacific. The discrepancy at click three
exceeds that at click two by **12.68 ms and 28.85 ms**. The
third also varied more than under random re-pairing, by 4.19 and
14.52 ms respectively. These comparisons do not support a general
tendency for the second interval to undo changes in the first.

For this last check write the first two intervals as A and B.
Permute B within a cell, keeping each marginal distribution intact.
For any pair of A values and any pair of B values, the two orders
of B are equally likely. The two resulting absolute differences
in A+B average to the larger of the absolute A and B differences.
Average that maximum over all possible pairs drawn independently,
including the original assignment. This exact expectation ignores
the shared tempo and ordering that the actual pairing might retain.
The standalone B discrepancies are 19.04 and 35.84 ms within type.

## Units and exclusions

Use the [Mediterranean survey, Hersh et al. S782M](../../SOURCES.md#s782m-mediterranean-dialects)
and a different collection, [Pacific codas, Hersh et al. S02 v2](../../SOURCES.md#s02-pacific-codas).
Both archives have been used in other analyses. We reuse the
catalogue's four-click selection and sum the positive intervals.
The Pacific transfer uses separate recordings and a different group
key. Neither archive identifies an exchange between two animals.

- S782M contains 3,536 four-click calls among 5,291 records. Form
  cells by area, day, file and type. At least two per cell leaves
  3,263 calls in 497 cells, 279 files, 107 area-day visits, 105
  dates and 16 years. There are 20,956 unordered pairs.
- S02 contains 3,449 four-click calls among 24,237 records.
  Five have invalid dates. Use loc, day, grpvar and type. Matching
  leaves 3,225 calls in 379 cells, 162 groups, 162 visits, 161
  dates and 20 years. There are 38,784 unordered pairs. A grpvar
  can span more than one recording.
- Removing the type restriction leaves 3,513 calls in 305 files
  and 3,423 in 175 Pacific groups. In both archives the three
  discrepancies still increase with click number.

Average pairs within each cell, cells within file or group, units
within area-day, visits within year and years equally. Pair counts
are computational totals. Many pairs share calls. Types may depend
on these same intervals, and repeated callers, recording conditions
or shared acceleration can affect all three times.

### Did removing type add untyped calls?

[RenatBogdanov](https://github.com/DenisSergeevitch/whales2human/pull/851#discussion_r5002218655)
identified an inconsistency. The original checker asserted that every
type was present before either grouping. A missing label would stop
the check, although the primary analysis allows such a call when
ignoring type. We [planned a recount](../../experiments/tick-lock-coverage.md)
and separated those decisions.

Of 3,536 eligible Mediterranean and 3,444 eligible Pacific calls,
**zero** have a blank, `NA` or `#N/A` type in either archive.
Zero groups are affected in either archive, before or after requiring
two calls. The extra 250 and 198 calls respectively can be paired
once different labels share a group. They already had labels. Both
checker versions matched all 1,356 cells. Synthetic examples in both
formats now exercise missing labels and a singleton. These checks
say nothing about how reliably the original types were assigned.

## Uncertainty and counterexamples

For each within-type comparison subtract third-click disagreement
from the reference. Ranges below use 9,999 resamples of whole years
at fixed scores. Omissions drop each year once. These describe
sensitivity to the observed years, without adjustment for selection.

| Collection | Reference | Years favoring third | 95% range, ms | Omission range, ms |
| --- | --- | ---: | ---: | ---: |
| Mediterranean | Second | 1/16 | −15.62 to −9.53 | −13.62 to −12.07 |
| Mediterranean | Fourth | 16/16 | 20.22 to 31.37 | 24.86 to 27.48 |
| Mediterranean | Re-paired | 2/16 | −6.36 to −2.11 | −4.80 to −3.44 |
| Pacific | Second | 2/20 | −37.69 to −19.91 | −30.79 to −27.00 |
| Pacific | Fourth | 20/20 | 22.57 to 35.61 | 27.54 to 30.50 |
| Pacific | Re-paired | 2/20 | −20.18 to −8.84 | −15.82 to −13.21 |

The 1996 Pacific visit did show a local minimum, 8.67, 0.67 and
2.00 ms in sequence. Across eleven Pacific visits in 1993 the
corresponding values were 39.75, 82.99 and 105.36 ms. In 2004
the Mediterranean values were 22.63, 42.73 and 66.67 ms.

The independent calculation checks all 1,356 cells across both
groupings by rank sums and the cumulative distribution of the
maximum. As a post hoc sensitivity it collapses identical interval
triples within typed cells. The second and third discrepancies
remain 16.54 vs 29.27 ms in the Mediterranean and 33.30 vs 62.19
in the Pacific. This cannot rule out different records of the same
call with slightly different timings. The failed prediction should
stay retired. A new test of correction would need independently
assigned callers, direct-arrival validation and a prediction from
the early timing alone.
