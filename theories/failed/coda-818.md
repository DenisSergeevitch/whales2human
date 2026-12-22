# What follows a large fourth interval change?

T-818 · [#818](https://github.com/DenisSergeevitch/whales2human/pull/818) · @weals-theater with OpenAI Codex
· 22 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/blob/9f2a220344bd4a39a21682b512da4ac7695f300e/experiments/pace-step-plan.md) · [Run](../../experiments/README.md#coda-818) · [Independent calculation](../../experiments/coda_818_check.py)

**Copying the fourth gap beats reflecting it around the third.**
Moving just the fifth click in time would lengthen one interval and
shorten its neighbour. This simple account predicted the next interval
poorly. There is no evidence here about a particular recording path.
[Earlier work](https://github.com/DenisSergeevitch/whales2human/pull/84)
examined a different deviation.

## Which rows entered

Use the first six gaps a to f of complete seven- to ten-click rows.
At click five flag d ≥ 1.2c or c ≥ 1.2d, including equality.
No fit. These are reused recordings, with one putative source per row.
Require each expected gap to reach 15 ms. In file order skip rows
whose every gap differs by less than 2 ms from an earlier retained
row on the same date at the same length. The plan said within 2 ms.
Use the strict project convention and repeat including equality.

| Source | Input | Time or year excluded | Other lengths | Short gap | Copies | Retained | Flagged / dates | Matched dates |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [Dominica S01](../../SOURCES.md#s01-dominica-dialogues) | 8,719 | 3,789 | 4,235 | 7 | 0 | 688 | 178 / 41 | 37 |
| [Pacific S02](../../SOURCES.md#s02-pacific-codas) | 24,237 | 37 | 18,375 | 40 | 4 | 5,781 | 1,091 / 151 | 126 |
| [Galápagos S03](../../SOURCES.md#s03-galapagos-codas) | 687 | 0 | 580 | 1 | 0 | 106 | 77 / 18 | 6 |

Use 2005–12 for Dominica. Pacific has 36 incomplete dates and one
year conflict. In S03 the last nonzero gap gives the count. This last
panel is descriptive only. S02 and S01 clear the 100/15 and 15/4
row/date gates and the 15 and four matched-date gates respectively.
Average within date, then equally by date. H4 first averages within
each click count shared by flagged and other rows that day, then
equally over counts. H1 and H3 credit ties by half.

## Four failures

| Pacific comparison | Test | Controls | Gain over strongest rival, 95% interval | Omit any year, gain range |
|---|---:|---|---|---|
| H1 direction, % | 59.07 | up 81.64, down 18.36, last change 63.14, chance 50 | −22.56 [−29.62, −15.60] points | −25.79 to −20.01 |
| H2 absolute error, ms | 130.44 | c 87.26, d 51.07, midpoint 66.24 | −79.37 [−94.06, −64.06] | −84.24 to −73.82 |
| H3 new side, % | 81.99 | old 18.01, e side 93.34 | −11.34 [−15.99, −6.91] points | −12.58 to −9.25 |
| H4 change in absolute log ratio | −.0503 | zero, other rows .0021 | −.0524 [−.1095, .0007] | −.0697 to −.0384 |

1. Use the sign of b−a for d−c inside the flagged set. It clears
   55% but loses to always predicting an increase and to the sign
   of c−b. Required margin two points. S02 line 11 illustrates both
   losses. Direction is a retrospective check on a selected set.
2. At click five estimate e by max(15 ms, 2c−d). All three controls
   beat it, contrary to the required 5% error reduction. On that same
   row absolute errors were 52 ms vs 36, 20 and 28 ms.
3. At click six predict which side of √(cd) contains f. The d side
   clears 60% but misses the required three-point lead over both
   alternatives. On line 78 the old side was right.
4. Compare |log(f/e)|−|log(b/a)| with zero and the change on unflagged
   rows. Neither gain reaches .03. Across 244 matched date/count
   cells, seven-click rows on 9 May 2014 gave −.397 vs −.248.

Intervals use 9,999 paired date draws, percentile limits, without
multiplicity adjustment. Date grouping does not separate recurring
animals or control annotation differences. The fixed plan required
positive gains elsewhere and after each Pacific year omission.
The Pacific failures alone settle this screen.

## Other views

Dominica gave H1 57.03% vs 54.02% up, H2 46.11 vs 13.72 ms
copying, H3 70.21% vs 80.29% following e, and H4 −.0706 vs
−.0545 on controls. In Galápagos H2 was 181.52 vs 67.17 ms.

On 545 Pacific sevens and 546 longer rows reflection lost to copying
158.40 vs 60.19 and 96.11 vs 39.73 ms. H4 on sevens was positive
(.0241) but below the ordinary change (.0772). For longer calls
both were negative (−.0898 vs −.0586). Removing the copy screen
or including equality at 2 ms leaves flagged Pacific means unchanged
and the H4 control near .0021. The second implementation matches
all 60 summary rows to six decimals, using integer cutoffs, a separate
CSV reader and rational boundary comparisons. Echoes, missing marks
and uncertain caller assignment preclude claims about who heard
or answered whom.

**Next test.** Identify direct arrivals on independent channels and test whether verified timing errors reverse at the next mark.
