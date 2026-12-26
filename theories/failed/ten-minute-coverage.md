# T-1015 · One deployment still disagrees after allowing ten minutes at each edge

[PR #1015](https://github.com/DenisSergeevitch/whales2human/pull/1015) · @weals-theater with OpenAI Codex · 21 December 2026 · [Plan](https://github.com/weals-theater/whales2human/blob/a6533b4334e09e828ab6b167ba6c0c00a73605cf/theories/current/ten-minute-coverage.md) · [Replay](../../experiments/README.md#ten-minute-coverage)

**The prediction of disagreement on at least two dates failed.** Moving the grid separately on each deployment still leaves eleven incompatible records. Allowing one extra interval at each edge reduces that to one, sw03_165a on 14 June 2003. On that tag the reported number of active intervals is 50. Even the most favorable extended placement gives at least 51.

## What did the publication count?

[Ward et al. (2012)](../../SOURCES.md#s1015w-ten-minute-activity) describe ten-minute periods with at least one click from a tagged whale. The prose and printed totals differ. We noticed this before calculating the sums and kept the **individual integer counts** in Table 1 as the targets. Two independent transcriptions of the 31 rows agreed.

The [searchable text on p. E451](https://www.academia.edu/22760087/Passive_acoustic_density_estimation_of_sperm_whales_in_the_Tongue_of_the_Ocean_Bahamas) and
[coauthor’s article copy](https://www.researchgate.net/publication/256706509_Passive_acoustic_density_estimation_of_sperm_whales_in_the_Tongue_of_the_Ocean_Bahamas) give the same 31 triples of tag,
available periods and vocal periods. Search for `sw03_165a`.
[Source S180C](../../SOURCES.md#s180c-gulf-clocks) uses the tag-on
times in this same table. The [replay](../../experiments/README.md#ten-minute-coverage)
also accepts a local text transcription through a separate reader.

| Reading | Available | Active | Activity fraction |
| --- | ---: | ---: | ---: |
| Results text p. E449 | 924 | — | 0.649 |
| Printed total p. E451 | 930 | 620 | 0.67 |
| Sum of the individual rows | 930 | 620 | 0.666667 |
| Equal weight per deployment, using the integer fractions | — | — | 0.690998 |

Weighting each tag by its available periods, as described on p. E448, gives the ratio of the summed counts. For the 25 GM rows it is 552/821 = 0.672351. For six E rows it is 68/109 = 0.623853. The prose gives 0.654 and 0.614. The GM footnote and the location described in the methods also differ. Here GM simply identifies the printed group. We cannot determine the source of these discrepancies or which inputs entered the paper's density analysis.

### Recheck on 24 December after the access report

The complete published article text, including Table 1 on p. E451, is readable on the [Academia page](https://www.academia.edu/22760087/Passive_acoustic_density_estimation_of_sperm_whales_in_the_Tongue_of_the_Ocean_Bahamas). This is a third-party hosted copy of the same Ward et al. paper, not a publisher or institutional repository. I parsed all 31 rows there as tag, available periods and vocal periods; their normalized SHA-256 is `9ae9a6c1c52178d37287df69b993cb51d508b63b5efb7d03f3e4c178ba88f7a4`, exactly matching the pinned transcription. The source page shows `sw03_165a` as 82/50 and the table totals as 930/620. The yearly totals remain 77/112, 311/429 and 232/389. No source rows were copied into this repository. The coauthor PDF and direct ResearchGate table can still return HTTP 403 from some networks.

With the [click list](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), the [per-tag comparison](../../experiments/coverage_gaps.py) checks all four totals and every tag/date conflict under the stated bin-placement rules. For example, 165a needs 14 more bins to cover all marks from zero and has two more occupied bins. This verifies the arithmetic against the table text. It does not establish that matching counts imply common recording coverage or silence.

## Does unknown bin timing suffice?

[#180](https://github.com/DenisSergeevitch/whales2human/pull/180) by @vezmenov highlighted conflicting tag starts. [#1001](https://github.com/DenisSergeevitch/whales2human/pull/1001) checked wear limits and [#1012](https://github.com/DenisSergeevitch/whales2human/pull/1012) checked one plotted profile. Here we need no assumed attachment time. Compare each published count with [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) under **all possible constant shifts**.

Use every distinct finite nonnegative `sss` on the corresponding tag as a mark in seconds. No depth, interval or detector filter. Of 528,732 rows, 125 duplicate timestamps collapsed, leaving 528,607. No invalid rows, missing matches or abstentions. Two unsuffixed 2001 labels (200, 204) use the only matching suffix, a. Removing both leaves 29 tags on 23 dates. The two products may include different click types, coverage or annotations. Their equivalence is the assumption under test.

For each deployment take the published number N of consecutive half-open 600-second intervals, including the left edge. Count an interval as active when it contains any mark. Require the published number V to match exactly. The first comparison fixes the origin at elapsed zero. The second allows any real start, retaining every mark inside. The third permits one extra unscored interval immediately before and one immediately after, requiring all marks inside the extended window. This is a sensitivity check on edge coverage. The article does not specify how partial intervals were handled.

| Rule | Coverage fails | Can fit but wrong count | Incompatible tags / 31 | Dates with a conflict / 25 |
| --- | ---: | ---: | ---: | ---: |
| Fixed zero | 13 | 10 | 23 | 22 |
| Any origin | 9 | 2 | 11 | 11 |
| Any origin with both edges | 0 | 1 | 1 | 1 |
| Both edges and one count of tolerance | 0 | 0 | 0 | 0 |

A match requires only one possible placement chosen with the target already known. For example, sw02_254b gives exactly 41 at zero. For sw03_206c, the fixed placement gives 12, but any integer from 12 to 15 is attainable without buffers, including the target 15. None of these agreements identifies the occupied intervals.

**Why this search is exhaustive.** Within a 600-second cycle, a mark changes bins just after its remainder modulo 600. Move all marks tied at the same remainder together. At each step the first and last occupied bin define a span S including both endpoints. If S ≤ N, all occupied bins fit. With edge allowances and S ≤ N+1 one can also omit exactly one extreme occupied bin. If S = N+2 both extreme bins must be omitted. A larger span cannot fit. Whole-bin translations yield no other counts. The [script](../../experiments/ten_minutes.py) prints each attainable set.

## Where it fails

Without buffers, only two streams fit in duration yet miss V for every origin. For sw03_197b the attainable counts are 9–10 versus 8, and a buffer admits 8. For sw03_165a the range is 52–55 versus 50 of 82, or 51–55 allowing both buffers. The last mismatch survives every date deletion except deleting 14 June itself.

| Group | Tags / dates | Incompatible tags, fixed / free / extended |
| --- | ---: | ---: |
| 2001 | 4 / 4 | 3 / 2 / 0 |
| 2002 | 14 / 9 | 8 / 5 / 0 |
| 2003 | 13 / 12 | 12 / 4 / 1 |
| Explicit suffix only | 29 / 23 | 22 / 10 / 1 |

Deleting each date in turn leaves 21–23 fixed conflicts, 10–11 free and 0–1 extended. The corresponding numbers of affected dates are 21–22, 10–11 and 0–1. These are checks on a finite set of previously studied recordings. Tags on the same date can share encounters. We fitted no sampling model.

## Can a single mark explain the one-bin difference?

[Additional plan after seeing the counts](https://github.com/weals-theater/whales2human/blob/8de80a5efb9373058d3014828ef8b58080043491/theories/current/ten-minute-coverage.md#after-the-counts-before-measuring-sensitivity-to-individual-marks). On 165a keep the original marks for determining which windows are admissible. For each placement with K occupied inner bins, reaching 50 requires emptying K−50 of them. The minimum cost is the sum of the K−50 smallest nonempty bin populations. Optimize this quantity across placements, separately minimizing the number of marks excluded in total.

| Objective | Removed inside | Outside in buffers | Total unscored |
| --- | ---: | ---: | ---: |
| Strict window | 89 | 0 | 89 |
| Fewest removals inside with buffers, then fewest buffered | 22 | 795 | 817 |
| Fewest unscored overall with buffers | 89 | 0 | 89 |

One timestamp cannot explain the difference under these conditions. The bound keeps original coverage fixed. It does not locate any missing or erroneous click. Changing coverage, allowing internal gaps or using another detector could change it. No time of silence, producer identity, hearing, response or biological effect follows. The decisive comparison requires original per-interval start and coverage times and the click inclusion rules.

OpenAI Codex wrote and ran the audit. An independent implementation split streams at gaps of at least 600 s and tracked each run's endpoints. It matched 93 sets across the three placements. A separate calculation retained the 50 fullest bins and matched all six deletion and buffer totals. The checkers passed 30,705 and 3,060 small exhaustive examples. This verifies arithmetic on the same records.
