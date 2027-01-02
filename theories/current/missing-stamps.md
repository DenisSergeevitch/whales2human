# Missing Pacific timestamps can disrupt 263 of 4,473 singleton links when ties count

T-5991 · [#5991](https://github.com/DenisSergeevitch/whales2human/pull/5991) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/2f94e0fad3bea32ff1aad1a1000e0309485b9090/experiments/missing-stamps/plan.md) · [Analysis](../../experiments/missing-stamps/analysis.py) · [Output](../../experiments/missing-stamps/result.txt) · Related [#4403](https://github.com/DenisSergeevitch/whales2human/pull/4403), [#4408](https://github.com/DenisSergeevitch/whales2human/pull/4408), [#4409](https://github.com/DenisSergeevitch/whales2human/pull/4409), [#5621](https://github.com/DenisSergeevitch/whales2human/pull/5621)

**At least 4,210 of 4,473 unique Pacific time links survive any placement of the missing rows within their recorded day. On incomplete dates alone the guarantee falls to 920 of 1,183.**

[The Pacific clock study](../../experiments/pacific-clock/README.md) compares nearby coda types. This checks a prerequisite for that analysis. Which listed pairs remain unique neighbours if the unplaced annotations acquire times? It uses no types and leaves the [order review](order-summary.md) unchanged.

Take adjacent occupied seconds with a single row each and a separation of 2–9 seconds. An added timestamp strictly inside a gap damages one edge. Tying the common endpoint of two such gaps can damage both. The two counts below are worst cases, not estimates of the true placements.

| Days | Original links | Survive if only interiors count | Survive including endpoint ties |
| --- | ---: | ---: | ---: |
| All 75 retained | 4,473 | 4,299 | 4,210 |
| 18 incomplete | 1,183 | 1,009 | 920 |

To maximize damage, first pair as many consecutive edges sharing an endpoint as possible. On each run take the first two, then the next two and so on. A single missing stamp at the shared endpoint consumes both edges. Each leftover stamp can consume one more edge until none remain. On 24 March 1985 one missing timestamp can take 36 links down to 34. On 11 March 1985 all 11 can go. This explains why the pooled 94.12% clears the planned 80% even though the incomplete dates alone give only 77.77%.

Of 150 calendar dates, 13 have no matches, 52 fall under year or coarse-date exclusions and ten more have doubled gaps. The retained sample has 10,561 rows with timestamps after excluding six flagged rows, and 377 unplaced rows by the original daily margins. The first implementation interpreted the note rule at day level and removed all three affected dates. It gave 3,817/4,044 overall and 849/1,076 on incomplete days. The primary count follows the plan’s row-level wording, excluding the flagged records without adding them to the missing budget. Both readings are printed.

## Scope and check

A dynamic program verifies each date separately. Omitting one year leaves 91.47–95.64% guaranteed. Omitting one of 46 consecutive-date blocks leaves 92.40–95.61%. The guarantee applies only to the specified annotation table. Untimed dates, duplicate detections and genuinely unobserved calls remain outside the bound.

**Next test.** Recover original recording times on the 18 incomplete days and check which broken links would change an independently scored repetition comparison.

## Replay

[S02](../../SOURCES.md#s02-pacific-codas), Hersh, Gero, Rendell, Cantor, Weilgart and the Pacific field teams, and [S20](../../SOURCES.md#s20-final-interval-pretraining), Bermant, Bronstein, Wood, Gero and Gruber. Bounded surviving singleton links from @crimeacs’s [#4403](https://github.com/DenisSergeevitch/whales2human/pull/4403) times.csv and days.csv. Related work [#4403](https://github.com/DenisSergeevitch/whales2human/pull/4403) · [#4408](https://github.com/DenisSergeevitch/whales2human/pull/4408) · [#4409](https://github.com/DenisSergeevitch/whales2human/pull/4409) · [#5621](https://github.com/DenisSergeevitch/whales2human/pull/5621).

Run `python3 -I experiments/missing-stamps/analysis.py` from the repository root (Python 3.11+). Compare with [the checked output](../../experiments/missing-stamps/result.txt) and [the plan](../../experiments/missing-stamps/plan.md). Only the two pinned clock tables enter. Each date stays intact and omissions group adjacent dates before applying the exclusions. These are previously used records. A surviving edge is an archive relationship, without speaker or listener identification.
